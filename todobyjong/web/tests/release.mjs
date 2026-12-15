import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { test } from 'node:test';

const read = path => readFileSync(new URL('../../' + path, import.meta.url), 'utf8');

test('앱에 포함된 업데이트 소식이 배포 버전과 일치한다', () => {
  const { version, changes } = JSON.parse(read('web/public/release/current.json'));
  assert.match(version, /^\d+\.\d+\.\d+$/);
  assert.ok(changes.length && changes.every(item => item.trim()));
  assert.ok(read('web/public/index.html').includes(`name="app-version" content="${version}"`));
  assert.ok(read('android/AndroidManifest.xml').includes(`android:versionName="${version}"`));
  assert.ok(read('Config/Mac-Info.plist').includes(`<key>CFBundleShortVersionString</key><string>${version}</string>`));
  const versions = [...read('todobyjong.xcodeproj/project.pbxproj').matchAll(/MARKETING_VERSION = ([^;]+);/g)];
  assert.ok(versions.length && versions.every(match => match[1] === version));
});
