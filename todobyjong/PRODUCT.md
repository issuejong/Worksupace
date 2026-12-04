# Product

<!-- impeccable:product-schema 1 -->

## Platform

adaptive

## Stack

SwiftUI on macOS and iPhone, native Android Views on Android, and a browser planner on Windows. Supabase Auth and Postgres store the shared planner. EventKit opens existing Apple Reminders lists and copies managed lists into a signed-in cloud account on request.

## Product Purpose

todobyjong은 투두메이트에서 옮겨오는 개인용 할 일 앱이다. 맥 메뉴 막대에서 바로 오늘 할 일을 열고, 아이폰·안드로이드 앱과 윈도우 웹에서 같은 날짜별 목록을 이어서 쓴다.

## Capabilities and Constraints

날짜별 할 일, 카테고리, 완료 기록, 반복 할 일, 기존 기록의 파일 가져오기와 기기 간 동기화를 지원한다. 웹은 Vercel에, 공용 데이터베이스는 Supabase에 두고 서울 리전을 사용한다. 투두메이트의 날짜와 카테고리 중심 사용 흐름을 참고한다.
