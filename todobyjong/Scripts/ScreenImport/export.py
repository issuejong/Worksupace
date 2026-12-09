#!/usr/bin/env python3
"""Prepare a review CSV from dates visible in the selected calendar window on macOS."""

import argparse
from collections import Counter
import csv
from datetime import date, timedelta
import json
import os
from pathlib import Path
import re
import select
import subprocess
import tempfile
import time

from PIL import Image


SIZE = (1000, 782)
FIELDS = ["할 일", "날짜", "카테고리", "완료 여부", "메모"]
MONTH_LABEL = re.compile(r"(\d{4})년\s*(\d{1,2})월")


def run(command):
    return subprocess.check_output([str(part) for part in command], timeout=30)


def identify_month(lines):
    for line in lines:
        if 0.09 <= line["x"] <= 0.32 and 0.34 <= line["y"] <= 0.41:
            match = MONTH_LABEL.search(line["text"])
            if match:
                return date(int(match[1]), int(match[2]), 1)
    raise ValueError("현재 달을 확인할 수 없습니다. 가져오기 대상의 달력 화면을 열어 주세요.")


def calendar_point(day):
    start = day.replace(day=1)
    position = start.weekday() + day.day - 1
    return (53 + 54 * (position % 7), 386 + 60 * (position // 7))


def is_selected(image, point):
    x, y = point
    box = image.crop((x - 12, y - 12, x + 13, y + 13)).convert("L")
    return sum(box.histogram()[:44]) > 100


def clean_text(text):
    return re.sub(r"^[\s•①③⑤✓]+", "", text).strip()


def category_name(text):
    text = re.sub(r"\s*\+\s*$", "", text).strip()
    return re.sub(r"^할\s*일\s*\(", "할 일 (", text)


def read_screen(image, lines):
    entries = []
    task_centers = []
    for line in sorted(lines, key=lambda entry: (entry["y"], entry["x"])):
        if not 0.427 <= line["x"] <= 0.57 or not 0.20 < line["y"] < 0.917:
            continue
        y = round(line["y"] * SIZE[1])
        pixels = [image.getpixel((435, y + offset)) for offset in (-3, 0, 3)]
        rgb = sorted(pixels, key=sum)[1]
        title = clean_text(line["text"])
        if not title:
            continue
        if all(234 <= channel <= 250 for channel in rgb):
            entries.append(("category", category_name(title), line["confidence"]))
        elif sum(rgb) / 3 < 234:
            complete = max(rgb) - min(rgb) > 15
            task_centers.append(y)
            entries.append(("done" if complete else "open", title, line["confidence"]))
    missing = False
    run_start = None
    for y in range(153, 717):
        color = image.getpixel((435, y))
        if sum(color) / 3 < 232:
            if run_start is None:
                run_start = y
            continue
        if run_start is not None and y - run_start >= 10:
            missing |= not any(run_start - 5 <= center <= y + 5 for center in task_centers)
        run_start = None
    return entries, missing


def stitch(existing, incoming):
    def match(row):
        return row[0], row[1]

    for count in range(min(len(existing), len(incoming)), 0, -1):
        if [match(row) for row in existing[-count:]] == [match(row) for row in incoming[:count]]:
            return existing + incoming[count:], True
    return existing + incoming, not existing or not incoming


def collect_rows(entries, day):
    category = ""
    rows = []
    issues = set()
    for kind, title, confidence in entries:
        if confidence < 0.5:
            issues.add("낮은 문자 인식 신뢰도")
        if kind == "category":
            category = title
            continue
        if not category:
            issues.add("카테고리 확인 필요")
        rows.append({
            "할 일": title,
            "날짜": day.isoformat(),
            "카테고리": category or "확인 필요",
            "완료 여부": "완료" if kind == "done" else "미완료",
            "메모": "",
        })
    return rows, issues


class CalendarScreen:
    task_area = (428, 152, 929, 717)

    def __init__(self, helper, temporary, recognizer):
        self.helper = helper
        self.recognizer = recognizer
        self.path = temporary / "window.png"
        self.crop = temporary / "ocr.png"
        window_id, width, height = map(int, run([helper, "window"]).split())
        if (width, height) != SIZE:
            raise ValueError(f"지원되는 창 크기는 1000×782입니다. 현재 {width}×{height}입니다.")
        self.window_id = window_id

    def grab(self):
        current_id, width, height = map(int, run([self.helper, "window"]).split())
        if (current_id, width, height) != (self.window_id, *SIZE):
            raise ValueError("이전 도중 가져오기 대상 창이 바뀌었습니다.")
        run(["/usr/sbin/screencapture", "-x", "-o", f"-l{self.window_id}", self.path])
        with Image.open(self.path) as image:
            return image.convert("RGB").resize(SIZE, Image.Resampling.LANCZOS)

    def recognize(self, image):
        # Keep recognition limited to the month label and task rows.
        masked = Image.new("RGB", SIZE, (255, 255, 255))
        for bounds in [(102, 281, 303, 312), (457, 151, 928, 718)]:
            masked.paste(image.crop(bounds), bounds[:2])
        masked.resize((1500, 1173)).save(self.crop)
        self.recognizer.stdin.write(str(self.crop) + "\n")
        self.recognizer.stdin.flush()
        if not select.select([self.recognizer.stdout], [], [], 100)[0]:
            raise ValueError("Mac의 화면 글자 인식 서비스가 응답하지 않습니다.")
        return json.loads(self.recognizer.stdout.readline())

    def click(self, x, y):
        run([self.helper, "click", x / SIZE[0], y / SIZE[1]])
        time.sleep(0.24)

    def scroll(self, pixels):
        run([self.helper, "scroll", 0.68, 0.66, pixels])
        time.sleep(0.28)

    def read_day(self, day):
        point = calendar_point(day)
        self.click(*point)
        image = self.grab()
        if not is_selected(image, point):
            time.sleep(0.35)
            image = self.grab()
        if not is_selected(image, point):
            return [], {"선택된 날짜를 확인하지 못함"}

        for _ in range(12):
            fingerprint = image.crop(self.task_area).tobytes()
            self.scroll(750)
            image = self.grab()
            if image.crop(self.task_area).tobytes() == fingerprint:
                break
        else:
            return [], {"목록 시작을 확인하지 못함"}

        lines = self.recognize(image)
        if identify_month(lines) != day.replace(day=1):
            return [], {"표시된 월이 다름"}
        entries, missing_text = read_screen(image, lines)
        issues = {"읽지 못한 할 일 표시"} if missing_text else set()
        fingerprint = image.crop(self.task_area).tobytes()
        for _ in range(30):
            self.scroll(-225)
            new_image = self.grab()
            new_fingerprint = new_image.crop(self.task_area).tobytes()
            if new_fingerprint == fingerprint:
                break
            fingerprint = new_fingerprint
            next_entries, missing_text = read_screen(new_image, self.recognize(new_image))
            if missing_text:
                issues.add("읽지 못한 할 일 표시")
            entries, overlaps = stitch(entries, next_entries)
            if not overlaps:
                issues.add("스크롤 구간 연결 확인 필요")
        else:
            issues.add("목록 끝을 확인하지 못함")
        rows, text_issues = collect_rows(entries, day)
        return rows, issues | text_issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--helper", type=Path, required=True, help="Compiled Screen.swift")
    parser.add_argument("--from", dest="start", type=date.fromisoformat, required=True)
    parser.add_argument("--through", dest="end", type=date.fromisoformat, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--resume", action="store_true", help="Resume the same output and date range after an interruption")
    args = parser.parse_args()
    if not 0 <= (args.end - args.start).days <= 366:
        parser.error("한 번에 읽을 날짜 범위는 최대 367일입니다.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    review_file = args.output.with_suffix(".review.jsonl")

    os.umask(0o077)
    if not os.environ.get("TODO_IMPORT_BUNDLE_ID"):
        parser.error("TODO_IMPORT_BUNDLE_ID에 가져오기 대상 앱의 번들 식별자를 지정해 주세요.")
    helper = args.helper.resolve()
    day = resume_day(args, review_file)
    if day < args.start:
        print("지정한 날짜를 이미 모두 읽었습니다.")
        return
    with tempfile.TemporaryDirectory(prefix="todobyjong-history-") as temporary, subprocess.Popen(
        [helper, "recognize-stream"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
    ) as recognizer:
        try:
            export(args, day, CalendarScreen(helper, Path(temporary), recognizer), review_file, parser)
        finally:
            recognizer.terminate()


def resume_day(args, review_file):
    day = args.end
    if not args.resume:
        return day
    if not args.output.is_file() or not review_file.is_file():
        raise ValueError("이어서 읽으려면 CSV와 검토 기록이 모두 있어야 합니다.")
    with args.output.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError("이어서 읽을 CSV 열 이름이 다릅니다.")
        rows = Counter(row["날짜"] for row in reader)
    with review_file.open(encoding="utf-8") as stream:
        for line in stream:
            result = json.loads(line)
            if day < args.start or result["date"] != day.isoformat() or rows.pop(result["date"], 0) != result["rows"]:
                raise ValueError("저장된 범위나 행 수가 다릅니다. 새 경로를 사용해 읽어 주세요.")
            day -= timedelta(days=1)
    if rows:
        raise ValueError("CSV에 검토 기록이 없는 날짜가 있습니다. 새 경로를 사용해 읽어 주세요.")
    return day


def export(args, day, screen, review_file, parser):
    month = identify_month(screen.recognize(screen.grab()))
    if month != day.replace(day=1):
        parser.error(f"가져오기 대상 달력을 {day:%Y년 %m월}로 열어 주세요.")
    mode = "a" if args.resume else "x"
    with args.output.open(mode, encoding="utf-8-sig", newline="") as stream, review_file.open(mode, encoding="utf-8") as review:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        if not args.resume:
            writer.writeheader()
            stream.flush()
        while day >= args.start:
            target = day.replace(day=1)
            if target != month:
                screen.click(340, 299)
                month = identify_month(screen.recognize(screen.grab()))
                if target != month:
                    raise ValueError(f"{target:%Y-%m}으로 이동하지 못했습니다.")
            rows, issues = screen.read_day(day)
            writer.writerows(rows)
            stream.flush()
            review.write(json.dumps({"date": day.isoformat(), "rows": len(rows), "review": sorted(issues)}, ensure_ascii=False) + "\n")
            review.flush()
            print(f"{day.isoformat()} {len(rows)}개" + (" · 확인 필요" if issues else ""), flush=True)
            day -= timedelta(days=1)


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        raise SystemExit(str(error)) from None
