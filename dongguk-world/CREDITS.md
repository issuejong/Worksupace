# 자료 출처와 반영 범위

## 공개 지도와 학교 관련 자료

캠퍼스 밖 건물 윤곽은 [OpenStreetMap 기여자](https://www.openstreetmap.org/copyright)의 자료를 지역 좌표로 바꾸고 단순화했다. ODbL 1.0에 따라 웹에서 쓰는 자료를 [주변 건물 좌표](https://dongguk-world.vercel.app/assets/around.tsv)로 공개한다. 만드는 방법은 [around.py](research/around.py)에, 결과는 [around.npz](modeling/blender/around.npz)에 있다.

캠퍼스 안의 건물과 길, 북쪽·서쪽 주택가의 지붕 자리는 카카오맵 스카이뷰(2025년)를 보고 직접 재거나 [코드](research/town.py)로 찾았다. 입면은 학교 누리집과 학교 신문의 사진을 보고 다시 그렸다. 사진과 지도 화면은 치수와 색을 읽고 비교하는 데만 썼고, 이미지는 저장소와 배포물에 넣지 않았다. 보행면, 충돌 판정, 조형물과 건축적 세부는 프로젝트에서 구성했다. [자료별 날짜와 사실 확인](research/evidence.md), [건물별 근거와 추정](research/2026-12-31/campus.md)을 참고한다.

남산과 먼 산의 높이는 [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/)(Mapzen, SRTM 등 공개 고도 자료)를 썼다. 교내 높이는 서울특별시 열린데이터광장의 [등고선과 표고점](https://data.seoul.go.kr/dataList/OA-22241/F/1/datasetView.do)을 기준으로 삼았다.

## Poly Haven 재질

아래 에셋은 [Poly Haven CC0](https://polyhaven.com/license)로 제공된다. WebP로 다시 인코딩한 색상, 요철과 표면 특성 지도를 셰이더에서 함께 사용한다. 명진관 돌벽과 광장 포장, 화강석, 나뭇잎 재질은 [textures.py](modeling/blender/textures.py)와 [leaves.py](modeling/blender/leaves.py)로 직접 그렸고, 판넬 줄눈·콘크리트·쪼갠 돌·바둑판 보도 등은 셰이더가 계산한다.

| 에셋 | 제작자 | 적용 |
| --- | --- | --- |
| [Grass Ground](https://polyhaven.com/a/grass_ground) | Charlotte Baglioni | 잔디, 흙, 숲 바닥 |
| [Concrete Pavement](https://polyhaven.com/a/concrete_pavement) | Charlotte Baglioni | 시멘트벽과 넓은 보도 |
| [Granite Wall](https://polyhaven.com/a/granite_wall) | Dimitrios Savva | 옹벽 |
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
