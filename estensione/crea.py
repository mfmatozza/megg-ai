"""Crea dist/megg.mcpb. Uso: python estensione/crea.py (la versione arriva da .claude-plugin/plugin.json)."""
import json
import shutil
import zipfile
from pathlib import Path

from PIL import Image

QUI = Path(__file__).resolve().parent
RADICE = QUI.parent
D = RADICE / "dist"
B = D / "megg"
shutil.rmtree(B, ignore_errors=True)
shutil.copytree(RADICE / "skills/megg", B / "megg", ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "~$*"))
for f in ("server.py", "pyproject.toml", "uv.lock"):
    shutil.copy(QUI / f, B / f)
m = json.loads((QUI / "manifest.json").read_text(encoding="utf-8"))
m["version"] = json.loads((RADICE / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
(B / "manifest.json").write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
logo = Image.open(RADICE / "skills/megg/assets/logo.png").convert("RGBA")
logo.thumbnail((440, 440))
ic = Image.new("RGBA", (512, 512), "#20335F")
ic.alpha_composite(logo, ((512 - logo.width) // 2, (512 - logo.height) // 2))
ic.save(B / "icon.png")
with zipfile.ZipFile(D / "megg.mcpb", "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(B.rglob("*")):
        if f.is_file():
            z.write(f, f.relative_to(B).as_posix())
print(D / "megg.mcpb", (D / "megg.mcpb").stat().st_size // 1024, "KB, versione", m["version"])
