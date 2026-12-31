# 동국대 서울캠퍼스 산책

[팔정도에서 시작](https://dongguk-world.vercel.app/) · [중앙도서관](https://dongguk-world.vercel.app/#library) · [신공학관](https://dongguk-world.vercel.app/#engineering) · [상록원](https://dongguk-world.vercel.app/#sangnokwon) · [정보문화관 P동](https://dongguk-world.vercel.app/#info-p) · [Q동](https://dongguk-world.vercel.app/#info-q) · [학생회관](https://dongguk-world.vercel.app/#student-center) · [검증 기록](research/evidence.md)

스마트폰 브라우저에서 서울캠퍼스의 야외 구간을 3인칭 또는 1인칭으로 걷는 비공식 3D 웹이다. 설치나 회원가입 없이 WebGL 2와 WebAssembly가 지원되는 브라우저에서 실행할 수 있다. 학교 현황을 일부 반영한 모형이며 실제 이동과 접근성 판단에는 [학교 안내도](https://www.dongguk.edu/campus/map/seoul)를 확인한다. 건물 내부는 탐색 범위에 포함되지 않는다.

![팔정도에서 명진관을 바라보는 3인칭 화면](research/student/plaza.jpg)

| [중앙도서관으로 이동](https://dongguk-world.vercel.app/#library) | [신공학관으로 이동](https://dongguk-world.vercel.app/#engineering) | [상록원으로 이동](https://dongguk-world.vercel.app/#sangnokwon) |
| --- | --- | --- |
| ![중앙도서관 산책 화면](research/student/library.jpg) | ![신공학관 산책 화면](research/student/engineering.jpg) | ![상록원 산책 화면](research/student/sangnokwon.jpg) |

[건물과 조경의 변경 전후 비교](research/2026-12-14/realism/README.md) · [상공 사진과 거리뷰에서 확인한 내용](research/evidence.md#2026년-12월-14일-상공-사진과-거리뷰-대조)

## 처음 걸어보기

왼쪽 위 지도를 열고 ‘바로 이동’ 또는 ‘걸어서 가기’를 고른 뒤 지도나 목록의 장소를 누른다. 걸을 때 파란 화살표를 누르면 다음 갈림길을 바라본다. 안내 중에도 원하는 쪽으로 갈 수 있다. 새로운 위치를 기준으로 경로를 조정한다.

| 동작 | 스마트폰 | 데스크톱 |
| --- | --- | --- |
| 걷기와 빠르게 걷기 | 스틱을 위로 밀면 전진, 오른쪽 사람 버튼으로 속도 전환 | WASD 또는 방향키, Shift |
| 좌우 둘러보기 | 오른쪽으로 밀면 오른쪽을 본다 | 오른쪽으로 드래그하면 오른쪽을 본다 |
| 위아래 둘러보기 | 위로 밀면 위를 본다 | 위로 드래그하면 위를 본다 |
| 3인칭 카메라 거리 | 두 손가락을 벌리면 확대, 모으면 축소 | 마우스 휠 |
| 1인칭과 3인칭 전환 | 위쪽 카메라 버튼 | V |
| 캐릭터가 보는 방향으로 시선과 거리 초기화 | 오른쪽 아래 조준점 | C |
| 팔정도 복귀 | 위쪽 둥근 화살표 | R |
| 장소 선택, 안내 보기 | 왼쪽 위 지도, 오른쪽 위 정보 버튼 | M, H |

터치스크린이 있는 PC에서도 손가락으로 밀 때는 터치 조작이, 마우스로 드래그할 때는 마우스 조작이 적용된다. [시선 회전과 확대·축소 코드](src/main.js)와 [터치·마우스 조작 테스트](tests/mobile.cjs)에서 동작을 확인할 수 있다.

## 팔정도에서 정보문화관과 학생회관까지

팔정도에서 지도를 열고 **걸어서 가기 → 학생회관**을 선택한다. 본관과 다향관 사이에서 만해광장을 끼고 내려가면 원흥관 앞을 지나 정보문화관 P동의 곡면 벽돌 외벽이 보인다. 노란 차양이 있는 P동 현관 옆으로 학생회관 앞마당이 이어진다.

Q동을 보려면 지도에서 **정보문화관 Q동**을 선택한다. P동 앞마당에서 원흥관 쪽 목재 계단으로 돌아가 건물 사이 보행로를 따른다. P동을 관통하거나 앞마당에서 아래층으로 내려가는 지름길은 확인되지 않아 열지 않았다.

| [11 · 정보문화관 P동](https://dongguk-world.vercel.app/#info-p) | [12 · 정보문화관 Q동](https://dongguk-world.vercel.app/#info-q) | [13 · 학생회관](https://dongguk-world.vercel.app/#student-center) |
| --- | --- | --- |
| ![정보문화관 P동의 좁고 긴 창과 출입구](research/north/info-p.jpg) | ![정보문화관 Q동의 콘크리트 현관과 유리문](research/north/info-q.jpg) | ![학생회관 앞 주차면에서 본 정면](research/north/student-center.jpg) |

위 화면은 Chrome의 390 × 844 모바일 화면 설정으로 촬영했다. [상공 사진, 거리뷰, 캠퍼스맵과 표고 자료를 대조한 기록](research/evidence.md#정보문화관과-학생회관)을 참고한다.

## 중앙도서관에서 신공학관을 거쳐 상록원까지

1. [중앙도서관](https://dongguk-world.vercel.app/#library)에서 지도를 열고 ‘걸어서 가기’를 선택한 뒤 신공학관을 누른다.
2. 신공학관을 둘러본 뒤 도서관 정문 쪽으로 돌아온다. 신공학관 앞에서 도서관 뒤편으로 바로 내려가는 왼쪽 샛길은 없다.
3. 명진관과 도서관 사이의 길을 따라 과학관을 지나면 상록원이 보인다. 과학관과 상록원 사이의 계단이나 주차 구역 끝의 나무 계단으로 올라갈 수 있다.

높이와 계단 단수, 동선은 모델에서 정한 값이다.

[잘못된 연결을 제거한 근거](research/evidence.md#신공학관-앞-왼쪽-갈림길-정정), [2026년 9월 거리뷰와 대조한 부분](research/evidence.md#2026년-9월-거리뷰-대조)과 [스마트폰 화면과 경로 시험](research/2026-12-14/README.md)을 확인할 수 있다.

| 광장 | 확장 구간 |
| --- | --- |
| [팔정도](https://dongguk-world.vercel.app/#plaza) | [중앙도서관](https://dongguk-world.vercel.app/#library) |
| [명진관](https://dongguk-world.vercel.app/#myeongjin) | [신공학관](https://dongguk-world.vercel.app/#engineering) |
| [본관](https://dongguk-world.vercel.app/#main) | [상록원](https://dongguk-world.vercel.app/#sangnokwon) |
| [코끼리상](https://dongguk-world.vercel.app/#elephants) | [과학관](https://dongguk-world.vercel.app/#science) |
| [건학 120주년 축시비](https://dongguk-world.vercel.app/#monument) | [도서관 계단](https://dongguk-world.vercel.app/#steps) |

## 실행과 검증

Node.js 22.23.2로 확인했다. 배포용 모델과 렌더러 바이너리가 포함돼 있다.

```sh
npm ci
npm test
npm run dev
```

- `npm run build`로 정적 파일을 만든 뒤 `npm run preview`로 번들을 확인한다. `node tests/production.mjs`는 로컬 dist와 공개 사이트의 HTML, 모델, 렌더러, 경로와 출처 파일을 비교한다.
- 개발 서버의 [34개 보행자 시야](http://localhost:5173/tests/route-views.html)에서 경사, 가림과 바닥을 비교한다. [10분 반복 측정](http://localhost:5173/tests/benchmark.html?seconds=600&mobile=1)은 탭을 전면에 둔 채 실행한다. 측정값은 해당 탭의 출력과 콘솔에서만 확인할 수 있다.
- Chrome이 있는 환경에서 `npm install --prefix tests` 후 `node tests/mobile.cjs https://dongguk-world.vercel.app/ /tmp/dgu-mobile`로 캐시를 비운 첫 조작 시간, 터치, 확대, 가로 회전과 경로 안내를 점검한다. [시험 결과와 비교 화면](research/2026-12-14/README.md)에 기기 조건을 기록했다.

## 모델과 렌더러 수정

1. 작업 전 프로젝트 기획과 [현황 조사](research/evidence.md)에서 날짜, 자료별 재사용 범위와 실측 여부를 확인한다. 범위가 달라지면 근거와 결정 이유를 함께 갱신한다.
2. C++17 컴파일러를 준비하고 `npm run model`을 실행한다. [팔정도와 건축물](modeling/campus.cpp), [남서쪽 보행면과 건물](modeling/south.hpp), [세부 입면과 가로 시설물](modeling/frontages.hpp), [만해광장 옆 내리막](modeling/north-road.hpp), [정보문화관과 학생회관](modeling/north.hpp)이 모델, 경로 입력, 압축 파일을 만든다. 이동·충돌 코드만 바꿔도 `npm run paths`를 실행해 경로와 검증용 해시를 갱신한다.
3. `npm run renderer`로 [C++ 렌더러](renderer/renderer.cpp)를 `public/assets/walk.wasm`에 다시 빌드한다. WebAssembly 대상이 포함된 clang 15 이상만 있으면 된다. [구현과 성능 제한](renderer/README.md)을 참고한다.
4. 팔정도, 명진관, 본관과 배경은 [Blender 코드](modeling/blender/build.py)로 만든다. `npm run zones -- plaza`처럼 구역 이름(`plaza`, `center`, `around`)을 주면 `public/assets`의 압축 모델과 `src`의 보행 데이터를 갱신한다. 새 구역은 [zones.js](src/zones.js)에 재질을, [paths.js](src/paths.js)와 [world.js](src/world.js)에 이름을 더한다. 치수는 [기준표](research/2026-12-31/README.md)와 [전체 평면](research/2026-12-31/campus.md)을 따른다. 사진과 같은 구도는 `tests/photo-views.html`에서 확인한다.
5. 재질을 다시 압축할 때는 `python3 modeling/materials.py`로 원본을 받고 Poly Haven 체크섬을 대조한다. 이후 `npm install --prefix modeling`과 `npm run materials`를 실행한다. 원본 재질 폴더와 압축 전 GLB는 Git에서 제외한다. [출처와 변경 사항](CREDITS.md)을 확인한다.

## 학생 캐릭터

과잠 등판의 DONGGUK, UNIV., Since 1906은 상체와 같은 관절을 따라 움직인다. [동작 처리](src/gait.js)는 실제 이동 거리에 맞춰 걸음 주기를 조절하고 대기·걷기·달리기를 섞는다. 계단에서는 양발 위치의 지면 높이를 따로 읽고 무릎과 골반을 보정한다. 1인칭에서는 캐릭터와 인물 그림자 그리기를 생략한다.

배포용 모델과 동작은 `public/assets/student.bin`에 포함돼 있어 일반 빌드에는 원본이 필요 없다. 모델을 다시 변환할 때만 [변환 스크립트](modeling/student.mjs)와 별도 보관한 과잠 GLB, Human Mega Animations Pack의 남성용 제자리 동작 세 개가 필요하다. 같은 폴더에 `HumanM@Idle01.fbx`, `HumanM@Walk01_Forward.fbx`, `HumanM@Run01_Forward.fbx`를 준비한다.

```sh
npm install --prefix modeling
node modeling/student.mjs /path/to/DONGGUK-UNIV.glb /path/to/motions
npm test
npm run build
```

## 운영

[Vercel 운영 사이트](https://dongguk-world.vercel.app/)는 이 폴더에서 Vite로 빌드한다. 정적 배포에는 서버 함수가 없다. `vercel.json`의 리전과 프로젝트 기본 함수 리전은 서울 `icn1`이다. CDN과 접속 기기의 위치는 별개다. 배포 후 실제 deployment의 regions와 lambdas, 프로젝트의 functionDefaultRegions를 확인한다.

Vercel은 `issuejong/Worksupace` 저장소에서 `dongguk-world`를 Root Directory로 사용한다. 이 폴더의 `package.json`으로 `npm run build`를 실행하고 `dist`를 배포한다. 2026년 12월 14일에 루트 설정을 바로잡고 GitHub 커밋 `a0f1aaf`로 미리보기 빌드를 확인했다. 운영 주소는 위의 공개 링크를 사용한다.

### 방문자 수와 유입 경로

Vercel에서 이 프로젝트의 **Analytics**를 열고 환경을 **Production**으로 선택한다. **Visitors**에서 방문자 수를, **Referrers**에서 방문 직전에 이용한 사이트를 확인한다. 직접 접속하거나 앱이 출처를 전달하지 않으면 유입 사이트를 확인할 수 없다. 통계는 사이트 방문자에게 표시하지 않는다.

[방문 집계 코드](src/analytics.js)는 운영 주소에서 문서를 처음 열 때만 페이지뷰를 보낸다. 새로고침은 새 페이지뷰가 될 수 있다. 쿼리와 장소 해시를 분석용 URL에서 제거하고 이동, 시선 회전, 길찾기에는 별도 이벤트를 보내지 않는다. Vercel의 [기본 집계 항목](https://vercel.com/docs/analytics/privacy-policy)에는 기기, 브라우저와 지역 등이 포함된다. [대시보드 사용법](https://vercel.com/docs/analytics/using-web-analytics)을 참고한다.
