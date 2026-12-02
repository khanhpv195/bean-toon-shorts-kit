# Working in this repo (instructions for Claude)

**skills/make-short/SKILL.md is mandatory: follow it 100% of the time unless the user explicitly says otherwise, and tick its Pre-delivery checklist before anything ships.** Read it before doing anything.

- Run every step through `./bin/toon` (see `toon help`). Before any full render, run `toon qa <preview.mp4>` and fix until it passes.
- Characters: `src/cast/bean.js` locked style only; a NEW cast every video, with a design sheet shown before building. Never fall back to the kit's default characters.
- Check a still from the middle of every shot (`toon stills`) before handing over a render package.
- ElevenLabs: one take, state the credit cost first, wait for an OK.
- Render on the user's PC (RENDER.bat). Cloud rendering is for stills and previews only.
- Real music/SFX from the user's local sound folder, quiet under the voice, new music every video. Never clip words.
- Keep working files per project in `<Projects>\<Project>\{Raw,Claude,Rendered}`; never overwrite a previous render.
- Never commit API keys.
- After each upload, add new corrections to the Lessons section of SKILL.md.
- Changing the kit itself: run `python3 -m unittest discover -s tests -v` and `claude plugin validate .`; bump `version` in `.claude-plugin/plugin.json` for every release.
