# 팔정도와 주변 건물의 현황 근거

2026년 12월 13일 조사 · [프로젝트 개요](../README.md)

> 2026년 12월 31일부터 모델의 치수와 위치는 [캠퍼스 전체 평면](2026-12-31/campus.md)과 [팔정도와 명진관 기준](2026-12-31/README.md)을 따른다. 아래는 그 전에 조사한 기록이라, 언급한 C++ 모델 파일과 좌표 파일은 지금 저장소에 없다.

## 최신 모습과 옛 자료가 달라지는 지점

| 대상 | 근거로 확인한 내용 | 추가로 확인할 것 |
| --- | --- | --- |
| 팔정도 광장 | [동국대 캠퍼스 소개](https://mba.dongguk.edu/page/940)에 여덟 갈래 길, 청동 불상, 흰 코끼리상과 명진관·본관의 위치 관계가 설명돼 있다. | 최근 포장재와 줄눈 방향, 잔디 경계, 수목과 벤치 배치. 광장 중심 좌표만으로 조형물의 위치를 지정하지 않는다. |
| 코끼리상 주변 | [학교 명소 안내](https://www.dongguk.edu/page/655)에 따르면 2019년 주변 조경이 바뀌었다. [2026년 3월 공고](https://gm.dongguk.edu/article/bid/detail/207440?category_cd=&pageIndex=18&searchCondition=&searchKeyword=)는 보수 입찰 기록이다. | 공사 완료·도색 여부, 현재 화단 모양, 조형물 재현 권리. 입찰에 적힌 기한만으로 준공을 판단할 수 없다. |
| 팔정도 동판 | [2025년 1월 제막 기록](https://www.dongguk.edu/article/SCHOOLEVENTS/detail/26758535)으로 설치 사실을 확인했다. | 바닥이나 구조물과 만나는 형태, 방향, 가로세로 크기. |
| 본관 앞 잔디밭 | [학교의 축시비 설치 기록](https://www.dongguk.edu/article/SCHOOLEVENTS/detail/26766332)에 따르면 2026년 9월 18일 설치, 21일 제막, 22일 보도다. 오석 시비석은 2,640 × 1,300 × 400 mm, 받침석은 1,600 × 300 × 700 mm다. | 정확한 좌표와 바라보는 방향을 확인한다. 비문 전문과 학교 보도사진은 이 기록에 포함하지 않았다. |
| 명진관·본관 외벽 | [학교 캠퍼스맵](https://www.dongguk.edu/campus/map/seoul)에서 명칭을 확인했다. 아래 지도에는 평면 윤곽과 높이가 있다. | 최근 정면·사선 자료, 창틀 간격, 현관 깊이, 계단 단수, 지면과 문턱의 높이 차를 확인해야 한다. |

학교 글은 해당 사실을 대조할 근거다. 학교 사진·도면을 3D 재구성이나 재배포에 쓸 권한은 확인되지 않았다.

### 캠퍼스 동쪽에서 바뀐 보행 환경

- **동호로** — [학교의 2026년 7월 1일 안내](https://www.dongguk.edu/article/GENERALNOTICES/detail/26765284)에서 평탄화공사 완료와 동대입구역 6번 출구부터 앰배서더호텔 사이의 보행로 전면 개통을 확인했다. 2023년 등고선만으로 공사 후의 보행로 경사를 재현하기 어렵다.
- **옛 박물관 부근** — [2026년 9월 7일 공사 안내](https://www.dongguk.edu/article/GENERALNOTICES/detail/26766129)에 로터스관 신축 현장이 명시됐다. [지도에 남은 박물관 윤곽](https://www.openstreetmap.org/way/268782780)의 현황과 공사 경계를 대조한다. 공사 후 조감도는 현재의 보행 공간을 판단할 근거로 쓰지 않는다.

## 지도와 표고

지도 데이터 © [OpenStreetMap 기여자](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [조사 범위의 원본 API](https://api.openstreetmap.org/api/0.6/map?bbox=126.9955,37.5540,127.0040,37.5620)

| 객체 | 지도 객체 편집일 | 확인한 태그 또는 구조 |
| --- | --- | --- |
| [서울캠퍼스 경계](https://www.openstreetmap.org/way/268230784) | 2026-03-15 | 학교 구역을 고르는 경계. 내부 객체들은 각각 편집일이 다르다. |
| [팔정도](https://www.openstreetmap.org/relation/10886394) | 2021-03-25 | 외곽 1개와 안쪽 녹지 경계 8개로 구성된 관계 객체다. |
| [명진관](https://www.openstreetmap.org/way/268231222) | 2020-08-23 | 12 m, 3층으로 기록됨 |
| [본관](https://www.openstreetmap.org/way/270032443) | 2020-08-23 | 15.7 m, 4층으로 기록됨 |
| [중앙도서관](https://www.openstreetmap.org/way/268231333) | 2017-01-24 | 높이와 층수 태그가 없음 |

조사 범위는 동경 126.9955–127.0040도, 북위 37.5540–37.5620도다. 건물은 닫힌 `building` 도형에서 중복된 끝점을 뺀 꼭짓점의 평균 위치가 교내인 경우를 집계했다. 31개 중 19개에 높이가 있었고, 4개에는 층수만 있었다. 8개에는 둘 다 없었다. 길은 선의 꼭짓점 평균 위치를 기준으로 집계했다. `highway=steps` 20개 구간에서 계단별 단수와 높이 차를 확인할 수 없었다. 이 집계는 지도 자료의 충실도를 점검하는 용도다. 현장 건물 수, 측량 성과 또는 무장애 이동 경로로 해석할 수 없다.

[동국대 연혁](https://www.dongguk.edu/page/72)의 준공 기록을 보면 명진관은 3층, 대학본부는 4층이다. 지도에 적힌 층수와 일치한다. 실제 지붕 높이와 현재 증개축 상태는 이 기록만으로 확인할 수 없다.

[서울시 경사도 자료](https://data.seoul.go.kr/dataList/OA-22241/F/1/datasetView.do)는 2023년 기준 표고점과 등고선 SHP를 제공한다. 파일 갱신일과 지형 기준 연도가 다르다. [두 원본 ZIP을 대조한 결과](checks.md) 팔정도 외곽 안의 표고점은 1개다. 현관과 계단 양 끝의 높이는 별도 확인이 필요하다.

## 과거 사진과 이용 조건

| 자료 | 파일 설명에 기재된 날짜 | 원본 크기 | 현재 판단 |
| --- | --- | --- | --- |
| [팔정도](https://commons.wikimedia.org/wiki/File:DONGGUK_UNIVERSITY_%ED%8C%94%EC%A0%95%EB%8F%84.jpg) | 2009-04-17 | 4,970 × 2,268 | 조경 변경 전의 기록 |
| [팔정도 풍경](https://commons.wikimedia.org/wiki/File:DONGGUK_UNIVERSITY_%ED%8C%94%EC%A0%95%EB%8F%84_%ED%92%8D%EA%B2%BD.jpg) | 2010-04-12 | 1,575 × 1,237 | 조경 변경 전의 기록 |
| [겨울 명진관](https://commons.wikimedia.org/wiki/File:Winter_in_DONGGUK_UNIVERSITY_%EB%AA%85%EC%A7%84%EA%B4%80.jpg) | 2013-02-04 | 1,280 × 853 | 최근 외벽·식생과 교차 확인 필요 |

세 파일 모두 설명 페이지의 저작자 표기는 DONGGUK UNIVERSITY이며 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/deed.ko)이 명시돼 있다. 파일 설명과 이용 조건을 조사했다. 사진을 재사용할 경우 출처·저작자·라이선스·변경 내역을 표시하고, 변경해 공유하는 부분에는 동일조건을 적용한다. 인물이나 조형물 등 별도 권리도 검토한다. [Main square of Dongguk University](https://commons.wikimedia.org/wiki/File:Main_square_of_Dongguk_University.JPG)는 경주캠퍼스라서 서울캠퍼스 자료에서 제외했다.

[Google Street View 지침](https://about.google/brand-resource-center/products-and-services/geo-guidelines/)은 캡처와 영상에서의 데이터 생성을 제한한다. [네이버 Maps 약관 제7조 9·11항](https://xv-ncloud.pstatic.net/images/provision/%5B%EB%AF%BC%EA%B0%84%5DMaps%EC%84%9C%EB%B9%84%EC%8A%A4%EC%9D%B4%EC%9A%A9%EC%95%BD%EA%B4%80_v0.4_%28CLEAN%29_1742433558704.pdf#page=2)은 허용 범위 밖의 가공·복제와 결과 데이터의 별도 저장을 제한한다. 거리뷰 이미지나 타일을 추출해 모델을 만들거나 재질로 쓰는 방법은 채택하지 않았다.

## 후속 조사 기록 양식

한 장소에서도 건물 형태, 바닥 높이, 표면 재질은 각기 다른 근거가 필요하다. 아래 항목별로 확인할 때마다 마지막으로 확인한 모습을 갱신한다.

| 장소와 세부 부위 | 확인한 사실과 추정 구분 | 촬영·설치일 / 게시일 | 원본 링크와 권리자 | 허용 범위와 표기 조건 | 추가 확인 사항 |
| --- | --- | --- | --- | --- | --- |
| 본관 앞 축시비 | 설치와 치수 확인, 세부 배치 미확인 | 2026-09-18 / 2026-09-22 | [동국대학교](https://www.dongguk.edu/article/SCHOOLEVENTS/detail/26766332) | 설치 사실과 수치만 기록 | 위치·방향, 조각 및 비문 관련 권리 |

## 2026년 12월 13일 보행 구간 확장

- **팔정도**　[명진관 앞 네이버 거리뷰](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=taiAO14-JVRer0uRcmAolQ,48.56,-10.84,80,Float)에서 2026년 9월로 표시된 시점의 광장과 건물, 조경이 달랐던 옛 사진을 대조했다. 관찰한 석조물의 빈 부분, 잔디 블록과 붉은 도로 가장자리, 명진관 현관 아치와 계단의 인상을 참고했다. 거리뷰·지도 타일의 이미지를 추출하거나 3D 재구성에 입력하지 않았다. 별도로 만든 불상·코끼리상, 축시비의 방향과 잔디 경계, 조경 밀도는 근사치다.
- **중앙도서관**　[정림건축의 설계 개요](https://junglim.com/dongguk-university-central-library/)에 따르면 2001년 준공 당시 지하 3층, 지상 3층이었다. 2층 진입부와 차양, 석재와 알루미늄, 서쪽 루버를 참고했다. [학교 연혁 자료](https://www.dongguk.edu/resources/pdf/woa_2022.pdf#page=46)의 2009년 4층 증축을 반영해 7개 층을 구성했다. 층고와 주 출입문의 위치, 기둥 간격은 추정이다.
- **신공학관**　[학교 건물 소개](https://linc.dongguk.edu/public/press/24)와 [학교 공지](https://www.dongguk.edu/article/GENERALNOTICES/detail/26763029)로 지상 10층을 확인했다. 9층 쪽 상부 진입을 가정했다. 고저차가 큰 곳에서 하층이 가려지는 방식과 출입구 캐노피, 진입로 폭은 실측이 필요하다.
- **상록원과 과학관**　[학교 식당 안내](https://www.dongguk.edu/page/202), [동대신문의 상록원 관련 기사](https://www.donggukmedia.com/news/articleView.html?idxno=41452), [서울캠퍼스 안내도](https://www.dongguk.edu/campus/map/seoul)를 확인했다. 상록원 학생식당의 굴곡진 평면, 과학관과 상록원 사이의 길을 모델에 반영했다. 출입문과 간판은 독자적인 표현이다.
- **보행면**　[서울시 2023년 지형 확인 결과](checks.md)는 단차를 이해하는 참고 자료다. 초기판에서 신공학관 쪽과 도서관 뒤편 계단을 연결한 부분은 12월 14일 제거했다. 현재 도서관 뒤편 계단 하단은 광장보다 7.2 m 낮게, 상록원 앞은 광장보다 3.1 m 높게 설정했다. 웹 모형 안의 길찾기와 보행을 위한 값이며 학교의 표고나 실제 계단 수를 나타내지 않는다.

### 지도 편집일과 적용 범위

[광장 일대 입력](../public/assets/outlines.tsv)과 [보행로 일대 입력](../public/assets/paths.tsv)을 제공한다. © OpenStreetMap 기여자, [ODbL 1.0](https://www.openstreetmap.org/copyright). 좌표 변환은 [extension.py](extension.py)를 참고한다. 편집일은 최신 외관의 촬영 시점과 다를 수 있다.

| 입력 | 지도 편집일 | 반영 항목 |
| --- | --- | --- |
| [중앙도서관](https://www.openstreetmap.org/way/268231333) | 2017-01-24 | 외곽선과 방향 |
| [신공학관](https://www.openstreetmap.org/way/268231941) | 2022-03-17 | 출입로에 인접한 굴곡과 건물 배치 |
| [상록원](https://www.openstreetmap.org/way/270031929) | 2026-03-15 | 곡선 외벽의 평면 |
| [과학관](https://www.openstreetmap.org/way/270032326) | 2020-08-23 | 골목과 나란한 긴 외벽 |
| [미디어센터](https://www.openstreetmap.org/way/1346181912) | 2024-12-25 | 도서관 앞의 작은 건물 |
| 도로 270031932, 보행로 272227727, 272259352·353·519·520, 계단 272227728·272259521 | 2014–2017 | 길의 방향과 공유 지점을 확인한다. 272259519는 연결 여부 대조용이며 보행면에서 제외했다. 통행 폭, 난간과 경사는 모형 수치다. |

실제 이용 허가가 확인된 사진 재질, 지도 입력과 프로그램의 상세 내역은 [출처 기록](../CREDITS.md)에 적었다.

## 2026년 9월 거리뷰 대조

2026년 12월 13일 네이버 지도에서 아래 지점을 열어 시야를 직접 돌려 보았다. 해당 지점에서 최신으로 표시된 촬영 월은 2026년 9월이었다. 이 링크는 확인한 시선을 다시 찾기 위한 것이다. 거리뷰 캡처, 파노라마, 타일과 추출 좌표는 저장소와 웹 배포에 포함하지 않았다. 건물의 바닥 윤곽은 위의 OSM 공개 도형을 기준으로 삼았다.

| 위치와 확인한 방향 | 모형에 반영한 특징 | 추정이 남은 부분 |
| --- | --- | --- |
| [중앙도서관 정문](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=kZWcLhvXi9PbPJf3WAEFjg,-63.05,3.33,80,Float) | 밝은 석재 문틀, 상단 보, 천장의 원형 개구부, 오른쪽 C10 글자, 안으로 들어간 유리문, 원통형 볼라드, 옆 목재 건물 | 출입구의 깊이, 기둥의 금속 장식과 포장 규격. 임시 홍보물은 생략했다. |
| [명진관과 도서관 사이](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=maXUQj2ZUjJDaqfqp1F1hw,-174.11,-13.94,80,Float) | 도로 양쪽의 백색·황색 선, 붉은 가장자리, 옹벽과 난간, 줄지어 선 나무, 낮은 경사 유리 | 경사 변화와 화단 길이, 수목 수 |
| [도서관 뒤쪽](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=0LqP3suA9i9bvD6lVh0GGA,-5.65,10,80,Float)과 [계단 쪽](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=0LqP3suA9i9bvD6lVh0GGA,-94.44,-7.59,80,Float) | 상부 세로결 청록색 판, 띠창, 경사 주차면과 녹색 고임목, 두 갈래 조명 | 하부 계단 수와 연결 통로 길이 |
| [필동로1길에서 올려다본 신공학관](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=FBNFbA-vpWfx1ykcrTMYRA,138.89,59.85,80,Float) | 밝은 수직 돌출부와 창 앞의 황토·연보라색 수평 차양 | 도서관에서 이어지는 상부 출입문 정면은 같은 시기의 거리뷰에서 직접 확인하지 못했다. [학교 생활관 안내](https://dorm.dongguk.edu/page/2121)의 계단과 엘리베이터 방향을 참고해 연결했다. |
| [상록원 입구와 과학관 사이](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=j-w9RPRobXlKGSYP2xlPMw,105.41,9.87,80,Float) | 노출 콘크리트에 남은 거푸집 자국, 청록색 격자창, 둥근 짙은 차양, 외부 계단과 곡면 | 계단의 단수, 출입문 위치와 곡률 |
| [상록원 옆 숲 방향](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=j-w9RPRobXlKGSYP2xlPMw,162.76,10,80,Float)과 [도서관 방향](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=j-w9RPRobXlKGSYP2xlPMw,-5.65,2.25,80,Float) | 화분과 나무 계단, 주차면과 차량을 배치한 오르막 | 차량 위치와 색, 숲 방향 계단의 끝점은 모형에서 정했다. |

[입면 생성 코드](../modeling/frontages.hpp), [보행면](../modeling/south.hpp), [재질 셰이더](../renderer/shaders.hpp)와 [구간별 화면](2026-12-14/README.md)을 함께 검토할 수 있다. 낙차와 계단 길이는 측량 전까지 실제 길 안내에 사용하지 않는다.

## 신공학관 앞 왼쪽 갈림길 정정

2026년 12월 14일, 중앙도서관에서 신공학관으로 갈 때 왼쪽에 내려가는 길이 없다는 사용자 지적을 반영했다. 이전 판에서는 서로 떨어진 두 길의 끝을 임의로 연결했다. 새 길을 추가할 때는 기존 길과 만나는 지점을 먼저 확인한다. 확인되지 않은 연결은 보행면과 안내에서 제외한다.

- [동국대 남산학사 찾아오시는 길](https://dorm.dongguk.edu/page/2121)은 도서관·본관 옆 계단을 거쳐 신공학관 내부에서 엘리베이터를 타는 경로를 안내한다.
- [신공학관 보행로 272227727](https://www.openstreetmap.org/way/272227727)은 노드 2771832269에서 [계단 272227728](https://www.openstreetmap.org/way/272227728)과 만난다. 신공학관 쪽 끝점은 4937083845다. [하단 길 272259519](https://www.openstreetmap.org/way/272259519)의 시작점 4627816133과 연결되는 교차점이 없다. 공개 지도에서 길이 빠지는 경우가 있으므로, 이 차이만으로 현황을 단정하지 않는다.
- [도로 270031932](https://www.openstreetmap.org/way/270031932)와 보행로의 공유 노드 2515541624를 찾고 도로의 굴곡을 양방향 길 안내에 반영했다. 신공학관에서 상록원으로 이동하면 중앙도서관 정문 쪽으로 돌아와 명진관과 도서관 사이 길을 지난다. [도서관 뒤편 계단 272259521](https://www.openstreetmap.org/way/272259521)은 상록원 방향 도로 쪽에서만 접근한다.
- 잘못 그린 계단 네 구간, 연결로, 부속 난간과 가로등, 근거 없는 방향 표지를 제거했다. [자동 시험](../tests/route.test.js)은 이전 갈림길의 보행면과 충돌, 신공학관에서 상록원·도서관 계단으로 가는 길과 역방향을 검증한다. 지도와 실제 이동에는 동일한 보행면을 사용한다.

실측이나 현재 사진으로 확인되지 않은 신공학관 상부 현관과 건축 세부는 기존 모형의 한계다. 실제 건물의 증거로 사용하지 않는다.

## 2026년 12월 14일 상공 사진과 거리뷰 대조

[네이버 위성지도](https://map.naver.com/p?c=14137513.72,4517150.84,18.24,0,0,2,adh)와 [카카오맵 스카이뷰](https://map.kakao.com/?map_type=TYPE_SKYVIEW&urlLevel=2&q=%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84)에서 광장의 여덟 갈래 길, 조형물과 건물의 상대 위치, 주차열 방향, 도서관 양쪽의 지붕과 보행로를 눈으로 비교했다. 두 화면 모두 국토지리정보원 표기가 있다. 촬영일과 촬영 플랫폼이 확인되지 않아 서로 다른 날짜에 위성이 촬영한 사진 두 장으로 간주할 수 없다. [구글맵 위성 레이어](https://www.google.com/maps/@37.5578434,126.9994465,280m/data=!3m1!1e3?hl=ko)는 이번 환경에서 도로와 지명만 표시돼 대조에서 제외했다.

건물 윤곽에는 공개 OSM 자료를 쓰고, 거리뷰는 재료와 형상을 눈높이에서 확인하는 데 썼다. 아래 지점은 모두 네이버 거리뷰에 2026년 9월로 표시됐다. 사진을 웹에 싣거나 재질·메시 생성에 입력하지 않았다. 광장의 행사 장식과 임시 현수막은 생략했다.

| 관찰 지점 | 모델에 반영한 내용 | 남은 차이 |
| --- | --- | --- |
| [팔정도 화단](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=taiAO14-JVRer0uRcmAolQ,30,2,59,Float)과 [북쪽에서 본 조형물](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=gJW1pWECIWEE6DOvLPguZA,161,3,43,Float) | 낮게 벌어진 소나무 가지, 밝은 활엽수, 석조물의 기둥과 매달린 장식, 코끼리상 둘레의 관목, 잔디 블록과 석판의 구분 | 조각 형상과 녹청, 나무 높이, 수량과 간격은 근사치다. |
| [명진관 계단](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=taiAO14-JVRer0uRcmAolQ,178,16,80,Float) | 석재 줄눈과 창의 세로 분할, 중앙 아치와 기둥, 계단 모서리와 양옆의 식재 | 현수막 뒤 창과 탑 상부, 창 깊이와 단수는 미측량이다. |
| [법학관 앞](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=LpUPip6l3jdNdiczpMHXuA,12,4,80,Float)과 [다향관 쪽 도로](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=gJW1pWECIWEE6DOvLPguZA,78,7,80,Float) | 동쪽의 직각 주차면, 북쪽의 평행 주차열, 긴 유리창과 석재 띠, 처마와 기둥 | 차량 대수·색과 상세 치수는 특정 시각의 주차 현황을 재현하지 않는다. |
| [중앙도서관 정문](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=kZWcLhvXi9PbPJf3WAEFjg,-63.05,3.33,80,Float)과 [명진관 옆길](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=maXUQj2ZUjJDaqfqp1F1hw,-174.11,-13.94,80,Float) | 원형 천창 아래 유리문의 가로·세로 틀과 청록색 판, 옆 목조 건물의 붉은 차양, 석축의 난간과 배수관 | 유리 안쪽은 반사와 가상 실내로 표현한다. |
| [신공학관 아래 도로](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=FBNFbA-vpWfx1ykcrTMYRA,138.89,59.85,80,Float) | 기존 차양과 기둥의 재질, 상부 보행로에서 보이는 식생과 유리 반사를 조정했다. | 같은 시기의 상부 출입구 정면을 확인하지 못했다. 기존 보행로에 새 갈림길을 추가하지 않았다. |
| [상록원과 과학관 사이](https://map.naver.com/p/search/%EB%8F%99%EA%B5%AD%EB%8C%80%ED%95%99%EA%B5%90%20%ED%8C%94%EC%A0%95%EB%8F%84?c=17.00,0,0,0,adh&p=j-w9RPRobXlKGSYP2xlPMw,85,10,80,Float) | 곡면 차양과 외부 계단, 앞마당 포장, 과학관의 하부 창살과 상층의 깊은 차양, 배수관 | 두 건물 사이의 폭, 계단의 깊이, 층간 높이는 근사치다. |

[다향관 윤곽](https://www.openstreetmap.org/way/270032444)과 [동쪽 복합 건물의 윤곽](https://www.openstreetmap.org/way/268231221)은 2020년 8월 23일에 수정된 OSM 객체다. 동쪽 객체의 명칭은 만해관이며 네이버 거리뷰에는 광장을 보는 면에 법학관이 표시된다. 원래 이름과 정점은 [배포 자료](../public/assets/paths.tsv)에 보존하고 광장 방향에 관찰한 외관을 적용했다. 전체 건물의 최신 명칭이나 높이를 확정한 것은 아니다. 배경용 건물에 새 출입 동선을 연결하지 않았다.

[남산 디오라마](https://namsan-summit.bouncydell16.chatgpt.site/)의 근경과 [참고 글](https://gall.dcinside.com/mgallery/board/view/?id=ai_utilize&no=236888)에 나온 건물의 입체감은 유리 반사와 음영, 조경 밀도를 조정하는 데 참고했다. 외부 작품의 코드와 모델은 포함하지 않았다. [브라우저 화면과 확인 절차](2026-12-14/realism/README.md)에서 변경 전후를 비교할 수 있다.

## 정보문화관과 학생회관

### 상공 사진과 거리뷰

[네이버 위성지도](https://map.naver.com/p/search/동국대학교%20정보문화관?c=18.00,0,0,2,adh)에서 본관·다향관 사이부터 만해광장 옆 굴곡, 원흥관 뒤편, P동과 Q동의 간격, 학생회관 앞마당까지 이어서 확인했다. 상공 사진의 촬영일과 촬영 플랫폼은 확인되지 않았다. 아래 거리뷰 링크는 각 지점에서 최신으로 표시된 **2026년 9월** 촬영분이다. 학교 사진과 지도의 영상은 형태를 비교할 때만 사용했다.

| 관찰 자료 | 모델에 반영한 내용 |
| --- | --- |
| [만해광장 쪽 횡단보도](https://map.naver.com/p/search/동국대학교%20정보문화관?c=18.00,0,0,2,adh&p=6VpFX4a-p4jrmcQ9bd1IMA,-64.08,5.7,80,Float)와 [원흥관 쪽 갈림길](https://map.naver.com/p/search/동국대학교%20정보문화관?c=18.00,0,0,2,adh&p=y-HFB_i-1HKhmPULLUPXXQ,-175.14,10,80,Float) | 내리막 가장자리 포장과 횡단보도, 가로수, 원흥관 쪽 목재 계단과 난간을 구성했다. |
| [정보문화관 곡면](https://map.naver.com/p/search/동국대학교%20정보문화관?c=18.00,0,0,2,adh&p=lgvVUhUsTeN1GbJlaRF7nQ,-101.99,10,80,Float)과 [P동 현관](https://map.naver.com/p/search/동국대학교%20정보문화관?c=18.00,0,0,2,adh&p=VYp_GS4K2NmsQ1sHoaCBkw,-111.58,-0.97,80,Float) | 붉은 벽돌 외벽을 따라 좁은 세로창, 띠창과 민트색 차양을 배치했다. 콘크리트 벽면과 기둥, 카페의 노란 차양을 구별했다. |
| [두 건물 사이](https://map.naver.com/p/search/동국대학교%20정보문화관?c=18.00,0,0,2,adh&p=VYp_GS4K2NmsQ1sHoaCBkw,-60.06,25.22,80,Float), [학생회관 정면](https://map.naver.com/p/search/동국대학교%20정보문화관?c=18.00,0,0,2,adh&p=VYp_GS4K2NmsQ1sHoaCBkw,-33.97,5.83,80,Float)과 [주차 구역](https://map.naver.com/p/search/동국대학교%20정보문화관?c=18.00,0,0,2,adh&p=bmvJZoKiR8zgR_SsK4xtVg,-175.14,10,80,Float) | 학생회관의 분홍빛 다각형 계단탑, 세로 유리창, 정면 창 두 묶음과 현관 차양, 게시판 및 주차면을 만들었다. |
| [동국대 서울캠퍼스맵](https://www.dongguk.edu/campus/map/seoul)의 학생회관(19), 정보문화관 Q(20)·P(21), 원흥관1 | P동 옥상 식재와 원흥관 창의 반복을 참고했다. Q동은 학교 사진을 보고 노출 콘크리트 문틀과 유리문, Q 글자와 안내판을 만들었다. **Q동 현관 정면은 이번 거리뷰에서 확인하지 못했다. 학교 사진의 촬영일과 보행로를 따라 잰 출입문 위치는 미확인이다.** |

### 경로와 높이

- [팔정도에서 내려오는 도로](https://www.openstreetmap.org/way/268230312)와 [학생회관 방향 도로](https://www.openstreetmap.org/way/268230313)의 연결 구간을 사용했다. [P동](https://www.openstreetmap.org/way/268230579), [Q동](https://www.openstreetmap.org/way/270032530), [학생회관](https://www.openstreetmap.org/way/270032386), [원흥관](https://www.openstreetmap.org/way/270032663), [만해광장 운동장](https://www.openstreetmap.org/way/783740004) 윤곽을 같은 좌표계로 변환했다.
- Q동 접근로는 [268230578](https://www.openstreetmap.org/way/268230578) → [272227616 일부](https://www.openstreetmap.org/way/272227616) → [272228599](https://www.openstreetmap.org/way/272228599) → [272228598 일부](https://www.openstreetmap.org/way/272228598)를 따른다. P동 건물을 가로지르는 연결은 만들지 않았다. [배포한 도형](../public/assets/paths.tsv)의 날짜는 OSM 객체 수정일이다. 지도에 남은 도로 전부를 보행 구간으로 열지는 않았다.
- [서울시 2023년 등고선과 표고점](https://data.seoul.go.kr/dataList/OA-22241/F/1/datasetView.do)을 [기존 검증](checks.md)과 같은 기준으로 읽었다. 팔정도 표고점 82.39 m를 기준으로 본관 옆 82.19 m, 만해광장 옆 굴곡 부근 72.09 m, 학생회관 앞 61.89 m를 대조했다. 진입로의 80·75·70·65 m 등고선 교차와 Q동 쪽 60 m 등고선을 참고해 중간 높이를 보간했다.
- 보도 폭, 경사 전환 위치, 계단 단수, 건물 높이와 창호 치수, 조경과 주차 대수는 근사치다. 현장 측량값이나 실제 통행 가능 여부를 보장하지 않는다. 위성지도 타일, 거리뷰 파노라마와 학교 사진은 재배포하지 않았다.

[경로 시험](../tests/route.test.js)에서 13곳 사이의 156개 방향별 경로를 보행 함수로 확인한다. [보행면 시험](../tests/walk.test.js)에서 화면에 그리는 각 삼각형과 캐릭터 발밑의 높이를 대조하고 가로수가 보행로에 놓이지 않았는지 검사한다.

### 브라우저 검증

Chrome 159, Mac M4의 Metal에서 [테스트 페이지](../tests/benchmark.js)를 `?seconds=79&mobile=1`로 실행했다. 390 × 844 화면, 585 × 1266 렌더 버퍼로 13개 출발점에서 약 6초씩 걷고 회전했다. 4,709개 프레임 간격의 중앙값과 95백분위가 모두 16.7 ms였고 99백분위는 16.8 ms였다. 검사한 시점에 WebGL 오류는 없었다. 모바일 화면 비율과 입력을 시험한 결과로 실제 스마트폰의 프레임 속도, 발열이나 장시간 안정성을 나타내지 않는다.
