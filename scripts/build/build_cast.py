"""Bundle the character code into <project>/web/toon.js.

Usage: python3 scripts/build/build_cast.py <project_dir>   (or: toon build <name>)

toon.js = src/scene/toonbase.js + src/cast/bean.js + src/cast/bean_extras.js + the project's *_cast.js
(cut before `export const CAST`, which is only for the design sheet).
Re-run after ANY edit to bean.js / bean_extras.js / the cast file, or the render uses stale characters.
"""
import sys, os, glob

KIT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if len(sys.argv) < 2: sys.exit(__doc__)
proj = os.path.abspath(sys.argv[1])
parts = [open(os.path.join(KIT, p)).read() for p in ("src/scene/toonbase.js", "src/cast/bean.js", "src/cast/bean_extras.js")]
for cast in sorted(glob.glob(os.path.join(proj, "*_cast.js"))):
    c = open(cast).read(); parts.append(c[: c.index("export const CAST")] if "export const CAST" in c else c)
out = os.path.join(proj, "web", "toon.js")
open(out, "w").write("\n".join(parts))
print("wrote", out)
