"""Start a new video: python3 scripts/build/new_project.py <name> [--projects DIR]   (or: toon new <name>)

Creates DIR/<name>/ (DIR defaults to ./projects) with:
  web/        scene engine files, main.js (from main_template.js), story_reference.js (example shot plan)
  script.txt  empty script
  <name>_cast.js  stub for this video's NEW cast (never reuse old characters)
  RENDER.bat, render_pc.mjs, package.json, fonts/   the PC render kit (copy the project folder to the PC and run RENDER.bat)
Then: replace the world section in web/main.js (between `// ---------- world ----------` and `// ---------- cards ----------`),
write web/story.js, design the cast, run `toon build <name>`.
"""
import sys, os, shutil

KIT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args: sys.exit(__doc__)
slug = args[0]
projects = sys.argv[sys.argv.index("--projects") + 1] if "--projects" in sys.argv else "projects"
p = os.path.join(os.path.abspath(projects), slug); w = os.path.join(p, "web")
if os.path.exists(p): sys.exit(f"projects/{slug} already exists: pick another name")
scene = os.path.join(KIT, "src", "scene")
shutil.copytree(scene, w, ignore=shutil.ignore_patterns("main_template.js"), copy_function=shutil.copyfile)
shutil.copyfile(os.path.join(scene, "main_template.js"), os.path.join(w, "main.js"))
shutil.copyfile(os.path.join(KIT, "examples", "soldier", "story.js"), os.path.join(w, "story_reference.js"))
for f in ("RENDER.bat", "render_pc.mjs", "package.json"):
    shutil.copyfile(os.path.join(KIT, "scripts", "render", f), os.path.join(p, f))
shutil.copytree(os.path.join(KIT, "assets", "fonts"), os.path.join(p, "fonts"), copy_function=shutil.copyfile)
open(os.path.join(p, "script.txt"), "w").write("")
open(os.path.join(p, f"{slug}_cast.js"), "w").write(
    "// New outfits/hats/props for this video's cast go here (OUTFIT.x = ..., HATS.x = ..., PROPS.x = ...)\n\nexport const CAST = {};\n")
print("created", p)
