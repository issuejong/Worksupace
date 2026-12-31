# 자료 출처와 반영 범위

## 공개 지도와 학교 관련 자료

[OpenStreetMap 기여자](https://www.openstreetmap.org/copyright)의 건물과 광장, 길 도형을 지역 좌표로 변환했다. ODbL 1.0에 따라 입력 부분집합 [광장](https://dongguk-world.vercel.app/assets/outlines.tsv)과 [주변 보행로와 북·동쪽 건물](https://dongguk-world.vercel.app/assets/paths.tsv)를 공개한다. 보행면, 충돌 판정, 조형물과 건축적 세부는 프로젝트에서 구성했다. [자료별 날짜와 사실 확인](research/evidence.md)을 참고한다. 거리뷰 이미지, 학교 사진, 지도 타일은 배포물에 포함하지 않았다.

캠퍼스 밖 건물 윤곽도 같은 지도에서 가져와 단순화했다. 결과는 [around.npz](modeling/blender/around.npz), 만드는 방법은 [around.py](research/around.py)에 있다. 남산과 먼 산의 높이는 [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/)(Mapzen, SRTM 등 공개 고도 자료)를 썼다. 교내 높이는 서울특별시 열린데이터광장의 [등고선과 표고점](https://data.seoul.go.kr/dataList/OA-22241/F/1/datasetView.do)을 기준으로 삼았다.

## Poly Haven 재질

아래 에셋은 [Poly Haven CC0](https://polyhaven.com/license)로 제공된다. WebP로 다시 인코딩한 색상, 요철과 표면 특성 지도를 셰이더에서 함께 사용한다. 석재와 포장재는 현장 재질에 근접하도록 고른 예시다.

| 에셋 | 제작자 | 적용 |
| --- | --- | --- |
| [Stone Tile Wall](https://polyhaven.com/a/stone_tile_wall), [Granite Tile](https://polyhaven.com/a/granite_tile) | Charlotte Baglioni | 명진관 석벽과 확장 구간의 얇은 석재 마감 |
| [Concrete Tile Facade](https://polyhaven.com/a/concrete_tile_facade), [Concrete Pavement](https://polyhaven.com/a/concrete_pavement) | Charlotte Baglioni | 본관과 계단, 넓은 보도 |
| [Grass Ground](https://polyhaven.com/a/grass_ground) | Charlotte Baglioni | 잔디와 격자형 포장의 식생 |
| [Granite Wall](https://polyhaven.com/a/granite_wall) | Dimitrios Savva | 옹벽 |
| [Brushed Concrete](https://polyhaven.com/a/brushed_concrete) | Dimitrios Savva, Dario Barresi | 창턱과 계단 마감 |
| [Concrete Pavers](https://polyhaven.com/a/concrete_pavers) | Amal Kumar | 광장과 도서관 옆 보도 |
| [Asphalt 02](https://polyhaven.com/a/asphalt_02), [Bark Brown 01](https://polyhaven.com/a/bark_brown_01), [Red Brick 03](https://polyhaven.com/a/red_brick_03) | Rob Tuytel | 도로, 나무껍질과 벽돌 외벽 |
| [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) | Greg Zaal, Jarod Guest | HDR 상반구를 로그 인코딩하고 일광 방위에 맞춰 배경과 유리에 반영 |

## 학생 캐릭터

- 제공받은 `boy character 3d model.zip`의 모델과 재질을 사용했다. 과잠 등판은 제공받은 예시를 바탕으로 DONGGUK, UNIV., Since 1906을 직접 그려 별도 메시로 붙였다.
- Kevin Iglesias의 Human Mega Animations Pack에서 제공받은 남성용 Idle01, Walk01_Forward, Run01_Forward를 캐릭터 체형에 맞춰 변환했다. 원본 아카이브, FBX, Unity 프로젝트 파일은 배포물에 포함하지 않았다.

## 웹 인터페이스와 소프트웨어

- [Apple 디자인 참고 문서](https://github.com/VoltAgent/awesome-design-md/blob/main/design-md/apple/DESIGN.md)를 [프로젝트 내 문서](APPLE-DESIGN.md)로 보관했다. 시스템 서체와 파란색 강조, 여백 기준을 적용했다.
- 21st.dev 공개 페이지의 [Bottom Sheet](https://21st.dev/@f0rextasy/components/bottom-sheet), [Button Group](https://21st.dev/@clevision/components/button-group/button-group-zoom)에서 하단 패널 손잡이와 시점 조작 버튼 묶음을 참고했다. 전용 MCP와 로그인 검색 결과는 사용하지 않았다.
- [Component Gallery](https://component.gallery/components/modal/)의 모달 동작을 참고해 기본 dialog로 초점 이동과 Escape 닫기를 처리했다. [Kinetics](https://kinetics.colorion.co/)를 참고해 하단 패널에 짧은 상하 이동과 투명도 전환을 넣었다. 움직임 줄이기 설정을 지원한다.
- [Three.js](public/three-license.txt)와 [fflate](public/fflate-license.txt)는 MIT 라이선스로 사용한다. 렌더러의 C++ 코드와 GLSL, 캐릭터 변환 및 보행 처리 코드와 수목 생성 코드는 프로젝트에서 작성했다.
- [Vercel Web Analytics](https://vercel.com/docs/analytics/quickstart)의 [공식 클라이언트 패키지](public/vercel-analytics-license.txt)를 사용해 운영 사이트 방문과 유입 경로를 집계한다.
