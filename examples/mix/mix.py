#!/usr/bin/env python3
"""Template audio mix for a Bean Toon short (taken from a finished video; copy it into projects/<n>/work/ and edit).
voice (compressed) + music ~20 dB under + SFX ~12 dB under, locked to story.js frames; master -14 LUFS / -2 dBTP.
Needs: voice_tight.wav, Raw/music.mp3 (a NEW track per video, see rule 50) and real SFX files in Raw/sfx/<name>.mp3.
Set TOTAL to your story.js TOTAL, replace the cue table with your own frames, then run from projects/<n>:
    python3 work/mix.py   -> work/mix.wav (copied to mix.wav in the project root for RENDER.bat)
Each SFX is placed so its onset (first sample within -26 dB of its peak; a whoosh's peak) lands on the cue frame.
"""
import subprocess, json, re, shutil, numpy as np
SR, FPS, TOTAL = 48000, 30, 1896
N = int(TOTAL / FPS * SR)

def load(p, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", p] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()

def level(a):  # loudness proxy: RMS of the loudest 30% of 50 ms windows, in dB
    m = a.mean(1); w = SR // 20
    r = np.sqrt(np.array([np.mean(m[i:i + w] ** 2) for i in range(0, len(m) - w, w)]) + 1e-12)
    r = np.sort(r)[-max(1, int(len(r) * 0.3)):]
    return 20 * np.log10(np.mean(r))

def onset(a, db=-26):  # first sample within `db` of the clip's peak: the hit lands there
    m = np.abs(a).max(1); thr = m.max() * 10 ** (db / 20)
    return int(np.argmax(m > thr)) / SR

voice = load("voice_tight.wav", "acompressor=threshold=-22dB:ratio=3:attack=5:release=80:makeup=4")
VL = level(voice)
mix = np.zeros((N, 2), np.float32)
mix[:min(N, len(voice))] += voice[:N]

def place(a, t, rel_db, fade_in=0.0, fade_out=0.05):
    a = a.copy(); a *= 10 ** ((VL + rel_db - level(a)) / 20)
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    if fi: a[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo: a[-fo:] *= np.linspace(1, 0, fo)[:, None]
    s = int(t * SR)
    if s < 0: a, s = a[-s:], 0
    e = min(N, s + len(a)); mix[s:e] += a[:e - s]

# music: new track for this video (see MUSIC_LOG.txt), continuous, short tail fade
music = load("Raw/music.mp3")[:N]
place(music, 0, -20, fade_in=0.02, fade_out=0.8)

S = {n: load(f"Raw/sfx/{n}.mp3") for n in ["punch", "splash", "lash", "slam", "moo", "crickets", "rooster", "cackle", "coin", "crowd", "gasp", "knock", "whoosh"]}
ON = {n: onset(a) for n, a in S.items()}
def bed(n, f0, f1, db):  # looped ambience under a shot, faded in and out
    need = int((f1 - f0) / FPS * SR); a = S[n]
    while len(a) < need: a = np.concatenate([a, S[n]])
    place(a[:need], f0 / FPS, db, fade_in=0.4, fade_out=0.5)
HIT = -12
whoosh_on = float(np.argmax(np.abs(S["whoosh"]).max(1))) / SR  # whoosh peak lands on the move

cues = [  # (frame the hit lands on, sound, rel dB)
    (20, "coin", HIT),                                   # hook: coins slip into the judge's hand
    (45, "whoosh", HIT - 3),                             # -> court
    *[(f, "lash", HIT - (0 if f == 70 else 3)) for f in (70, 89, 104, 118, 126, 132)],  # ten lashes
    (140, "whoosh", HIT - 2),                            # -> field
    *[(f, "punch", HIT - 1) for f in (152, 165, 178, 192, 205)],  # punching on the dike
    (213, "splash", HIT + 1),                            # both fall into the paddy
    (262, "moo", HIT - 5),                               # buffalo reacts to "bloody noses"
    (316, "punch", HIT),                                 # hoe bonk, hoe snaps
    (340, "whoosh", HIT - 3),                            # -> march
    (372, "knock", HIT - 4),                             # gate doors open
    (424, "coin", HIT - 2),                              # sparkles on "never got a case wrong"
    (471, "whoosh", HIT - 4),                            # -> night
    (542, "coin", HIT - 3),                              # five silver coins
    (588, "knock", HIT - 2),                             # door creaks open
    (672, "coin", HIT),                                  # "Here's a little"
    (744, "coin", HIT), (751, "coin", HIT - 2),          # Ngo's ten
    (762, "rooster", HIT - 4),                           # sunrise
    (895, "whoosh", HIT - 2),                            # -> flashback
    (922, "punch", HIT), (935, "splash", HIT),           # scarecrow bonk, splash
    (958, "whoosh", HIT - 3),                            # back to court
    (965, "cackle", HIT - 1),                            # the old lady cackles
    (1036, "moo", HIT - 2), (1042, "coin", HIT - 2),     # buffalo bets on Ngo
    (1118, "coin", HIT - 1),                             # "He already paid"
    (1160, "slam", HIT + 1), (1163, "gasp", HIT - 5), (1181, "slam", HIT),  # the judge slams the table
    (1270, "lash", HIT - 4),                             # guard swings the cane up: ten lashes
    (1291, "whoosh", HIT - 3),                           # -> "I'm in the RIGHT"
    (1340, "knock", HIT - 4),                            # "!"
    (1361, "whoosh", HIT - 4),                           # -> wait
    (1412, "knock", HIT - 5),                            # "?"
    (1451, "whoosh", HIT - 3),                           # twist
    (1500, "coin", HIT - 1), (1580, "coin", HIT - 1),    # 5 ... +5
    (1609, "slam", HIT - 2), (1611, "gasp", HIT - 5),    # = 10
    (1627, "whoosh", HIT - 4),                           # -> quote
    (1708, "coin", HIT),                                 # "twice as much"
    (1749, "whoosh", HIT - 3),                           # -> ending
    *[(f, "knock", HIT - 6) for f in (1764, 1800, 1836, 1872)],  # Ngo hammers his new sign
    (1856, "coin", HIT - 2),                             # the last coins fly out
    (1880, "moo", HIT - 5),                              # buffalo's last word
]
for f, n, db in cues: place(S[n], f / FPS - (whoosh_on if n == "whoosh" else ON[n]), db)

bed("crickets", 0, 45, -22); bed("crickets", 471, 758, -21)
bed("crowd", 759, 1300, -24); bed("crowd", 140, 339, -27)

out = "work/mix_raw.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", out], input=mix.astype(np.float32).tobytes(), check=True)
m = subprocess.run(["ffmpeg", "-i", out, "-af", "loudnorm=I=-14:TP=-2:LRA=7:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(re.search(r"\{[^{}]+\}", m).group(0))
af = (f"loudnorm=I=-14:TP=-2:LRA=7:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-af", af, "-ar", "48000", "work/mix.wav"], check=True)
shutil.copyfile("work/mix.wav", "mix.wav")
print(f"cues={len(cues)} ({len(cues) / (TOTAL / FPS) * 10:.1f} per 10 s)  voice level {VL:.1f} dB")
