"""Smoke tests for bin/toon. Run: python3 -m unittest discover -s tests -v"""
import os, shutil, subprocess, sys, tempfile, unittest

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOON = os.path.join(KIT, "bin", "toon")


def toon(*args, cwd):
    env = dict(os.environ, TOON_PROJECTS=os.path.join(cwd, "projects"), TOON_HOME=os.path.join(cwd, "home"))
    return subprocess.run([sys.executable, TOON, *args], cwd=cwd, env=env, capture_output=True, text=True)


class ToonTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.cwd = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_help_lists_every_command(self):
        r = toon("help", cwd=self.cwd)
        self.assertEqual(r.returncode, 0, r.stderr)
        for c in ["setup", "new", "voice", "tighten", "timing", "captions", "build", "stills", "blender", "qa", "sheet"]:
            self.assertIn(c, r.stdout)

    def test_no_args_prints_help(self):
        r = toon(cwd=self.cwd)
        self.assertEqual(r.returncode, 0)
        self.assertIn("toon new", r.stdout)

    def test_unknown_command_fails(self):
        r = toon("bogus", cwd=self.cwd)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("unknown command", r.stderr)

    def test_new_creates_project_in_cwd(self):
        r = toon("new", "demo", cwd=self.cwd)
        self.assertEqual(r.returncode, 0, r.stderr)
        p = os.path.join(self.cwd, "projects", "demo")
        for f in ["script.txt", "demo_cast.js", "web/main.js", "web/index.html", "web/toonbase.js", "web/motion.js",
                  "web/paint.js", "web/lib/three.module.js", "web/story_reference.js",
                  "RENDER.bat", "render_pc.mjs", "package.json", "fonts/LilitaOne.ttf"]:
            self.assertTrue(os.path.exists(os.path.join(p, f)), f)
        self.assertFalse(os.path.exists(os.path.join(p, "web", "main_template.js")))

    def test_new_twice_fails(self):
        toon("new", "demo", cwd=self.cwd)
        r = toon("new", "demo", cwd=self.cwd)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("already exists", r.stderr)

    def test_blender_rerun_keeps_user_parts(self):
        toon("new", "demo", cwd=self.cwd)
        self.assertEqual(toon("build", "demo", cwd=self.cwd).returncode, 0)
        web = os.path.join(self.cwd, "projects", "demo", "web")
        shutil.copy(os.path.join(KIT, "examples", "soldier", "story.js"), os.path.join(web, "story.js"))
        r = toon("blender", "demo", cwd=self.cwd)
        self.assertEqual(r.returncode, 0, r.stderr)
        b = os.path.join(self.cwd, "projects", "demo", "blender")
        part = os.path.join(b, "parts", "d_sets_example.py")
        for f, t in ((part, "\n# USER EDIT\n"), (os.path.join(web, "story.js"), "\n// NEW STORY\n")):
            with open(f, "a") as h: h.write(t)
        r = toon("blender", "demo", cwd=self.cwd)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(part) as h: self.assertIn("# USER EDIT", h.read())
        with open(os.path.join(b, "web", "story.js")) as h: self.assertIn("// NEW STORY", h.read())

    def test_build_bundles_bean(self):
        toon("new", "demo", cwd=self.cwd)
        r = toon("build", "demo", cwd=self.cwd)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(self.cwd, "projects", "demo", "web", "toon.js")) as h: js = h.read()
        self.assertIn("export const bean", js)

    def test_missing_project_is_explained(self):
        r = toon("build", "nope", cwd=self.cwd)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("toon new nope", r.stderr)

    def test_timing_without_voice_is_explained(self):
        toon("new", "demo", cwd=self.cwd)
        r = toon("timing", "demo", cwd=self.cwd)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("voice.mp3", r.stderr)
        self.assertIn("toon voice demo", r.stderr)

    def test_blender_assembles_stage(self):
        toon("new", "demo", cwd=self.cwd)
        with open(os.path.join(self.cwd, "projects", "demo", "web", "story.js"), "w") as h: h.write("export const TOTAL = 1;\n")
        toon("build", "demo", cwd=self.cwd)
        r = toon("blender", "demo", cwd=self.cwd)
        self.assertEqual(r.returncode, 0, r.stderr)
        b = os.path.join(self.cwd, "projects", "demo", "blender")
        for f in ["build.py", "export.mjs", "RENDER_BLENDER.bat", "parts/a_lib.py", "web/export.html",
                  "web/export_page.js", "web/textures.js", "web/story.js", "web/toon.js", "web/motion.js"]:
            self.assertTrue(os.path.exists(os.path.join(b, f)), f)

    def test_blender_needs_story(self):
        toon("new", "demo", cwd=self.cwd)
        r = toon("blender", "demo", cwd=self.cwd)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("story.js", r.stderr)


class NamingTest(unittest.TestCase):
    def test_no_rick_in_code(self):
        r = subprocess.run(["git", "grep", "-il", "rick", "--", "src", "scripts", "examples", "bin", "tests/*.js", ":!src/scene/lib"],
                           cwd=KIT, capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "")




def _qa_python():
    real = os.path.expanduser("~/.toon")
    for py in (os.path.join(real, "venv", "bin", "python"), sys.executable):
        if os.path.exists(py) and subprocess.run([py, "-c", "import numpy, cv2"], capture_output=True).returncode == 0:
            return real if py != sys.executable else None, True
    return None, False


@unittest.skipUnless(shutil.which("ffmpeg") and _qa_python()[1], "needs ffmpeg and numpy+cv2")
class QaGateTest(unittest.TestCase):
    def test_static_clip_fails_qa(self):
        with tempfile.TemporaryDirectory() as d:
            clip = os.path.join(d, "clip.mp4")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=gray:s=1080x1920:d=2:r=30",
                            "-pix_fmt", "yuv420p", clip], check=True)
            home = _qa_python()[0] or os.path.join(d, "home")
            env = dict(os.environ, TOON_HOME=home)
            r = subprocess.run([sys.executable, TOON, "qa", clip], cwd=d, env=env, capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
