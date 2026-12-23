#!/usr/bin/env python3
"""Build single-file offline HTML showcase with all 4 Tesla GLB models embedded."""
import shutil
import subprocess
from pathlib import Path

ROOT = Path("/home/ken/桌面/專案作品/Tesla_全車系3D展示_20261223")
DEMO = Path("/home/ken/桌面/sculta_demo")

# 1. Regenerate vehicles_data.js
subprocess.run(["python3", str(ROOT / "scripts" / "build_data.py")], check=True)

# 2. Bundle JS with esbuild
esbuild = ROOT / "node_modules" / ".bin" / "esbuild"
out_js = ROOT / "dist" / "app.js"
out_js.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(
    [
        str(esbuild),
        str(ROOT / "src" / "main.js"),
        "--bundle",
        "--minify",
        "--format=iife",
        "--target=es2020",
        f"--outfile={out_js}",
    ],
    check=True,
)

# 3. Inline CSS & JS into single offline HTML
tpl = (ROOT / "src" / "template.html").read_text(encoding="utf-8")
css = (ROOT / "src" / "style.css").read_text(encoding="utf-8")
js = out_js.read_text(encoding="utf-8")

# Avoid accidental </script> breaking HTML parser
js = js.replace("</script>", "<\\/script>")

html = tpl.replace("/*__INLINE_CSS__*/", css).replace("/*__INLINE_JS__*/", js)

index_path = ROOT / "index.html"
index_path.write_text(html, encoding="utf-8")

demo_path = DEMO / "011_Tesla_全車系3D展示_四車可選.html"
shutil.copy2(index_path, demo_path)

print(f"Built {index_path} ({index_path.stat().st_size:,} bytes)")
print(f"Copied to {demo_path} ({demo_path.stat().st_size:,} bytes)")
