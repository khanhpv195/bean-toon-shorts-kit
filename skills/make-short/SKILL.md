---
name: make-short
description: Make a narrated vertical cartoon short (YouTube Shorts / TikTok) in the Ricks Clips style with the bean-toon kit - story script with a triple hook, ElevenLabs voice, word-timed captions, code-drawn bean characters acting in an inked 3D world, motion QA and a PC render. Use when the user wants to write, plan, build, check or render one of these videos.
argument-hint: <project-name>
---

# Bean Toon shorts

These rules are mandatory on every video unless the user explicitly overrides one for that video. If anything else conflicts with this file, this file wins.
Every video must pass the **Pre-delivery checklist** at the bottom before anything goes to the render PC.
Run the CLI as `${CLAUDE_PLUGIN_ROOT}/bin/toon` (from a clone of the repo: `./bin/toon`). Projects are created in `./projects/<name>/`.

## Pipeline

Video spec: 1080x1920, 30 fps. Frames are rendered by three.js in a headless browser. Characters are 2D canvas cards
(600x1000 design, soles at y=975, card height 2.25 m) standing in a 3D world with ink, depth-of-field and grade passes.

1. `toon setup` (once): checks ffmpeg/node/python, installs Python deps and Playwright 1.49.1 into `~/.toon`.
2. `toon new <n>`: creates `projects/<n>/` with `web/` (`main.js`, `story_reference.js`), `script.txt`, `<n>_cast.js`, `RENDER.bat`, `render_pc.mjs`, `package.json`, `fonts/`.
3. Write `script.txt` (sections A, B, Hook and script formulas). Get the script approved before any voice is generated.
4. `toon voice <n> --voice ID`: prints the credit cost only. Tell the user the cost and wait for an OK.
5. `toon voice <n> --voice ID --yes`: ONE take. Use an auditioned, approved voice ID only. Also save a copy to the user's `Voiceovers` folder.
6. `toon tighten <n>`: silence-only trim (below -58 dB, 90 ms guards) → `voice_tight.wav`. Listen: no clipped word. Don't time-stretch (no `--speed` above 1.0 to save time; write a shorter script instead).
7. `toon timing <n>`: faster-whisper word timings → `work/words.json`, `work/phrases.json`. Use word start frames to place each story action ON its word.
8. `toon captions <n>`: → `captions.ass`. Read every word back; fix mishears with `--fix a=b,..` (e.g. `--fix boughs=bows`).
9. Cast: design a NEW cast in `<n>_cast.js` (new outfits/hats/props as `OUTFIT.x`, `HATS.x`, `PROPS.x`), render a design sheet, get an OK. Then `toon build <n>` → `web/toon.js` (toonbase + `src/cast/bean.js` + `src/cast/bean_extras.js` + cast).
10. World + story: replace the world section in `web/main.js` (between `// ---------- world ----------` and `// ---------- cards ----------`), and write the shot plan in `web/story.js` (SHOTS, camera keys K, LIGHTS, `actorsAt` with the performance layer, `fxAt`). `web/story_reference.js` is a reference for the story.js *shape* only; draw every character with `bean()`.
11. `toon stills <n> <mid-shot frames>` (e.g. `0,150,300`, or `0-900 30`) → `stills/`, then `toon sheet projects/<n>/stills`. Look at EVERY still: characters visible, faces in frame, nothing empty, something acting. Cloud/stills rendering is ~3.5 s/frame: stills and previews only.
12. Preview: render every frame of the whole video with `toon stills <n> 0-<last frame number>`, then `ffmpeg -framerate 30 -i projects/<n>/stills/f%04d.jpg preview.mp4`. This renders every frame at full 1080x1920 (about 3.5 s/frame, roughly 1.75 h for 60 s); a true low-res proxy is not in the kit yet. QA assumes 30 fps, so do not step frames for the QA preview. `toon qa preview.mp4` until it prints PASS (non-zero exit = fail). If it fails, add actions; don't ship it.
13. Mix: real music + SFX from the user's local folder via a cue table (frame → sound file → level), levels per section C → `mix.wav`, saved in the project root (RENDER.bat reads it). `examples/soldier/audio.py` shows the mix mechanics only; its synthesized sounds are not allowed.
14. Render on the user's PC: copy the project folder's CONTENTS into `<Projects>\<Project>\Claude\` (so `..\Rendered` resolves to `<Project>\Rendered`), set `LAST` (last frame) and `NAME` at the top of `RENDER.bat`, double-click it. Glow, captions and audio are applied by ffmpeg in the same .bat. **Delete the old `frames` folder before a re-render** (RESUME=1 skips existing frames).
15. Blender stage (optional, real 3D sets in EEVEE): `toon blender <n>` assembles `projects/<n>/blender/` (needs `web/story.js` exporting `TOTAL, SHOTS, XF, shotAt, camAt, dofAt, actorsAt`, each shot `{id, a, b, set}`, and `web/toon.js`). Build your sets in `parts/d_sets_example.py` with the same `set` names and X offsets as the story. Quick test: `python build.py && blender -b -P scene.py -- --demo --out demo` (6 stills of the example sets). Real video: `node export.mjs data` (needs Playwright), `python build.py`, then `RENDER_BLENDER.bat` (or `blender -b -P scene.py -- --data data --out frames --frames 0-N --resume`). The .bat ends with ffmpeg glow (screen blend 0.4), captions and the sound mix.

16. Deliver (when the user says "final"): `Rendered/<n>_vN.mp4` + `Rendered/<n>_thumbnail.jpg` + `Rendered/<n>_youtube.txt`.
    - If the user asks for the final on the Mac, the final is the full-frame preview pushed through the same ffmpeg chain as `RENDER.bat` (glow + `ass=captions.ass:fontsdir=fonts` + `mix.wav`, crf 18). Homebrew `ffmpeg` has no libass: use `/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg`.
    - English captions are always burned in (same style as the previous clip); never ship without them.
    - Thumbnail 1080x1920 from a still where the hero's face reacts big (shock, sweat), not a wide shot. LilitaOne with a dark stroke: two lines on top (line 2 yellow `#ffd23a`), one punch line at the bottom (e.g. `...AND STILL LOST?!`). Keep text off the face. Draw it with PIL from `~/.toon/venv/bin/python` (system python3 has no PIL). Look at it before handing over.
    - `<n>_youtube.txt`: TITLE (≤100 chars, ends `#shorts`), DESCRIPTION (2-line tease, a question for comments, `Story: adapted from <source>, retold in our own words.`, `Animation & edit: steelab.tech`, music/SFX credit, 6–8 hashtags), PINNED COMMENT (names the source tale), TAGS. No invented claims; credit steelab.tech, never the old alias.
    - When the user asks to review the script, show it in Vietnamese as a table `time | scene | on screen | voice line`, translated naturally (folk-tale punchlines in their known Vietnamese wording).
17. Publish (only when the user asks): bundle.social MCP (`bundle-social`, http, user scope; the key lives only in the user's Claude config, never in git or the repo).
    - Flow: `list_integrations` → `init_large_upload` → curl `PUT` the bytes → `finalize_large_upload` (for the video and the thumbnail) → `create_post` with `platforms: [<YouTube integration id>]` and `data.YOUTUBE = {type: "SHORT", text: <title>, description, uploadIds, thumbnail: <upload url>, privacy: "PUBLIC", madeForKids: false, containsSyntheticMedia: true, defaultLanguage: "en", defaultAudioLanguage: "en"}` → poll `get_post {id}` (the arg is `id`, not `postId`) until `POSTED`/`ERROR` → give the user `externalData.YOUTUBE.permalink`.
    - YouTube only unless the user names other platforms (a Facebook page is also connected; don't post there unasked).
    - If the MCP tools aren't loaded yet in the session, call the server with JSON-RPC over HTTPS (`x-api-key` header). Python `urllib` needs a `User-Agent` header or Cloudflare answers 403.
    - Keep Shorts ≤ 60 s where the script allows (bundle.social documents SHORT as ≤ 60 s; 63 s went through, but don't rely on it).
    - The custom thumbnail only applies if the channel may set custom thumbnails (phone-verified); otherwise the post says `thumbnailStatus: FAILED` and the user sets the cover in the YouTube app. Tell them.

Render notes:
- `render_pc.mjs` launches Edge (`--use-angle=d3d11`, GPU on) with a Brave fallback; ~1 s/frame (100 s video ≈ 50 min). The bundled Playwright Chromium download hangs on Windows, so don't use it. `RENDER.bat` installs playwright@1.49.1 once.
- Retiming without clipping: if the voice had to be lengthened after frames were rendered, retime frames with blend/hold and drop blends where the 99.5th-percentile frame difference is > 40 (avoids ghosting on cuts).
- PC layout: `<Shorts>\SFX\` (real sounds + music), `<Shorts>\Voiceovers\`, `<Shorts>\Projects\<Project>\{Raw,Claude,Rendered}`.

Cast reference (`bean(g, o, opts)` in `src/cast/bean.js`):
- Head white, round, slightly wider than tall, no nose. Outline: thick near-black brown brush (~6% of head width), heavier at the bottom, never a thin flat line. Pear pill body with painted-on clothes (stitching, pockets, puffy sleeves, lapels). Chunky brown limbs, small dark hands, small dark shoe ovals.
- Eyes: tall dark ovals (default), thick dashes (bored/sleepy/blink), white rings with dot pupil (shock), flat-lidded half eyes (angry/smug), `><` (laugh). Brows thick, arched, high, always visible. Mouth: wide dark D-grin with a white tooth row; heavy wide frowns.
- Moustache sits under where the nose would be, never in the mouth. Beards start below the mouth. Hats sit on the crown with brows showing under the brim.
- FACES: neutral, grin, beam, smile, smugsmile, smirk, sly, bored, sleepy, stern, angry, shock, nervous, think, laugh, wink.
- ARM POSES: hang, hip, wave, up, point, hold, holdUp, staff, chin, mouth, cross, thumb. Blend two with `{a:'hang', b:'up', t:0.4}`.
- OPTS: `pose` stand/sit, `expr`, `look` (-1..1), `L`/`R`, `propL`/`propR`, `headTilt`, `weight`, `blink`, `talk` (0..1 mouth flap), `walk` (0..1 leg phase), `squash`. Branding renders (pfp/banner) use `weight: 1.35`.
- `src/cast/bean_extras.js` is not a standalone module: always concatenate it after `bean.js` (`toon build` does this).

## A. Idea and title
This decides 4M vs 32M views, not the craft.
1. **Never an explainer.** Every video is a STORY: a specific person, a clever trick or loophole, and a twist. ("The Science Behind Slot Machines" got 123K; "Why Cashiers Keep Winning The Lottery" got 8M.)
2. Stay in the money lane where the reference channel's hits cluster: cons, gambling, lotteries, betting, heists, loopholes, scams, fortunes. Clever-old-tech and psychology stories are fine as long as they have a person and a trick.
3. **Title test**: write 3 titles using a hit pattern and pick the most impossible-sounding one. If it could be a school lesson, rewrite it.
   - "The [specific object/person] That [did something impossible]"
   - "Why [perfect/obvious thing] Doesn't Work"
   - "The [job/place/rule] Nobody [expected]"
   - "Why [group] [did an odd thing]"
   - "The [X] That Breaks [a law/rule]"
4. Before writing, search YouTube for the topic. If copycat videos already exist, find a fresher angle or another story.

## B. Script
5. **Hook (sentence 1, about 3 s, 8–20 words)** uses one formula: action + absurd detail / paradox / "you" challenge / rule-legend. It must pass the triple hook: context, lean, snapback (see Hook and script formulas).
6. Skeleton: hook → "You see," context → the hero gets mocked in short quoted joke lines → time-marker escalation → a "Wait, …?" beat → twist → "You see," + one everyday analogy → final physical image that calls back to the hook. **No CTA.**
7. A joke about every 10 s (hyperbolic comparisons). Present tense. Use "you" where possible. Specific numbers everywhere.
8. 145–250 words, about 3.7 words/s, 40–65 s (longer only if the story truly needs it).
9. **Every clause must be actable**: a verb a character can do or a thing the camera can show. Rewrite abstract sentences.
10. Explain how the conflict started. Never let the ending drag.
11. Use v3 audio tags for expressiveness ([excited], [whispers], [amazed], questions). Aim for a lively, ~12-semitone delivery, not a monotone.

## C. Voice and audio
12. **ElevenLabs: one take only. State the credit cost first and wait for an OK.**
13. Tighten with silence-only trimming (`toon tighten`). **Never clip a word.** The video may run longer instead.
14. Compress the voice (~3:1, 5–6 dB loudness range) so every word is equally present.
15. Music: a real downloaded track (new one every video), light/playful, continuous, mood shift at the twist, **~20 dB under the voice**.
16. SFX: real files only, **~8 hits per 10 s, ~12 dB under the voice**. Whooshes on camera moves, chimes/glock on reveals, cartoon foley locked to actions (squeaks, bloops, scrapes, thuds, register dings). About 1 in 3 scene changes gets a hit.
17. Master to -14 LUFS, true peak -2 dBTP. End about 0.3 s after the last word.

## D. Characters and cast
18. Locked style only (`src/cast/bean.js`): white round head, thick dark-brown brush outline, pear body, chunky limbs, expressive Ricks-style faces, brows always visible, hats worn on the crown.
19. **New cast every video.** Show a design sheet and get an OK before building.
20. **Faces stay PURE WHITE in every scene.** Characters are rendered unlit (white base + fixed soft shade). Scene lights, tints and color grades never touch characters.
21. Extras: **3+ characters on screen in ≥ 25% of frames** (crowds, rivals, witnesses). Every shot has someone who can react.
22. Visible-but-slight face glow (screen blend 0.4).
22b. **ONLY the characters are 2D cards. EVERYTHING else is real 3D geometry with the ink outline**: coins, chips, banknotes, paper, smoke, dust puffs,
    sweat drops, sparkles, flies/bugs, lamps, props, signs, "!" marks, energy rings, confetti. No flat 2D stickers/particles, ever.

## E. Motion: something happens every frame
23. Build a **word-by-word action timeline** first: every clause gets (a) a story action and (b) a camera move. No clause without both.
24. Every shot stacks **at least 4 of the 7 layers, always including A or D, plus F and G**:
    - **A. Story action**: the character does exactly what the narrator says, ON that word.
    - **B. Face**: the expression changes every 0.3–0.8 s based on meaning; eyes dart; blinks; mouth flaps on quoted lines.
    - **C. Body**: sway, weight shifts, fidgets, props in hand move.
    - **D. Reactors**: others laugh, lean in, walk in, point, fall over.
    - **E. Props/FX**: sparks, glints, pours, smoke, steam, glow-ups, paper flutter, impacts, money raining.
    - **F. Living environment**: water, weather, flames, clocks, birds/bugs, smoke, twinkles, crowds. Always on.
    - **G. Parallax**: foreground objects close to the lens while the camera glides.
25. Something new starts about every 1 s (a gesture, an entrance, an FX pop, a prop move).
26. **No procedural wiggle as a substitute for acting.** No beat-pulsed nods or hops on syllables (motion in the reference videos measures flat around words).
27. Every noun and verb in the narration gets a visual. Abstract ideas become **labelled physical props** (a box labelled "LAW").

## F. Camera and transitions
28. **One continuous flight.** The camera moves on ≥ 83% of frames and never parks. A fast eased move (0.3–0.6 s) brings in each composition, then a slow drift with ±1–3° roll. Add subtle handheld noise, plus a real shake on impacts.
29. **New composition every ≤ 2.2 s**, done with camera moves, not cuts. **Hard cuts ≤ 2 per video, on a word onset.**
30. Transition toolkit (rotate them):
    - moving dissolve (6–10 f, both shots moving the same way)
    - pull-back reveal from a macro detail
    - tilt-up reveal (detail → face)
    - follow the object
    - orbit
    - foreground wipe
    - push through a door/window or into an object
    - look-through iris (mirror, porthole)
    - speed whip with motion blur
    - X-ray/cutaway dive
31. Alternate scale: macro → wide → face. Never two medium shots in a row. Typical head size is small (~7% of frame width); save big close-ups for reactions and punchlines.
32. **No body-part-only frames** (feet, legs, torso with no face): every frame shows a face or a named story object in action, with context around it (the reference videos never do this).
    No hat-only or cropped-face frames, no over-zoom, no slow straight-line moves, and never an empty set. A no-face frame is allowed only as a macro of a named object doing something, inside a move that returns to a character.
33. White flashes: 0–1 per video, only for literal light (explosion, lightning).

## G. Look and world
34. Bright overall (target brightness ≈ 0.64). Night = saturated readable blue, not dark grey.
35. **≥ 4 distinct hue families per frame** (complementary accents in costumes, props and signs). Never a one-color grade or a heavy orange tint.
36. Dense, detailed, inked 3D sets. Backgrounds readable but softened by depth of field, never empty dark voids.
37. **3–6 in-world signs/labels per video** that carry a joke or a fact.
38. Captions: 1–2 words, Lilita One, white with a black outline, centred at y ≈ 1250–1350 of 1920 (`toon captions`).

## H. Structure beats on screen
39. **Hook frame 0 = the hook happening**, the camera already moving fast, and a second visual beat (reveal, impact, glow, follow) by 2.5 s. Never an establishing shot.
40. **"You see," explanations stay physical**: a mechanism tour, the hero demonstrating, metaphor props, a flashback reenactment in a new set, or the camera diving into what's described. Never a talking head.
41. **Ending = the biggest spectacle of the video**, then reaction faces or an ironic sign, then cut ~0.3 s after the last word.

## I. Process
42. Render on your own PC (RENDER.bat). The cloud is only for checking stills and previews.
43. Before the package goes out: render a still from the middle of EVERY shot, check the contact sheet, and run the QA gate on a preview.
44. Files: `<Projects>\<Project>\{Raw,Claude,Rendered}`, voiceovers also in a `Voiceovers` folder, never overwrite a previous render (name it _v2, _v3).
45. Never take the easy route. If a shot feels flat, add story actions, reactors, FX, environment and parallax, not more camera wiggle.
46. After each upload: log the stats and a diagnosis in your own upload log, add corrections to the Lessons section, and update these rules if a rule changes.
47. Never commit API keys, downloaded videos or other creators' frames/transcripts.

## Rules 48–51

### 48. Nothing ships without the full gate
Before any RENDER.bat goes to the PC:
- (a) a low-res moving proxy of the WHOLE video passes `toon qa`
- (b) no motion is quantised coarser than 0.02
- (c) every set has had a detail pass and is compared side by side with Ricks Clips reference frames
- (d) every new voice was auditioned and approved
- (e) the pre-delivery checklist is ticked line by line

"Go" or "run it" does not skip this.

### 49. The sets are the main attraction
Sets must be as detailed as possible. Never slack off on the sets. The bar is the Sets section. Every set must have:
- real architecture (trim, mullions, siding, porches)
- a textured ground with 3D clutter
- props in every corner
- something alive (animals, birds, people)
- haze and depth of field
- story-driven light or weather

Every "it's like…" analogy is shown as its own designed character and set. Compare stills side by side with your local set references before approving.

### 50. Fresh background music every video
Never reuse a music track from a previous video. Keep a music log (video → track → licence) and check it before every mix.
- Pick a NEW track that fits the story's mood (casino = swing/jazz, heist = sneaky pizzicato, business rise = upbeat funk, etc.).
- If nothing in your folder fits, find 3 free-licence options (Pixabay / Mixkit / Freesound CC), pick one, and add it to the folder.
- Credit CC BY tracks in the description.
- The music can change mood at the twist (two cues) instead of one loop the whole way.

### 51. Every camera key stays inside the set
A camera fitted to "include everyone" can fly backwards through a wall or above a ceiling. Clamp every camera key inside the set's
walls and ceiling, and scan every frame for it before rendering.

## Targets

Measured frame by frame on 19 Ricks Clips shorts (~33,000 frames). Median (range) → our target:

| Metric | Median (range) | Target |
|---|---|---|
| Length | 60.5 s (39–66) | 40–65 s |
| Frames with ANY motion (camera or local) | 96.6% (88.7–99.9) | ≥ 96% |
| Frames with local (non-camera) motion | 94.6% (84–99.6) | ≥ 94% |
| Frames with camera motion | 83.5% (71–94) | ≥ 83% |
| Dead frames (nothing moves) | 3.4% (0.1–11) | ≤ 4% |
| Longest dead stretch | 0.47 s (0.03–1.17) | ≤ 0.5 s |
| Average share of the frame moving | 33% (23–48) | ≥ 30% |
| Composition change every | 2.1 s (1.5–3.2) | ≤ 2.2 s |
| Hard cuts per video | 0 (0–2) | 0–1 |
| Frames with camera roll changing | 38% (12–56) | 35–45% |
| Frames zooming/pushing in | 45% | ~45% |
| Frames pulling back (reveals) | 17% (11–33) | ≥ 17% |
| Camera direction reversals per minute | 26 (12–42) | ~25 |
| New local-motion bursts (an action starting) | 1.2 per s | ≥ 1.2 per s |
| Narration speed | 3.67 words/s (3.35–4.06) | 3.6–3.8 |
| Pauses > 0.3 s in the whole video | 5 (0–15) | ≤ 6 |
| Longest pause | 0.44 s | ≤ 0.5 s |
| Music+SFX bed under the voice | 19.8 dB (14–23.5) | 18–20 dB |
| SFX/accent hits | 7.7 per 10 s (2.9–13.8) | 7–9 per 10 s |
| SFX peak vs the voice | −12 dB (−7 to −17) | −12 dB |
| Scene changes carrying a sound hit | 35% | 30–40% |
| Final loudness | −14 LUFS, true peak −2 | −14 LUFS |

`toon qa` gate (what 75% of the reference videos achieve): anything-moving ≥ 95%, local motion ≥ 91%, dead ≤ 4.5%, longest dead ≤ 0.7 s,
moving area ≥ 30%, composition change ≤ 2.2 s, hard cuts ≤ 2 (roll ≥ 25% and pull-backs ≥ 14% are advisory).

The seven motion layers (per-shot checklist):
- **A. Story action**: the character performs exactly what the narrator says, on that word ("sawed gaps" → sawing with sparks; "painted pink" → roller painting a stripe; "grabs him by the collar" → walks in and grabs).
- **B. Face**: expression changes every ~0.3–0.8 s according to meaning (squint → grin → smug); eyes dart; mouth flaps on quoted dialogue; blinks.
- **C. Body**: idle sway, weight shifts, leg swing, hands fidget, held props move, hats wobble.
- **D. Reactors**: others laugh, lean in, walk in, point, fall over.
- **E. Props/FX**: sparks, glints, smoke puffs, liquid pours, steam, glow-ups, paper flutter, impact cracks.
- **F. Living environment**: waves, rain, moving clouds, clock hands, candle flames, twinkling stars, birds, a fly landing, chimney smoke, trains in the BG.
- **G. Parallax depth**: the camera glides past foreground posts, rails, plants, furniture, pots, so near and far move at different speeds.
- The focal character is never just standing: at minimum B+C are on. Quoted dialogue = mouth flaps + gesture on the speaker and a reaction face on the listener.

Camera and framing (beyond rules 28–33):
- Time split: ~35% fast moves, ~55% drift, ~10% still-ish. Fast moves land roughly every 2 s. Handheld: subtle 1–2 px procedural noise; ~55 small shake hits per minute including impacts.
- The moving dissolve is the most common scene change. Hard cuts land exactly on a word onset.
- About 40% of frames may show no face, always as a macro of a named object inside a move that returns to a character.
- A face fills at most ~60% of the frame width; close-ups (20–45% width) only for reactions and punchlines. Aim the look at the face: standing ≈ y 1.55–1.6 m, seated ≈ 1.35–1.4 m.
- 9:16 framing math: visible half-width = `d · tan(hfov/2)`, hfov = `2·atan(tan(vfov/2)·0.5625)`; at 2–4 m that is only ±0.4–0.9 m. Keep two-shots within ~±0.5–0.7 m of the look point.
- One X-ray/cutaway/macro mechanism shot per video, for the "You see," explanation.

Look, post and sound (beyond sections C and G):
- Color: hue families per frame median 3.8, colorfulness (Hasler) 72, warm/cool bias (R−B) +0.05 (neutral), saturation 0.45.
- Light presets per mood: golden key + violet shadows for drama, moon-blue for explanation, warm stage, cold cell, fire orange. Grade only the world.
- Glow filter: `format=gbrp,split[a][b];[b]curves=all='0/0 0.5/0 1/1',gblur=sigma=20[g];[a][g]blend=all_mode=screen:all_opacity=0.4` (0.16 invisible, 0.32 faint, 0.4 right).
- Captions pop 88→100%; short phrases stay together ("him by", "a million").
- Music: light, playful ukulele/pizzicato/acoustic/light-jazz bed, never silent (silent ~5% of the time at most), mood shift at the twist (mysterious → triumphant).
- About half the SFX hits are music stingers, half effects. The voice alone sits around −17 LUFS.
- Narration delivery: median pitch 178–212 Hz, pitch range (10–90%) 12.3–13.2 semitones, loudness range 5–6 dB.
- Ending: the video ends 0.05–0.5 s after the last word (median 0.27 s).

## Hook and script formulas

Triple hook (first 1–2 sentences, ~3 s), all three steps, shown on screen at the same time:
- **Context, immediately**: the first line says what the video is about, in audio, visuals and caption. Delaying it even to the back half of sentence 1 raises skips.
- **The lean**: make the viewer curious in a direction (proof or a stat, a pain point or benefit, something shocking). Test: read sentences 1–2 alone; is the context clear, and do you want more?
- **The contrarian snapback**: yank the line the other way to keep the curiosity loop open.
- Examples: "A city paid a man to make it rain… [context + lean] then refused to pay him when it did. [snapback]" / "This man borrowed $175 million… against tanks full of seawater. [context + shock] And the inspectors signed off on every one. [snapback]"

Hook formulas (sentence 1):
- Action + absurd detail (10 of 19): "He sawed gaps into a railroad every 39 feet." / "They buried a man alive with a bell tied to his finger."
- Paradox: "Gambling is illegal in Japan, yet there's a gambling hall on almost every street."
- You-address/challenge: "Look at these two scratch cards. One's a winner…"
- Rule/legend: "The fastest gun in the West had one rule. Never draw first."

Visual hooks that work: the cannon fires and the camera follows the ball into the hull (within 2.5 s); a guard rolls pink paint up the wall on "painted";
the scratch card glows gold on "winner"; a man is shoved off a tower and the camera falls with him; the ticket close-up on "had won a million" while the cashier's face goes shocked.
Never open on an establishing shot, an empty set or a slow push.

Script details:
- Mockery lines are jokes in short quotes: "Barbie's gonna love it in here." / "Hey, mirror man, maybe try wiping it."
- Hyperbolic joke: "that horse lost a race to the milk cart, and it was pulling the milk cart."
- Time markers: "Weeks later… Then one night… then another… then all eight." / "At 15 minutes… At 20…"
- "Wait, …?" voices the viewer's confusion ("Wait, what's a mirror going to do?").
- Twist: the hero is proven right, often with a dark or ironic turn. Analogy: everyday ("Ever blown on a bowl of soup?").
- Last line: a physical image calling back to the hook ("…by the time it spells out 9, nobody's laughing anymore."). The last word ends the video.
- Pace: almost no pauses (max ~0.45 s); rhythm comes from short sentences, not silence.
- Tone: energetic but grounded, mid-range voice, not cartoony or high-pitched. Controversy and numbers drive comments ("he sold it *twice*", money figures, a moral grey zone).
- 45–65 s is the sweet spot; every extra second needs higher retention. Cut 10–15 s if the middle drags.
- More v3 tags: `[hushed]`, `[storytelling]`, `[beat]`, `[building]`, `[stunned]`, `[quick]`, `[wry]`. Write `...` for a breath pause.
- Never reuse a script structure other channels already used on the topic. Film/book retellings: our own words, credit the source in the caption, description and pinned comment.

## Sets

- Real architecture, not boxes: window trim and mullions, clapboard and brick, false fronts, balconies, porches, panelled doors, steps, roof overhangs. Every building has 6–10 parts.
- Ground is never flat colour: ruts, grass tufts, pebbles, hay, puddles. Painted texture plus 3D clutter on top.
- Clutter everywhere (barrels, crates, rails, buckets, sacks, lanterns, posters layered on posters, bunting). No empty floor or wall in frame.
- Something alive in every set: animals, flying birds, people.
- Atmosphere: aerial haze fading the distance, warm low sun with long soft shadows, ambient occlusion in corners, heavy DOF on dialogue, dust motes in light beams.
- Light and weather change with the story (day → rain night → sunset → moonlit → warm interior). The world takes the tint; faces stay white (rule 20).
- Deep backgrounds: exteriors show near, mid, far, horizon and sky with clouds. Every interior has a window or doorway showing more world.
- Hero props get the macro treatment (a poster with full fake print, an engraved plaque, a star with a glint), held 1–2 s with a slow push.
- Typography in the world: period fonts, aged and weathered. Never clean text on a flat coloured rectangle.
- Common failures: flat untextured floors and walls, box buildings, clean-rectangle signs, empty walls, no haze, no animals, no light or weather change, no DOF, one lighting setup for everything.
- Painted textures (velvet, bricks, wallpaper, boards) and black ink outlines on the world too. Props that could read as "the character is inside it" (glass tanks) appear only in the shots that need them.

## Lessons

- Characters that don't match the reference kill the whole look. Replicate the reference, never the kit default.
- Thin outlines and limbs vanish at small sizes (banners, pfps): use `weight: 1.35` for branding.
- Moustache in the nose or mouth, a beard covering the mouth, hats floating above heads, hidden eyebrows: all wrong.
- Keep FX (smoke, sparkles) clear of faces and hats.
- The reference characters are more expressive than you think and have a thicker outline. Push expressiveness.
- Holding poses while only the camera moves reads as flat and boring.
- A frame showing only a hat means the camera is looking too high.
- A procedural layer (beat nods, ±0.05 m hops, small gesture swaps) is invisible at 9:16 and isn't acting.
- A tilt-up starting on boots is a body-part frame: reveals start on a named story object.
- Sign text can overflow its board: auto-fit sign text.
- Trimming at whisper timestamps (-45 dB) cuts words mid-syllable. Trim on silence only (-58 dB, 90 ms guards).
- Time-stretching the voice (even 1.1x) smears it. Write a shorter script instead.
- Long comma-chained sentences make the voice monotone. Short standalone lines, questions and real pauses sound natural.
- Music/SFX too loud drowns the narrator; never synthesize sounds.
- 192 kbps ElevenLabs output needs a paid tier; use mp3_44100_128. Multiple takes burn thousands of credits.
- Freesound's CDN can return 403 from cloud machines and Mixkit rate-limits (429). Keep a local SFX/music folder.
- Keep API keys out of git (`.env`, env var). Rotate a key if it was ever pasted somewhere public.
- Choppy motion: gesture blends quantised to 0.1 steps (`q(..., 1)`) make arms jump in 10 visible steps.
- Low-quality sets come from building many sets in one pass and shipping after one round of stills.
- Bad TTS came from guessed stock voice IDs never auditioned, stacked time-stretches and hard splice gaps.
- EEVEE "Shadow buffer full": too many shadow-casting lamps on a 6 GB GPU. Raise `shadow_pool_size`, halve `shadow_resolution_scale`, and let only key lights cast shadows.
- Too many white flashes (11 in one video) looked wrong; keep to rule 33.

- bribe (Dec 2026): `toon build` cuts everything from `export const CAST` on, so a cast object defined there is undefined in `toon.js`. Inline the cast (e.g. `BCAST`) in `web/story.js`.
- bribe: crowd extras right in front of the lens fill the frame with a blurred body. Skip any extra within ~2.4 m of the camera.
- bribe: 3D smoke near the camera turns the whole frame grey. Draw it only when the camera is > ~3.6 m from the source; small particles, opacity ≤ 0.45, `depthWrite: false`.
- bribe: set columns in front of the dais hid the judge. Skip set pieces between the camera path and the main actors (check the stills of every shot).
- bribe: a 2D prop held in a hand (`PROPS.five`) read too small at 9:16. Scale hand props up (×1.5) and label the beat on screen (5 / +5 / = 10) for a number twist.
- No local SFX/music folder on the Mac: with the user's OK, generate on ElevenLabs (state the credits first; the music track cost ~900 credits, each SFX is cheap). One take each. Log the track in `MUSIC_LOG.txt` with its licence. Reuse SFX from the previous project's `Raw/sfx` before generating new ones.
- Mix SFX on the sound's onset, not the file start: detect the first sample within -26 dB of the peak (the whoosh lands on its peak). `projects/bribe/work/mix.py` is a working template (cue table, ambience beds, 2-pass loudnorm to -14 LUFS / -2 dBTP).
- On the Mac, a `node` that doesn't accept `--experimental-default-type`: copy the module files to a scratch folder with a `package.json` of `{"type":"module"}` to run them.
After each upload, add new corrections here.

## Pre-delivery checklist
All must be YES:
- [ ] Story with a person, a trick and a twist, not an explainer; the title passes the title test (A1–A4)
- [ ] The hook passes the triple hook and the visual hook rule (B5, H39)
- [ ] Every clause has a story action + camera move on the timeline (E23)
- [ ] Every shot has ≥ 4 motion layers incl. A/D + F + G (E24)
- [ ] New cast approved; faces pure white; extras in ≥ 25% of frames (D19–D21)
- [ ] Only characters are 2D; every particle/prop/FX is real 3D (D22b); no feet/legs/body-only frames (F32)
- [ ] ≥ 4 hue families, bright, 3–6 in-world signs (G34–G37)
- [ ] Mid-shot stills of EVERY shot checked: no empty, cropped, hat-only or over-zoomed frames (I43)
- [ ] `toon qa preview.mp4` → **PASS** (≥ 95% moving, ≤ 4.5% dead, longest dead ≤ 0.7 s, moving area ≥ 30%, composition change ≤ 2.2 s, ≤ 2 hard cuts)
- [ ] Audio: one voice take, compressed, music ~20 dB under, ~8 SFX per 10 s at ~-12 dB, -14 LUFS, no clipped words
- [ ] Ending = spectacle + reaction/sign, cut ~0.3 s after the last word
- [ ] Output named so nothing old is overwritten
- [ ] English captions burned in; thumbnail looked at; `<n>_youtube.txt` written (title, description, pinned comment, tags, steelab.tech credit)
- [ ] Published only if the user asked; permalink and any thumbnail failure reported
