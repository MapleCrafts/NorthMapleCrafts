"""Makes Hearthmark's stand-in sounds and music from scratch (no samples).

    python3 tools/standin_sound/make_standin_sound.py

Writes short sound effects to sound/stand-in/<name>.wav and music loops to
sound/stand-in/music_<name>.ogg (needs numpy, and ffmpeg for the .ogg files).
Real sounds go in sound/<name>.wav or sound/music_<name>.ogg with the same
name and replace these automatically (see scripts/sfx.gd).
"""
import os
import subprocess
import wave

import numpy as np

RATE = 22050
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "sound", "stand-in"))
rng = np.random.default_rng(7)


def t(sec):
    return np.arange(int(RATE * sec)) / RATE


def env(n, attack=0.005, decay=None, sec=None):
    """A quick-attack, exponential-decay envelope n samples long."""
    sec = sec or n / RATE
    x = np.arange(n) / RATE
    a = np.clip(x / max(attack, 1e-4), 0, 1)
    d = np.exp(-x / (decay or sec / 4))
    return a * d


def noise(sec):
    return rng.uniform(-1, 1, int(RATE * sec))


def lowpass(x, k):
    """Cheap one-pole low-pass; k in (0, 1], smaller = darker."""
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += k * (v - acc)
        y[i] = acc
    return y


def tone(freq, sec, shape="sine"):
    x = t(sec)
    f = np.broadcast_to(freq, x.shape) if np.ndim(freq) else np.full(x.shape, freq)
    ph = 2 * np.pi * np.cumsum(f) / RATE
    if shape == "square":
        return np.sign(np.sin(ph)) * 0.6
    if shape == "tri":
        return 2 / np.pi * np.arcsin(np.sin(ph))
    return np.sin(ph)


def save(name, x, vol=0.7):
    x = np.asarray(x, dtype=float)
    peak = np.max(np.abs(x)) or 1.0
    x = x / peak * vol
    fade = min(len(x), 200)
    x[-fade:] *= np.linspace(1, 0, fade)
    data = (x * 32767).astype("<i2").tobytes()
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data)


def blip(freqs, step=0.06, shape="tri", decay=0.05):
    parts = []
    for f in freqs:
        n = tone(f, step, shape)
        parts.append(n * env(len(n), decay=decay))
    return np.concatenate(parts)


def make_sfx():
    # tools and the land
    d = lowpass(noise(0.18), 0.25) * env(int(RATE * 0.18), decay=0.05)
    d += tone(np.linspace(140, 60, int(RATE * 0.18)), 0.18) * env(int(RATE * 0.18), decay=0.04) * 0.6
    save("dig", d, 0.6)
    w = lowpass(noise(0.35), 0.5) * (0.5 + 0.5 * np.sin(t(0.35) * 2 * np.pi * 18)) * env(int(RATE * 0.35), 0.03, 0.12)
    save("water", w, 0.45)
    r = lowpass(noise(0.12), 0.7) * env(int(RATE * 0.12), decay=0.025)
    r += tone(np.linspace(900, 500, int(RATE * 0.12)), 0.12, "square") * env(int(RATE * 0.12), decay=0.015) * 0.4
    save("rock", r, 0.6)
    rb = lowpass(noise(0.4), 0.35) * env(int(RATE * 0.4), decay=0.1)
    rb += tone(np.linspace(180, 50, int(RATE * 0.4)), 0.4) * env(int(RATE * 0.4), decay=0.08) * 0.8
    save("rock_break", rb, 0.75)
    sw = lowpass(noise(0.16), 0.15) * np.sin(np.linspace(0, np.pi, int(RATE * 0.16)))
    save("swish", sw, 0.35)
    save("plant", lowpass(noise(0.1), 0.2) * env(int(RATE * 0.1), decay=0.03) + blip([660], 0.1) * 0.3, 0.4)
    save("harvest", np.concatenate([lowpass(noise(0.05), 0.4) * env(int(RATE * 0.05), decay=0.02), blip([784, 1047], 0.07)]), 0.5)
    save("pickup", blip([880, 1320], 0.05), 0.4)
    # money and the store
    coin = np.concatenate([blip([1568], 0.05, "square", 0.03), blip([2093], 0.22, "square", 0.08)])
    save("coin", coin, 0.35)
    save("sell", np.concatenate([blip([1047, 1319, 1568], 0.05, "square", 0.03), blip([2093], 0.25, "square", 0.1)]), 0.35)
    save("no_sale", blip([392, 330], 0.09, "tri", 0.05), 0.35)
    save("door", lowpass(noise(0.25), 0.1) * env(int(RATE * 0.25), 0.01, 0.06) + tone(90, 0.25) * env(int(RATE * 0.25), decay=0.05) * 0.5, 0.6)
    # menus
    save("menu_move", blip([1200], 0.03, "square", 0.01), 0.18)
    save("menu_ok", blip([988, 1319], 0.045, "square", 0.02), 0.25)
    save("menu_back", blip([784, 523], 0.045, "square", 0.02), 0.22)
    save("error", blip([220, 196], 0.08, "square", 0.04), 0.25)
    # feet
    for name, k, f in [("step_grass", 0.12, 0), ("step_stone", 0.6, 0), ("step_wood", 0.3, 160)]:
        s = lowpass(noise(0.06), k) * env(int(RATE * 0.06), decay=0.012)
        if f:
            s += tone(f, 0.06) * env(int(RATE * 0.06), decay=0.015) * 0.6
        save(name, s, 0.22)
    # the Old Town
    save("hit", lowpass(noise(0.1), 0.6) * env(int(RATE * 0.1), decay=0.02) + tone(np.linspace(300, 120, int(RATE * 0.1)), 0.1, "square") * env(int(RATE * 0.1), decay=0.03) * 0.5, 0.55)
    save("hurt", tone(np.linspace(400, 150, int(RATE * 0.25)), 0.25, "square") * env(int(RATE * 0.25), decay=0.08), 0.35)
    save("monster_die", tone(np.linspace(600, 80, int(RATE * 0.4)), 0.4, "tri") * env(int(RATE * 0.4), decay=0.15) + lowpass(noise(0.4), 0.3) * env(int(RATE * 0.4), decay=0.1) * 0.5, 0.5)
    save("flare", lowpass(noise(0.6), 0.5) * env(int(RATE * 0.6), 0.02, 0.2) + tone(np.linspace(200, 900, int(RATE * 0.6)), 0.6) * env(int(RATE * 0.6), decay=0.2) * 0.3, 0.5)
    save("gate", tone(np.linspace(80, 60, int(RATE * 0.7)), 0.7, "square") * env(int(RATE * 0.7), 0.05, 0.3) * 0.5 + lowpass(noise(0.7), 0.08) * env(int(RATE * 0.7), 0.05, 0.3), 0.6)
    # moments
    save("levelup", blip([523, 659, 784, 1047, 1319], 0.09, "square", 0.06), 0.3)
    save("craft_done", blip([784, 988, 1175], 0.07, "tri", 0.05), 0.4)
    save("gift", blip([659, 880, 1109], 0.08, "tri", 0.06), 0.4)
    save("sleep", blip([523, 440, 349, 262], 0.16, "tri", 0.1), 0.35)
    save("animal", tone(np.linspace(260, 210, int(RATE * 0.35)), 0.35, "tri") * (0.6 + 0.4 * np.sin(t(0.35) * 2 * np.pi * 7)) * env(int(RATE * 0.35), 0.03, 0.12), 0.35)


# ------------------------------------------------------------------ music

NOTES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hz(name, octave):
    return 440.0 * 2 ** ((NOTES[name] + 12 * (octave + 1) - 69) / 12)


def pluck(freq, sec, bright=0.5):
    """A soft plucked string: a few harmonics with a fast decay."""
    x = t(sec)
    s = np.zeros_like(x)
    for h, a in [(1, 1.0), (2, 0.35 * bright), (3, 0.15 * bright)]:
        s += a * np.sin(2 * np.pi * freq * h * x) * np.exp(-x * (3 + h * 2))
    return s * np.clip(x / 0.004, 0, 1)


def pad(freqs, sec):
    x = t(sec)
    s = np.zeros_like(x)
    for f in freqs:
        s += np.sin(2 * np.pi * f * x + 0.3 * np.sin(2 * np.pi * 0.4 * x)) + 0.25 * np.sin(2 * np.pi * f * 2.003 * x)
    fade = np.minimum(1, np.minimum(x / 0.4, (sec - x) / 0.4))
    return s * fade / len(freqs)


def song(chords, bpm, bars_per_chord, melody_seed, out_name, mood=1.0):
    beat = 60.0 / bpm
    bar = beat * 4
    total = bar * bars_per_chord * len(chords)
    mix = np.zeros(int(RATE * total) + RATE)
    mrng = np.random.default_rng(melody_seed)

    def put(sig, at, vol):
        i = int(at * RATE)
        mix[i:i + len(sig)] += sig[: len(mix) - i] * vol

    for ci, (root, quality) in enumerate(chords):
        start = ci * bars_per_chord * bar
        r = NOTES[root]
        third = 3 if quality == "m" else 4
        tones = [r, r + third, r + 7]
        def f(semi, octv):
            return 440.0 * 2 ** ((semi + 12 * (octv + 1) - 69) / 12)
        put(pad([f(x, 3) for x in tones], bars_per_chord * bar), start, 0.16 * mood)
        for b in range(bars_per_chord * 4):
            put(pluck(f(r, 2), beat * 1.5, 0.3), start + b * beat, 0.32 if b % 2 == 0 else 0.0)
        # arpeggio, eighth notes
        pattern = [0, 1, 2, 1, 2, 0, 1, 2]
        for e in range(bars_per_chord * 8):
            semi = tones[pattern[e % 8]] + (12 if e % 8 in (4, 6) else 0)
            put(pluck(f(semi, 4), beat, 0.6), start + e * beat / 2, 0.12)
        # melody: chord tones and pentatonic steps, with rests
        scale = sorted({(x - r) % 12 for x in tones} | {0, 2, 4, 7, 9})
        for q in range(bars_per_chord * 4):
            if mrng.random() < 0.35:
                continue
            semi = r + scale[mrng.integers(len(scale))]
            put(pluck(f(semi, 5), beat * 2, 0.8), start + q * beat, 0.13)
    loop = mix[: int(RATE * total)]
    loop += mix[int(RATE * total):][: len(loop)].sum() * 0  # tails are cut so the loop joins cleanly
    wav = os.path.join(OUT, "_tmp.wav")
    peak = np.max(np.abs(loop)) or 1
    data = (loop / peak * 0.6 * 32767).astype("<i2").tobytes()
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "3",
                    os.path.join(OUT, "music_" + out_name + ".ogg")], check=True)
    os.remove(wav)


def make_music():
    song([("C", ""), ("A", "m"), ("F", ""), ("G", ""), ("C", ""), ("E", "m"), ("F", ""), ("G", "")], 84, 2, 3, "day")
    song([("A", "m"), ("F", ""), ("C", ""), ("G", ""), ("D", "m"), ("A", "m"), ("E", "m"), ("A", "m")], 66, 2, 11, "night", 0.8)
    song([("D", "m"), ("D", "m"), ("A", "m"), ("C", ""), ("D", "m"), ("G", "m"), ("A", ""), ("A", "")], 58, 2, 5, "delve", 0.9)


# ------------------------------------------------------------------ ambience loops

def to_ogg(x, name):
    wav = os.path.join(OUT, "_tmp.wav")
    peak = np.max(np.abs(x)) or 1
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((x / peak * 0.5 * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "2",
                    os.path.join(OUT, name + ".ogg")], check=True)
    os.remove(wav)


def fast_lowpass(x, k, passes=2):
    """Moving-average low-pass (fast enough for long loops)."""
    n = max(1, int(1 / k))
    ker = np.ones(n) / n
    for _ in range(passes):
        x = np.convolve(x, ker, mode="same")
    return x


def make_ambience():
    sec = 12.0
    n = int(RATE * sec)
    # rain: soft broadband hiss plus random drips; ends match so it loops
    r = fast_lowpass(rng.uniform(-1, 1, n), 0.25) * 0.6
    for _ in range(260):
        at = rng.integers(0, n - 800)
        f = rng.uniform(1800, 4200)
        d = tone(f, 0.03) * env(int(RATE * 0.03), decay=0.006) * rng.uniform(0.1, 0.3)
        r[at:at + len(d)] += d
    to_ogg(r, "ambient_rain")
    # birds: a few chirps scattered over quiet air
    b = fast_lowpass(rng.uniform(-1, 1, n), 0.05) * 0.05
    for _ in range(16):
        at = int(rng.uniform(0.2, sec - 1.0) * RATE)
        base = rng.uniform(2400, 4200)
        for k in range(int(rng.integers(2, 5))):
            seg = 0.07
            f = np.linspace(base * rng.uniform(1.0, 1.25), base * rng.uniform(0.8, 1.0), int(RATE * seg))
            c = tone(f, seg) * np.sin(np.linspace(0, np.pi, int(RATE * seg))) * 0.25
            i = at + int(k * RATE * 0.11)
            b[i:i + len(c)] += c
    to_ogg(b, "ambient_birds")
    # crickets: pulsing high tone in bursts
    c = np.zeros(n)
    x = t(sec)
    for f, rate, phase, vol in [(4300, 9.0, 0.0, 0.2), (4700, 7.0, 1.3, 0.14), (3900, 11.0, 2.1, 0.1)]:
        pulse = (np.sin(2 * np.pi * rate * x + phase) > 0.6).astype(float)
        group = (np.sin(2 * np.pi * 0.5 * x + phase) > -0.2).astype(float)
        c += np.sin(2 * np.pi * f * x) * fast_lowpass(pulse * group, 0.01, 1) * vol
    to_ogg(c, "ambient_crickets")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    make_sfx()
    make_ambience()
    # Dec 17: warmer music and calmer birds replace the first-pass versions
    import music2
    music2.make_songs(OUT)
    music2.make_birds(OUT)
    music2.make_crickets(OUT)
    print("wrote", len(os.listdir(OUT)), "files to", OUT)
