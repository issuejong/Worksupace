"""앱에 배포할 공통 플래너를 외부 스크립트 없이 단일 HTML로 만든다."""
import base64
import hashlib
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
web = root / "web/public"
html = (web / "index.html").read_text()
scripts = []
for name in ("planner", "memo-resize", "memo", "sidebar-resize", "cloud", "social", "holidays", "task-export", "app"):
    source = (web / (name + ".js")).read_text()
    source = re.sub(r"^import .*?;$", "", source, flags=re.M)
    scripts.append(re.sub(r"^export ", "", source, flags=re.M))
scripts.insert(-1, (root / "Scripts/native.js").read_text())
script = '"use strict";\n' + "\n".join(scripts)
html = html.replace('<script type="module" src="/app.js"></script>', '')
html = html.replace('<link rel="stylesheet" href="/style.css">', '<style>' + (web / "style.css").read_text() + '</style>')
for icon in ("icon.png", "icon-dark-mode.png"):
    data = "data:image/png;base64," + base64.b64encode((web / icon).read_bytes()).decode()
    html = html.replace("/" + icon, data)
    script = script.replace("/" + icon, data)
assert "</script" not in script.lower()
digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
policy = f"default-src 'none'; script-src 'sha256-{digest}'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'; frame-src 'none'"
html = html.replace('<head>', f'<head>\n<meta http-equiv="Content-Security-Policy" content="{policy}">')
html = html.replace('</body>', '<script>' + script + '</script></body>')
if len(sys.argv) == 1:
    sys.stdout.write(html)
else:
    Path(sys.argv[1]).write_text(html)
