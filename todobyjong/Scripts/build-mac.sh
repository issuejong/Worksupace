#!/bin/zsh
set -euo pipefail

project_dir="${0:A:h:h}"
build_dir="$project_dir/build"
mkdir -p "$build_dir"
staging="$(mktemp -d "${TMPDIR:-/tmp}/todobyjong.XXXXXX")"
trap 'rm -rf "$staging"' EXIT

app="$staging/todobyjong.app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
python3 "$project_dir/Scripts/bundle-planner.py" "$app/Contents/Resources/planner.html"
cp -X "$project_dir/web/public/release/current.json" "$app/Contents/Resources/"
cp -X "$project_dir/web/public/calendar/holidays.json" "$app/Contents/Resources/"
cp -X "$project_dir/Config/Mac-Info.plist" "$app/Contents/Info.plist"
if [[ -f "$project_dir/Config/AppIcon.icns" ]]; then
    cp -X "$project_dir/Config/AppIcon.icns" "$app/Contents/Resources/"
fi
xcrun swiftc -swift-version 5 -O -target "$(uname -m)-apple-macosx14.0" \
    -module-cache-path "$build_dir/module-cache" \
    "$project_dir"/Sources/*.swift -o "$app/Contents/MacOS/todobyjong"

for attribute in com.apple.FinderInfo com.apple.ResourceFork; do
    xattr -rd "$attribute" "$app" 2>/dev/null || true
done
codesign --force --sign - --entitlements "$project_dir/Config/Mac.entitlements" "$app"
codesign --verify --strict "$app"

if [[ -d "$build_dir/todobyjong.app" ]]; then
    mv "$build_dir/todobyjong.app" "$staging/Previous.app"
fi
if ! mv "$app" "$build_dir/todobyjong.app"; then
    if [[ -d "$staging/Previous.app" ]]; then mv "$staging/Previous.app" "$build_dir/todobyjong.app"; fi
    exit 1
fi
print -r -- "$build_dir/todobyjong.app"
