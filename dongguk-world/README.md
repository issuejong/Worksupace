# 동국대 서울캠퍼스 산책

[팔정도에서 시작](https://dongguk-world.vercel.app/) · [정각원](https://dongguk-world.vercel.app/#temple) · [대운동장](https://dongguk-world.vercel.app/#stadium) · [혜화문](https://dongguk-world.vercel.app/#gate) · [정문](https://dongguk-world.vercel.app/#main-gate) · [치수와 근거](research/2026-12-31/campus.md) · [검증 기록](research/evidence.md)

스마트폰 브라우저에서 동국대학교 서울캠퍼스 전체를 3인칭 또는 1인칭으로 걷는 비공식 3D 웹이다. 설치나 회원가입 없이 WebGL 2와 WebAssembly가 지원되는 브라우저에서 실행할 수 있다. 2025년 항공사진과 2026년까지 공개된 사진을 보고 만든 모형이며, 실제 이동과 접근성 판단에는 [학교 안내도](https://www.dongguk.edu/campus/map/seoul)를 확인한다. 건물 내부는 탐색 범위에 포함되지 않는다.

![팔정도에서 명진관을 바라보는 3인칭 화면](research/2026-12-31/web/plaza.jpg)

| [정각원](https://dongguk-world.vercel.app/#temple) | [혜화관 앞 큰길](https://dongguk-world.vercel.app/#hyehwa) | [혜화문](https://dongguk-world.vercel.app/#gate) |
| --- | --- | --- |
| ![돌계단 아래에서 본 정각원](research/2026-12-31/web/temple.jpg) | ![혜화관과 사회과학관 사이 큰길의 동쪽 보도](research/2026-12-31/web/avenue.jpg) | ![오르막 보도에서 본 혜화문 기둥](research/2026-12-31/web/hyehwa-gate.jpg) |
| [문화관](https://dongguk-world.vercel.app/#culture) | [만해관과 종각](https://dongguk-world.vercel.app/#law) | [학림관](https://dongguk-world.vercel.app/#haklim) |
| ![이해랑예술극장 입구](research/2026-12-31/web/culture.jpg) | ![종각 옆에서 본 만해관](research/2026-12-31/web/law.jpg) | ![학림관 정면](research/2026-12-31/web/haklim.jpg) |
| 헐떡고개 | 학림관 뒤 지붕 계단 | [체육관](https://dongguk-world.vercel.app/#gym) |
| ![등나무 아치가 덮인 헐떡고개](research/2026-12-31/web/arbour.jpg) | ![돌담 마당에서 올려다본 학림관 뒤 계단](research/2026-12-31/web/haklim-rear.jpg) | ![흰 벽과 주황 기둥의 체육관](research/2026-12-31/web/gym.jpg) |
| 명진관 동쪽 길 | 도서관 옆 계단 | 동우탑 |
| ![은행이 있는 명진관 아래층 앞길](research/2026-12-31/web/hall-lane.jpg) | ![채광창 사이로 오르는 도서관 옆 계단](research/2026-12-31/web/library-side.jpg) | ![만해광장 계단에서 올려다본 동우탑](research/2026-12-31/web/dongwoo.jpg) |

화면은 모두 이 웹에서 찍었다. 사진과 나란히 놓고 고친 과정은 [치수와 근거](research/2026-12-31/campus.md)에 적었다. 비교에 쓴 사진은 저작권 때문에 저장소에 넣지 않았다.

## 처음 걸어보기

왼쪽 위 지도를 열고 ‘바로 이동’ 또는 ‘걸어서 가기’를 고른 뒤 지도나 목록의 장소를 누른다. 걸을 때 파란 화살표를 누르면 다음 갈림길을 바라본다. 안내 중에도 원하는 쪽으로 갈 수 있다. 새로운 위치를 기준으로 경로를 조정한다.

| 동작 | 스마트폰 | 데스크톱 |
| --- | --- | --- |
| 걷기와 빠르게 걷기 | 스틱을 위로 밀면 전진, 오른쪽 사람 버튼으로 속도 전환 | WASD 또는 방향키, Shift |
| 날아다니기 | 오른쪽 비행기 버튼으로 떠오르고 화살표로 오르내린다. 다시 누르면 가까운 길에 내린다 | F로 떠오르고 내린다. Space 위로, Q 아래로, Shift 빠르게 |
| 좌우 둘러보기 | 오른쪽으로 밀면 오른쪽을 본다 | 오른쪽으로 드래그하면 오른쪽을 본다 |
| 위아래 둘러보기 | 위로 밀면 위를 본다 | 위로 드래그하면 위를 본다 |
| 3인칭 카메라 거리 | 두 손가락을 벌리면 확대, 모으면 축소 | 마우스 휠 |
| 1인칭과 3인칭 전환 | 위쪽 카메라 버튼 | V |
| 캐릭터가 보는 방향으로 시선과 거리 초기화 | 오른쪽 아래 조준점 | C |
| 팔정도 복귀 | 위쪽 둥근 화살표 | R |
| 장소 선택, 안내 보기 | 왼쪽 위 지도, 오른쪽 위 정보 버튼 | M, H |

터치스크린이 있는 PC에서도 손가락으로 밀 때는 터치 조작이, 마우스로 드래그할 때는 마우스 조작이 적용된다. [시선 회전과 확대·축소 코드](src/main.js)와 [터치·마우스 조작 테스트](tests/mobile.cjs)에서 동작을 확인할 수 있다.

## 갈 수 있는 곳

지도와 목록에 있는 29곳은 모두 걸어서 이어진다. 주소 끝에 `#`과 이름을 붙이면 그곳에서 시작한다.

| 구역 | 장소 |
| --- | --- |
| 광장 | [팔정도](https://dongguk-world.vercel.app/#plaza) · [명진관](https://dongguk-world.vercel.app/#myeongjin) · [본관](https://dongguk-world.vercel.app/#main) · [코끼리상](https://dongguk-world.vercel.app/#elephants) · [건학 120주년 축시비](https://dongguk-world.vercel.app/#monument) · [법학관·만해관](https://dongguk-world.vercel.app/#law) · [다향관](https://dongguk-world.vercel.app/#dahyang) |
| 남서쪽 | [중앙도서관](https://dongguk-world.vercel.app/#library) · [신공학관](https://dongguk-world.vercel.app/#engineering) · [과학관](https://dongguk-world.vercel.app/#science) · [상록원](https://dongguk-world.vercel.app/#sangnokwon) · [도서관 계단](https://dongguk-world.vercel.app/#steps) · [원흥관](https://dongguk-world.vercel.app/#wonheung) |
| 북서쪽 | [정보문화관 P동](https://dongguk-world.vercel.app/#info-p) · [Q동](https://dongguk-world.vercel.app/#info-q) · [학생회관](https://dongguk-world.vercel.app/#student-center) · [만해광장](https://dongguk-world.vercel.app/#manhae-square) · [만해동산](https://dongguk-world.vercel.app/#manhae-hill) · [학림관](https://dongguk-world.vercel.app/#haklim) · [체육관](https://dongguk-world.vercel.app/#gym) · [후문](https://dongguk-world.vercel.app/#back-gate) |
| 동쪽 | [정각원](https://dongguk-world.vercel.app/#temple) · [동국백년비](https://dongguk-world.vercel.app/#century) · [혜화관](https://dongguk-world.vercel.app/#hyehwa) · [사회과학관·경영관](https://dongguk-world.vercel.app/#social) · [문화관·학술관](https://dongguk-world.vercel.app/#culture) · [대운동장](https://dongguk-world.vercel.app/#stadium) · [혜화문](https://dongguk-world.vercel.app/#gate) · [정문](https://dongguk-world.vercel.app/#main-gate) |

- 신공학관 앞에서 도서관 뒤편으로 바로 내려가는 왼쪽 샛길은 없다. 도서관 정문 쪽으로 돌아가야 한다. [연결을 없앤 근거](research/evidence.md#신공학관-앞-왼쪽-갈림길-정정)
- 정보문화관 P동을 관통하거나 앞마당에서 아래층으로 내려가는 길도 확인되지 않아 열지 않았다.
- 로터스관 자리는 2026년 모습대로 공사장이다. 혜화문 앞 광장은 화분으로 차를 막았고, 기둥은 오르막 중간에 있다.
- 계단 42곳은 모두 양쪽 끝이 길과 이어진다. 등나무 아치가 덮인 헐떡고개, 학림관 뒤 지붕 계단, 정보문화관 쪽문, 구름다리, 법학관에서 혜화관으로 가는 지름길도 걸을 수 있다. 명진관 동쪽 아래층 앞길과 뒤뜰 오솔길, 도서관 옆 단, 만해광장 위 동우탑에도 갈 수 있다. [계단과 샛길의 자리](research/2026-12-31/campus.md#계단과-샛길)
- 정문에서 경영관 마당으로 오르는 계단은 실제로는 건물 안에서 꺾여 올라간다. 이 웹은 한 자리에 바닥을 하나만 둘 수 있어 건물 옆으로 곧게 폈다.

## 실행과 검증

Node.js 22.23.2로 확인했다. 배포용 모델과 렌더러 바이너리가 포함돼 있다.

```sh
npm ci
npm test
npm run dev
```

- `npm run build`로 정적 파일을 만든 뒤 `npm run preview`로 번들을 확인한다. `node tests/production.mjs`는 로컬 dist와 공개 사이트의 HTML, 모델, 렌더러, 경로와 출처 파일을 비교한다.
- 시험은 파일별로 나눠 동시에 돌릴 수 있다. `route-a`, `route-b`, `route-c`가 29곳 사이의 모든 길을 실제 이동 함수로 걷는다. `stairs`는 계단마다 양방향으로 오르내리고, `reach`는 걸을 수 있는 바닥이 모두 팔정도에서 이어지는지 확인한다. `fly`는 빠르게 날아도 지붕을 뚫지 않는지, 어디서 내려도 길에 서는지 확인한다.
- 개발 서버의 [29곳 도착 화면](http://localhost:5173/tests/route-views.html)에서 경사, 가림과 바닥을 한 번에 본다. `http://localhost:5173/tests/photo-views.html?at=x,y,z,방향,위아래,기울기&f=초점거리`로 사진과 같은 구도를 만든다. [10분 반복 측정](http://localhost:5173/tests/benchmark.html?seconds=600&mobile=1)은 탭을 전면에 둔 채 실행한다. 측정값은 해당 탭의 출력과 콘솔에서만 확인할 수 있다.
- Chrome이 있는 환경에서 `npm install --prefix tests` 후 `node tests/mobile.cjs https://dongguk-world.vercel.app/ /tmp/dgu-mobile`로 캐시를 비운 첫 조작 시간, 터치, 확대, 가로 회전과 경로 안내를 점검한다. [시험 결과와 비교 화면](research/2026-12-14/README.md)에 기기 조건을 기록했다.

## 모델과 렌더러 수정

1. 작업 전 [전체 평면과 높이](research/2026-12-31/campus.md), [팔정도와 명진관 기준](research/2026-12-31/README.md), [이전 조사](research/evidence.md)에서 날짜와 측정·추정 여부를 확인한다. 범위가 달라지면 근거와 결정 이유를 함께 갱신한다.
2. 건물과 땅은 모두 Blender 5.2의 [파이썬 코드](modeling/blender/build.py)로 만든다. `npm run zones -- east`처럼 구역 이름을 주면 `public/assets`의 압축 모델과 `src`의 보행 자료를 함께 만들고 길찾기와 지붕 높이를 갱신한다. 이름을 빼면 일곱 구역을 세 개씩 동시에 만든다. 모양을 잡는 동안에는 `DRAFT=1 npm run zones -- --only-models east`로 음영 계산과 길찾기를 건너뛴다.

| 구역 | 만드는 코드 | 내용 |
| --- | --- | --- |
| `ground` | [layout.py](modeling/blender/layout.py), [terrain.py](modeling/blender/terrain.py), [outdoor.py](modeling/blender/outdoor.py), [woods.py](modeling/blender/woods.py), [marks.py](modeling/blender/marks.py), [town.py](modeling/blender/town.py) | 도로와 비탈, 계단, 나무, 차선과 주차된 차, 주변 주택가 |
| `plaza` | [plaza.py](modeling/blender/plaza.py), [myeongjin.py](modeling/blender/myeongjin.py), [monuments.py](modeling/blender/monuments.py), [flora.py](modeling/blender/flora.py) | 팔정도, 명진관, 조형물 |
| `center` | [bongwan.py](modeling/blender/bongwan.py), [lawhall.py](modeling/blender/lawhall.py) | 본관, 법학관·만해관, 다향관 |
| `south` | [library.py](modeling/blender/library.py), [science.py](modeling/blender/science.py), [engineering.py](modeling/blender/engineering.py), [wonheung.py](modeling/blender/wonheung.py) | 중앙도서관, 과학관, 상록원, 신공학관, 남산학사, 원흥관 |
| `north` | [info.py](modeling/blender/info.py), [student.py](modeling/blender/student.py), [haklim.py](modeling/blender/haklim.py), [manhae.py](modeling/blender/manhae.py) | 정보문화관, 학생회관, 계산관, 학림관, 체육관, 금강관, 반야관, 명심관, 만해광장, 후문 |
| `east` | [hyehwa.py](modeling/blender/hyehwa.py), [social.py](modeling/blender/social.py), [culture.py](modeling/blender/culture.py), [temple.py](modeling/blender/temple.py), [gates.py](modeling/blender/gates.py), [stadium.py](modeling/blender/stadium.py) | 혜화관, 사회과학관·경영관, 문화관, 학술관, 박물관, 정각원, 종각, 두 문, 대운동장, 조소실습장 |
| `around` | [around.py](modeling/blender/around.py) | 남산, 시가지, 먼 산 |

3. 길과 계단, 건물 윤곽은 [layout.py](modeling/blender/layout.py) 한 곳에 있다. 길 위의 지붕과 담, 마당의 시설은 [passages.py](modeling/blender/passages.py)가 `south`, `north`, `east` 구역에 나눠 더한다. 재질은 [zones.js](src/zones.js)에 이름을 더하고, 되풀이하는 나무·차·가로등·게시판은 [props.py](modeling/blender/props.py), [cars.py](modeling/blender/cars.py), [furniture.py](modeling/blender/furniture.py)에 한 번만 만든 뒤 `kit.put`으로 놓는다. 이동·충돌 코드나 장소 목록만 바꿨을 때는 `npm run paths`를 실행한다.
4. `npm run renderer`로 [C++ 렌더러](renderer/renderer.cpp)를 `public/assets/walk.wasm`에 다시 빌드한다. WebAssembly 대상이 포함된 clang 15 이상만 있으면 된다. [구현과 성능 제한](renderer/README.md)을 참고한다.
5. 재질을 다시 압축할 때는 `python3 modeling/materials.py`로 원본을 받고 Poly Haven 체크섬을 대조한다. 이후 `npm install --prefix modeling`과 `npm run materials`를 실행한다. `mj_`로 시작하는 재질은 [textures.py](modeling/blender/textures.py)가 직접 그린다. 원본 재질 폴더는 Git에서 제외한다. [출처와 변경 사항](CREDITS.md)을 확인한다.

[날기](src/fly.js)는 [roofs.mjs](modeling/roofs.mjs)가 모델에서 잰 1 m 간격의 지붕 높이(`roofs.bin`)를 보고 앞의 건물과 비탈을 미리 넘는다. 전봇대와 난간처럼 가는 것과 나무는 높이에 넣지 않았다. 모델만 바꿨을 때는 `npm run roofs`로 다시 잰다.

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
