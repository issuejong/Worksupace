# todobyjong

맥 메뉴 막대와 Dock, 아이폰·안드로이드 앱, 윈도우 웹에서 같은 할 일을 관리하는 개인용 플래너입니다. 날짜별로 할 일을 보고 카테고리, 메모, 완료 상태, 반복 일정을 관리할 수 있습니다.

## 시작하기

| 환경 | 여는 방법 |
| --- | --- |
| 맥 | Dock에서 todobyjong을 열거나 메뉴 막대의 체크 표시를 누릅니다. |
| 아이폰 | 아래 설치 절차를 따라 Xcode에서 todobyjong을 설치합니다. |
| 안드로이드 | Android 8.0 이상에서 서명된 APK를 열고 설치합니다. |
| 윈도우 | Chrome이나 Edge에서 [todobyjong 웹](https://todobyjong.vercel.app)을 엽니다. |

맥과 아이폰에서는 **설정 → 웹 동기화**에서 `https://todobyjong.vercel.app`과 웹에서 쓰는 아이디, 비밀번호를 입력합니다. 안드로이드 앱은 시작 화면에서 아이디와 비밀번호를 받습니다. 같은 계정으로 로그인하면 할 일과 카테고리가 공유됩니다. 앱은 화면을 다시 열거나 사용 중 약 30초마다 웹 저장소를 확인합니다.

달력에서 **주간**과 **월간**을 전환하고 원하는 날짜를 선택합니다. 날짜 아래의 점은 해당 날짜에 할 일이 있는 카테고리의 색을 표시합니다. 카테고리를 선택해 목록을 좁히거나 카테고리 제목을 눌러 항목을 접을 수 있습니다. 카테고리 관리 화면에서는 이름과 색을 편집하고, 웹 동기화 계정에서는 순서도 바꿀 수 있습니다.

앱의 검색 버튼 또는 웹의 **검색·기록**에서 제목, 메모, 카테고리로 할 일과 고정 일정을 찾습니다. **월간 완료**에는 달력에서 선택한 달의 일정을 카테고리별로 집계합니다. 건너뛴 고정 일정과 날짜 미정 할 일은 집계에서 제외합니다.

웹의 **친구** 또는 웹 동기화에 로그인한 앱의 친구 버튼에서 표시 이름과 아이디를 정합니다. 상대 아이디로 친구 요청을 보내고, 요청이 수락되면 메시지를 주고받을 수 있습니다. 공개 피드의 글은 등록된 todobyjong 회원에게 보입니다. 기존에 저장한 할 일, 카테고리, 메모는 계정 내에서 비공개로 유지됩니다.

맥에서 제목을 입력하고 Enter를 누르면 선택한 날짜와 카테고리에 할 일이 추가됩니다. 메모와 반복을 함께 설정하려면 입력창을 비운 상태에서 **+**를 누릅니다. 밀린 할 일은 **⋯ → 오늘로 옮기기**로 날짜를 바꿀 수 있습니다.

### 고정 일정

웹 동기화에 로그인한 뒤 할 일 제목 줄에서 **고정 일정**을 열고 반복할 일정을 추가합니다. 매일·매주·매월 중 주기와 간격을 정하고 시작일, 필요한 경우 종료일과 시간을 지정합니다. 매주 반복할 때는 요일을, 매월 반복할 때는 날짜를 선택합니다. 해당 날짜가 없는 달은 건너뜁니다.

달력에서 날짜를 고르면 그날의 고정 일정이 나타납니다. 완료와 건너뛰기는 날짜별로 저장돼 다른 날짜의 반복 일정에 영향을 주지 않습니다.

### 맥 앱 빌드

macOS 14 이상과 Swift 5.9 이상이 필요합니다. `todobyjong` 폴더에서 실행합니다.

```sh
./Scripts/build-mac.sh
open build/todobyjong.app
```

### 아이폰 앱 설치 및 갱신

1. Xcode에서 [`todobyjong.xcodeproj`](todobyjong.xcodeproj)를 열고 `todobyjong-iOS` 스킴을 선택합니다. 앱은 iOS 17 이상을 지원합니다.
2. Xcode에 본인의 Apple 계정으로 로그인합니다. iOS 타깃의 **Signing & Capabilities → Team**에서 본인의 **Personal Team**을 선택합니다.
3. 아이폰을 Xcode에 연결하고 **설정 → 개인정보 보호 및 보안 → 개발자 모드**를 켭니다. iOS 27 이상은 같은 Wi-Fi에서 Device Hub의 **Pair Nearby Device**로 처음부터 무선 연결할 수 있습니다. USB로 먼저 연결한 경우에도 페어링 후 같은 Wi-Fi에서 무선으로 실행할 수 있습니다. [Apple 기기 연결 안내](https://developer.apple.com/documentation/xcode/managing-your-simulated-and-physical-devices-in-device-hub)
4. Xcode의 실행 대상으로 아이폰을 선택하고 **Run**(⌘R)을 누릅니다. 아이폰에서 개발자 신뢰 확인이 뜨면 화면의 안내를 따릅니다. 설치한 앱에서 **설정 → 웹 동기화**로 로그인합니다.

무료 Personal Team으로 설치한 앱의 프로파일은 발급 후 7일에 만료됩니다. 계속 사용하려면 같은 팀으로 Xcode에서 다시 빌드해 설치합니다. [Apple Personal Team 안내](https://developer.apple.com/help/account/basics/about-your-developer-account/)

### 안드로이드 APK 설치 및 갱신

서명된 APK를 안드로이드 기기로 옮겨 열고 설치합니다. 설치 권한을 묻는 경우에만 APK를 연 앱에 **이 출처 허용**을 켭니다. todobyjong을 열고 계정으로 로그인하면 주간 목록, 날짜 선택, 할 일 추가·편집·완료·삭제, 반복 할 일과 기존 고정 일정의 완료 상태를 사용할 수 있습니다.

APK를 다시 빌드하려면 Android SDK 36, Build Tools 36.0.0, JDK 21과 `todobyjong` 별칭이 있는 PKCS#12 키를 준비합니다. 서명 키와 비밀번호 파일은 저장소 밖에 둡니다. 새 버전에는 매니페스트의 `android:versionCode`를 올리고 같은 키를 사용합니다.

```sh
./android/build-apk.sh /path/to/release.p12 /path/to/password android/build/todobyjong.apk
```

## 기존 할 일 가져오기

### iCloud 미리 알림

1. 맥 앱에서 **미리 알림 연결**을 눌러 권한을 허용하고 **설정 → 저장 계정 선택**에서 `iCloud`를 고릅니다.
2. **설정 → 웹 동기화**에서 웹 계정으로 로그인한 뒤 **기존 미리 알림을 웹으로 복사**를 누릅니다.
3. 완료 건수를 확인하고 웹에서 가져온 목록을 확인합니다.

선택한 iCloud 계정의 `todobyjong · ` 또는 `하루칸 · `으로 시작하는 목록이 복사 대상입니다. 제목, 날짜, 카테고리, 메모, 완료 상태와 단순 반복을 가져옵니다. 원본은 미리 알림에 남으며, 사용자 지정 반복 규칙은 원본에서 계속 사용할 수 있습니다.

미리 알림을 저장소로 계속 사용하려면 맥과 아이폰에서 같은 Apple 계정으로 **iCloud → 미리 알림**을 켜고 앱에서 `iCloud` 저장 계정을 선택합니다. 이때 생성된 `todobyjong · 카테고리 이름` 목록은 Apple 미리 알림 앱에서도 볼 수 있습니다.

### 엑셀, CSV, 붙여넣기

맥의 **설정 → 기존 할 일 가져오기**에서 아래 방법 중 하나를 선택합니다.

- **엑셀 또는 CSV 선택**은 `.xlsx`, UTF-8 CSV, TSV 파일을 읽습니다. 제목 외에 날짜, 카테고리, 완료 상태, 메모 열을 가져옵니다. 날짜는 `2026-12-01` 형식으로 입력할 수 있습니다.
- **표 읽기**에는 열 제목을 포함한 표를 붙여넣습니다. 제목 열 이름은 `할 일`을 사용할 수 있습니다. **한 줄씩 읽기**는 각 줄을 날짜가 없는 미완료 할 일로 가져옵니다.
- 미리보기에서 항목과 오류 행을 확인한 뒤 가져옵니다. 같은 파일을 다시 가져오면 이미 있는 항목을 세어 중복 추가를 줄입니다. 웹 동기화 계정으로 로그인한 상태에서 가져오면 웹과 아이폰에도 표시됩니다.

### 투두메이트 화면에서 읽기

엑셀 내보내기를 사용할 수 있으면 파일 가져오기를 이용합니다. 화면에서 읽는 도구는 로그인된 투두메이트의 달력을 날짜별로 열어 Mac의 Vision으로 제목과 완료 상태를 읽습니다.

Command Line Tools, Pillow가 설치된 Python 3, 도구 실행 앱의 손쉬운 사용·화면 기록 권한이 필요합니다. 투두메이트를 밝은 모드와 월요일 시작으로 맞추고, 왼쪽에 달력과 오른쪽에 할 일 목록이 보이는 1000×782 포인트 창을 엽니다. 기록할 날짜가 속한 달을 표시하고 실행 중에는 투두메이트를 앞에 둡니다.

```sh
mkdir -p build/migration
xcrun swiftc -target "$(uname -m)-apple-macosx14.0" Scripts/TodoMate/Screen.swift -o build/todo-mate-screen
python3 Scripts/TodoMate/export.py --helper build/todo-mate-screen \
  --from 2026-11-01 --through 2026-11-30 --output build/migration/todo-mate-november.csv
```

중단됐으면 다음 날짜가 속한 달을 열고 명령에 `--resume`을 붙입니다. CSV와 함께 생성되는 `.review.jsonl`로 항목 수와 확인이 필요한 날짜를 대조한 뒤 CSV를 가져옵니다. `build/` 폴더의 기록은 Git에서 제외됩니다.

## 개발과 배포

| 경로 | 구성 |
| --- | --- |
| [`Sources/`](Sources/) | 맥과 아이폰에서 공유하는 SwiftUI 앱과 동기화 코드 |
| [`web/`](web/) | 브라우저 화면과 Vercel의 `/api/config`, `/api/login` 함수 |
| [`supabase/migrations/`](supabase/migrations/) | 계정별 할 일, 카테고리, 접근 정책의 데이터베이스 마이그레이션 |

GitHub Worksupace의 `main`이 Vercel `todobyjong` 프로젝트에 연결돼 있으며, Root Directory는 `todobyjong/web`입니다. `main`에 푸시하면 운영 배포가 시작됩니다. [`web/vercel.json`](web/vercel.json)은 서울 리전(`icn1`)을 지정합니다. 배포 후 Vercel에서 두 API 함수의 실제 실행 리전을 확인합니다.

별도 환경을 구성할 때는 Supabase 서울 프로젝트에 마이그레이션을 파일명 순서대로 적용합니다. 이메일 로그인을 켜고 확인된 개인 계정을 만든 뒤, 그 계정의 UUID를 `public.todo_accounts.owner_id`에 등록합니다. Supabase는 로그인한 계정의 할 일과 카테고리만 조회·수정할 수 있도록 접근을 제한합니다.

친구에게 계정을 열어 줄 때도 Supabase Auth에서 만든 계정의 UUID를 같은 테이블에 등록합니다. 친구는 자신의 이메일과 비밀번호로 로그인합니다.

| Vercel 환경 변수 | 용도 |
| --- | --- |
| `SUPABASE_URL` | Supabase 프로젝트 URL |
| `SUPABASE_PUBLISHABLE_KEY` | 브라우저와 앱이 사용하는 공개 키 |
| `TODO_LOGIN_ID` | 로그인 화면에 입력할 개인 아이디 |
| `TODO_LOGIN_EMAIL` | 위 아이디와 연결할 Supabase 계정 이메일 |

환경 변수 이름은 [`web/.env.example`](web/.env.example)에서 확인할 수 있습니다. 운영 설정값은 Vercel에서 관리합니다.
