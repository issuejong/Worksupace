"""Check ground-data coverage against Dongguk's mapped outlines. No model generation."""

import argparse
import hashlib
import io
from math import dist, isclose, isfinite
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import shapefile
from pyproj import CRS, Transformer
from shapely import Polygon, transform, union_all
from shapely.geometry import shape


def read_areas(xml):
    doc = ET.parse(xml)
    nodes = {n.attrib["id"]: (float(n.attrib["lon"]), float(n.attrib["lat"]))
             for n in doc.findall("node")}
    ways = {w.attrib["id"]: w for w in doc.findall("way")}
    projection = Transformer.from_crs(4326, 5174, always_xy=True, allow_ballpark=False)

    def outline(way_id):
        way = ways[way_id]
        ring = [nodes[n.attrib["ref"]] for n in way.findall("nd")]
        if ring[0] != ring[-1]:
            raise ValueError(f"Unclosed OSM way {way_id}")
        poly = transform(Polygon(ring), projection.transform, interleaved=False)
        if not poly.is_valid or poly.area <= 0:
            raise ValueError(f"Invalid OSM way {way_id}")
        return poly

    campus = outline("268230784")
    # Include all greenery within the plaza perimeter for this coverage test.
    plaza = outline("268230141")
    hall = outline("268231222")
    main = outline("270032443")
    envelope = union_all([plaza, hall, main]).convex_hull.intersection(campus)
    return {"교내": campus, "세 곳을 감싼 영역": envelope, "팔정도 외곽 안": plaza,
            "명진관": hall, "본관": main}


def features(archive, name, field, bounds):
    # No paths from the archive are written to disk.
    parts = {Path(p).name: p for p in archive.namelist()}

    def read(suffix):
        return archive.read(parts[name + "." + suffix])

    if CRS.from_wkt(read("prj").decode()).to_epsg() != 5174:
        raise ValueError(f"{name} CRS differs from EPSG:5174. Check projection before use.")
    with shapefile.Reader(shp=io.BytesIO(read("shp")), shx=io.BytesIO(read("shx")),
                          dbf=io.BytesIO(read("dbf")), encoding="cp949") as reader:
        for item in reader.iterShapeRecords(bbox=bounds):
            h = float(item.record[field])
            if not isfinite(h) or not isclose(h, float(item.record["HEIGHT"]), abs_tol=0.001):
                raise ValueError(f"Conflicting elevations for {item.record['UFID']}")
            yield shape(item.shape.__geo_interface__), h


def audit(areas, filename):
    print(f"\n{filename.name}")
    with filename.open("rb") as f:
        print("SHA-256", hashlib.file_digest(f, "sha256").hexdigest())
    bounds = areas["교내"].buffer(100).bounds
    with ZipFile(filename) as archive:
        points = list(features(archive, "N3P_F002", "NUME", bounds))
        lines = list(features(archive, "N3L_F001", "CONT", bounds))
    if not points or not lines:
        raise ValueError("No matching terrain records near the campus")
    regions = dict(areas)
    for name in ("명진관", "본관"):
        p = regions.pop(name)
        regions[name + " 외곽 10 m"] = p.buffer(10).difference(p)
    for name, p in regions.items():
        heights = sorted(round(h, 2) for g, h in points if p.covers(g))
        contours = [h for g, h in lines if p.intersects(g) and p.intersection(g).length > 0]
        print(f"{name} · 표고점 {len(heights)}개 {heights} · 등고선 {len(contours)}개 "
              f"{sorted(set(contours))} m")
        if name in ("팔정도 외곽 안", "세 곳을 감싼 영역"):
            counts = [sum(p.buffer(d).covers(g) for g, _ in points) for d in (-2, 0, 2)]
            print("  경계 -2 / 0 / +2 m에서의 표고점 수", counts)
            print("  가장 가까운 등고선까지 거리 %.1f m" % min(p.distance(g) for g, _ in lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("osm", type=Path)
    parser.add_argument("archives", type=Path, nargs="+")
    args = parser.parse_args()
    geometry = read_areas(args.osm)
    for key in ("팔정도 외곽 안", "명진관", "본관"):
        poly = geometry[key]
        a, b, c, *_ = poly.minimum_rotated_rectangle.exterior.coords
        length, width = sorted([dist(a, b), dist(b, c)], reverse=True)
        print(f"{key} · 면적 {poly.area:.1f} ㎡ · 최소 회전 사각형 {length:.1f} × {width:.1f} m")
    for path in args.archives:
        audit(geometry, path)
