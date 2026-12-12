# 땅 파서 돈 벌기

엄마가 대파 한 단을 사 오랬다. 돈을 달라고 했더니 땅을 파 보란다. 밥숟가락으로 뒷마당을 한 번 파자 10원이 나왔다.

![뒷마당에서 숟가락으로 땅을 파는 첫 장면](preview.png)

## Windows에서 시작하기

[게임 릴리스](https://github.com/issuejong/Worksupace/releases?q=digmoney)에서 가장 높은 번호의 **Digmoney.exe**를 내려받아 본인이 쓰기 가능한 폴더에 두고 실행한다. Windows 10/11 x64용 단독 실행 파일이다. 유료 코드 서명을 사용하지 않아 SmartScreen 경고가 표시될 수 있다. 공식 릴리스에 적힌 SHA-256은 PowerShell의 `Get-FileHash .\Digmoney.exe`로 확인할 수 있다.

- 뒷마당을 클릭하거나 스페이스바를 누르면 한 삽을 뜬다. 누르고 있으면 0.5초마다 계속 판다. 게임패드 A도 지원한다.
- 200원이 모이면 모종삽을 살 수 있다. 800원에 옆집 두더지를 고용하면 손을 떼도 돈을 번다.
- 분실물은 팔거나, 주인에게 돌려주거나, 보관해 둔다. 처음 돌려준 종류마다 영구 배율이 0.05씩 오른다. 다음 회차에는 그 자리에서 답례금을 받는다.
- 왼쪽 위 금액을 누르면 수입과 기록이 보인다. 두더지 버튼으로 동료 명단을 열고 톱니바퀴 또는 Esc로 설정을 연다.
- 지하 1,000m에서 대파 한 단을 사서 돌아오면 새 회차를 시작할 수 있다. 분실물 10종을 모두 돌려주고 귀가하면 수집 엔딩과 황금 숟가락이 열린다.

## 저장과 업데이트

진행 기록은 PC의 `%LOCALAPPDATA%\Digmoney\save.json`에 저장된다. 다른 PC로 옮길 때는 게임을 종료하고 이 파일을 복사한다. 5초마다 저장하며 구매·발견·반환·판매·지층 전환·귀가·환생·창 전환 때도 저장한다. 손상된 파일은 자동으로 덮어쓰지 않는다.

다른 창을 사용하거나 게임을 종료한 동안에는 동료가 25% 속도로 최대 두 시간, 다음 지층 입구까지만 판다. 오프라인 작업이 있었던 회차는 최단 기록에서 제외한다.

게임을 켤 때와 실행 중 15분마다 GitHub Releases에서 이 게임의 새 빌드를 확인한다. 내려받은 파일의 크기와 SHA-256을 GitHub API 값과 대조한 뒤 실행 파일을 교체한다. 저장은 유지되며 **다음에 게임을 열 때** 새 버전이 실행된다. 이전 실행 파일은 다음 실행 때 정리한다. 설정에서 빌드 번호와 업데이트 결과를 볼 수 있다. 오프라인에서도 플레이할 수 있다.

## 개발과 배포

`digmoney` 디렉터리에서 go.mod에 명시된 Go 버전으로 실행한다.

```sh
go test ./...
go vet ./...
go run .
```

다음은 macOS에서 Windows x64로 빌드하는 명령이다. 배포 전에는 창을 띄울 수 있는 환경에서 `DIG_WINDOW_TEST=1 go test -count=1 -v .`로 실행 테스트도 할 수 있다.

```sh
go run ./cmd/icon
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -buildvcs=false -ldflags="-s -w -H=windowsgui -X main.build=0" -o dist/Digmoney.exe .
```

[전용 GitHub Actions](../.github/workflows/digmoney-windows.yml)는 main에 게임 폴더 또는 워크플로 변경이 푸시되면 표준 Windows 실행기에서 테스트하고 빌드한다. 통과한 EXE와 라이선스를 `digmoney-v<실행 번호>` 태그로 공개하며 다른 앱의 최신 릴리스 지정은 유지한다. 별도 배포 키나 게임 서버가 필요 없다. 저장소와 태그 접두사, 워크플로 실행 번호를 유지해야 기존 클라이언트가 후속 버전을 찾을 수 있다.

- [공개 저장소의 표준 실행기 요금](https://docs.github.com/en/billing/concepts/product-billing/github-actions)과 [Releases의 파일 조건](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)을 기준으로 구성했다. 파일은 GitHub에서 제공하며 제공 지역을 서울로 한정하지 않는다.
- [Ebitengine](https://ebitengine.org/)을 게임 창, 입력, 소리에 사용한다. [갈무리](https://github.com/quiple/galmuri) 2.40.3의 BDF 글꼴을 압축해 포함했다. [글꼴과 라이브러리 고지](THIRD_PARTY.txt)에서 라이선스를 확인할 수 있다.
