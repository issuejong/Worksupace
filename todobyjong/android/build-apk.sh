#!/bin/bash
set -euo pipefail

project_dir="$(cd "$(dirname "$0")" && pwd)"
sdk="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$HOME/Library/Android/sdk}}"
tools="$sdk/build-tools/36.0.0"
platform="$sdk/platforms/android-36/android.jar"
java_home="${JAVA_HOME:-$(/usr/libexec/java_home -v 21)}"
export JAVA_HOME="$java_home"

if [ "$#" -ne 3 ]; then
  printf '%s\n' '사용법: ./build-apk.sh 서명키.p12 서명비밀번호파일 출력.apk' >&2
  exit 2
fi
keystore="$1"
password_file="$2"
output="$3"
if [ ! -f "$platform" ] || [ ! -x "$tools/aapt2" ] || [ ! -x "$java_home/bin/javac" ]; then
  printf '%s\n' 'Android SDK 36, Build Tools 36.0.0과 JDK 21을 설치해 주세요.' >&2
  exit 2
fi

staging="$(mktemp -d "${TMPDIR:-/tmp}/todobyjong-apk.XXXXXX")"
trap 'rm -rf "$staging"' EXIT
mkdir -p "$staging/assets" "$staging/generated" "$staging/classes" "$staging/dex"

python3 "$project_dir/../Scripts/bundle-planner.py" "$staging/assets/planner.html"
"$tools/aapt2" compile --dir "$project_dir/res" -o "$staging/resources.zip"
"$tools/aapt2" link -A "$staging/assets" -A "$project_dir/../web/public/calendar" -A "$project_dir/../web/public/release" -I "$platform" --manifest "$project_dir/AndroidManifest.xml" \
  --java "$staging/generated" -o "$staging/unsigned.apk" "$staging/resources.zip"

sources=()
while IFS= read -r -d '' file; do
  sources+=("$file")
done < <(find "$project_dir/src" "$staging/generated" -type f -name '*.java' -print0)
"$java_home/bin/javac" -encoding UTF-8 --release 11 \
  -classpath "$platform" -d "$staging/classes" "${sources[@]}"
"$java_home/bin/jar" cf "$staging/classes.jar" -C "$staging/classes" .
"$tools/d8" --lib "$platform" --min-api 26 --output "$staging/dex" "$staging/classes.jar"
(
  cd "$staging/dex"
  zip -q "$staging/unsigned.apk" ./*.dex
)
"$tools/zipalign" -f 4 "$staging/unsigned.apk" "$staging/aligned.apk"
"$tools/apksigner" sign --ks "$keystore" --ks-key-alias todobyjong --ks-pass "file:$password_file" \
  --out "$staging/signed.apk" "$staging/aligned.apk"
"$tools/apksigner" verify --verbose "$staging/signed.apk"
mkdir -p "$(dirname "$output")"
cp "$staging/signed.apk" "$output"
printf '%s\n' "$output"
