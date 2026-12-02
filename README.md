# Ricks Clips Style Kit (bean-toon)

Made by **[steelab.tech](https://steelab.tech)**. Free and open source (MIT).

Make narrated vertical cartoon shorts in the Ricks Clips style with Claude: code-drawn bean-head characters acting
inside a detailed, inked 3D world, one continuous camera flight, word-timed captions, rendered on your own PC.
Copy the *style*; write your own stories, characters and shots.

![demo](assets/demo_street.jpg)

## Install

**As a Claude Code plugin**

```
/plugin marketplace add khanhpv195/bean-toon-shorts-kit
/plugin install bean-toon@bean-toon
```

Then ask Claude, for example:

- "Make a 45-second short about a fisherman who sells empty barrels."
- "Write three title options and a triple-hook script for a lottery loophole story."
- "Run the motion QA on preview.mp4 and tell me what to fix."

**As a plain kit**

```
git clone https://github.com/khanhpv195/bean-toon-shorts-kit && cd bean-toon-shorts-kit
./bin/toon setup
```

## Quick start

```
# plugin users get `toon` on PATH; from a clone use ./bin/toon (or add bin/ to PATH)
toon new my-video            # edit projects/my-video/script.txt
toon voice my-video --voice <ID>          # prints the credit cost
toon voice my-video --voice <ID> --yes    # one take
toon tighten my-video
toon timing my-video
toon captions my-video
toon build my-video          # after designing the cast
toon stills my-video 0,150,300
toon qa preview.mp4
```

Copy `projects/my-video` to your Windows PC and run `RENDER.bat`. The full rules and checklist:
[skills/make-short/SKILL.md](skills/make-short/SKILL.md).

## Layout

```
src/       cast/ (bean characters), scene/ (3D world, three.js), blender/ (optional props)
scripts/   voice/, build/, render/, qa/ (the pipeline steps behind bin/toon)
assets/    fonts, roster and demo images
examples/  soldier/ (reference for the story.js shape only; its legacy cast calls such as romanFront no longer render)
skills/    make-short/ (the rules, formulas and pre-delivery checklist)
```

## What it runs and sends

- ElevenLabs text-to-speech, with **your** API key (`ELEVEN_API_KEY` in a local `.env`, git-ignored), only when you run `toon voice ... --yes`.
- `toon setup` installs Python packages (numpy, soundfile, faster-whisper, pillow, opencv) and Playwright + Chromium into `~/.toon`.
- faster-whisper downloads its speech model on first use. Nothing else leaves your machine.

## Credits and license

MIT ([LICENSE](LICENSE)). Third-party pieces (three.js, Lilita One, code derived from claude-animated-shorts): [NOTICES.md](NOTICES.md).
Not affiliated with Ricks Clips. No frames, transcripts or video from any channel are included; the kit only follows the measured style.
