"""Hearthmark stand-in music, second pass (Dec 17).

Warmer than the first pass: soft electric-piano chords, a breathy flute-like
lead that plays real phrases (a motif, its answer, a bridge, the motif again),
a round bass, a light brush beat in the day song and a room reverb. Each loop
is circular, so it repeats without a seam.

    python3 tools/standin_sound/make_standin_sound.py   (calls make_songs())
"""
import os
import subprocess
import wave

import numpy as np

RATE = 32000
NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}


def midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def tt(sec):
    return np.arange(int(RATE * sec)) / RATE


def keys(m, sec, vel=1.0):
    """Electric-piano voice: bell-ish attack, warm body, slow tremolo."""
    x = tt(sec)
    f = midi_hz(m)
    body = np.sin(2 * np.pi * f * x) + 0.18 * np.sin(2 * np.pi * 2 * f * x) * np.exp(-x * 3)
    bell = 0.25 * np.sin(2 * np.pi * 4.01 * f * x) * np.exp(-x * 9)
    trem = 1 + 0.08 * np.sin(2 * np.pi * 4.5 * x)
    envl = np.clip(x / 0.01, 0, 1) * np.exp(-x * 1.1) * np.clip((sec - x) / 0.15, 0, 1)
    return (body + bell) * trem * envl * vel


def flute(m, sec, vel=1.0):
    """Breathy lead: soft attack, delayed vibrato, a little air noise."""
    x = tt(sec)
    f = midi_hz(m)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * x) * np.clip((x - 0.18) / 0.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / RATE
    tone = np.sin(ph) + 0.12 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph)
    air = np.random.default_rng(int(m * 97 + sec * 10)).normal(0, 1, len(x))
    air = np.convolve(air, np.ones(6) / 6, "same") * 0.05
    envl = np.clip(x / 0.07, 0, 1) * np.clip((sec - x) / 0.12, 0, 1) * (0.85 + 0.15 * np.exp(-x * 2))
    return (tone + air) * envl * vel


def bass(m, sec, vel=1.0):
    x = tt(sec)
    f = midi_hz(m)
    s = np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * 2 * f * x) * np.exp(-x * 6)
    return s * np.clip(x / 0.008, 0, 1) * np.exp(-x * 1.6) * np.clip((sec - x) / 0.08, 0, 1) * vel


def brush(sec, rng):
    """A soft shaker / brush hit."""
    n = int(RATE * sec)
    s = rng.normal(0, 1, n)
    s = s - np.convolve(s, np.ones(4) / 4, "same")  # keep the hiss, drop the rumble
    return s * np.exp(-np.arange(n) / RATE * 38) * 0.5


def reverb(x, seconds=2.2, wet=0.28, seed=3):
    """Circular convolution with a decaying-noise room, so the loop joins cleanly."""
    rng = np.random.default_rng(seed)
    n = int(RATE * seconds)
    ir = rng.normal(0, 1, n) * np.exp(-np.arange(n) / RATE * (6.9 / seconds))
    ir = np.convolve(ir, np.ones(8) / 8, "same")  # darker tail
    ir[: int(RATE * 0.012)] = 0  # a short pre-delay
    ir /= np.sqrt(np.sum(ir ** 2))
    size = len(x)
    pad = np.zeros(size)
    pad[: min(n, size)] = ir[: size]
    wetsig = np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(pad), size)
    return x * (1 - wet) + wetsig * wet * 2.2


def snap(m, allowed):
    """Nearest MIDI note whose pitch class is in `allowed`."""
    for d in [0, 1, -1, 2, -2]:
        if (m + d) % 12 in allowed:
            return m + d
    return m


def song(name, chords, bpm, seed, lead_oct=72, mood="day", out_dir="."):
    """chords: list of (root, quality) with one chord per bar. Plays the list as
    A A B A sections where B is the second half of the list."""
    rng = np.random.default_rng(seed)
    beat = 60.0 / bpm
    bar = beat * 4
    half = len(chords) // 2
    order = chords[:half] + chords[:half] + chords[half:] + chords[:half]
    total = bar * len(order)
    mix = np.zeros(int(RATE * total) + RATE * 3)

    def put(sig, at, vol):
        i = int(at * RATE)
        mix[i:i + len(sig)] += sig[: max(0, len(mix) - i)] * vol

    # a two-bar motif (rhythm in beats, scale steps), reused and varied
    rhythms = [[1.5, 0.5, 1, 1, 2, 2], [1, 1, 1, 1, 3, 1], [0.5, 0.5, 1, 2, 2, 2], [2, 1, 1, 1.5, 0.5, 2]]
    motif_r = rhythms[rng.integers(len(rhythms))]
    motif_s = [int(v) for v in rng.integers(-2, 3, len(motif_r))]
    answer_s = [-v for v in motif_s]
    scale = {0, 2, 4, 5, 7, 9, 11} if mood == "day" else {0, 2, 3, 5, 7, 8, 10}
    key_root = NOTE[chords[0][0]]
    scale_pc = {(key_root + s) % 12 for s in scale}

    for bi, (root, q) in enumerate(order):
        start = bi * bar
        r = NOTE[root]
        third = 3 if q == "m" else 4
        tones = [r, r + third, r + 7]
        seventh = r + (10 if q == "m" else 11) if mood != "delve" else r + 7
        # keys: a voiced chord, re-struck softly on beat 3
        voicing = [48 + ((tones[1]) % 12), 48 + (tones[2] % 12), 48 + (seventh % 12) + 12, 60 + (r % 12)]
        for m in voicing:
            put(keys(m, bar * 0.95, 0.5), start, 0.09)
            if mood == "day":
                put(keys(m, bar * 0.45, 0.35), start + 2 * beat, 0.07)
        # bass: root on 1, fifth on 3 (day), root only at night
        put(bass(36 + r % 12, beat * 2), start, 0.34)
        if mood == "day":
            put(bass(36 + (r + 7) % 12, beat * 1.5), start + 2 * beat, 0.26)
            for k in range(8):
                put(brush(0.12, rng), start + k * beat / 2, 0.018 if k % 2 else 0.03)
        # lead: motif on even bars of a pair, answer on odd, rests in the bridge's first bar
        section = bi // half
        if section == 2 and bi % half == 0:
            continue
        steps = motif_s if (bi % 2 == 0) else answer_s
        pos = 0.0
        note = lead_oct + (r % 12) + (12 if (r % 12) < 5 and mood == "day" else 0)
        note = snap(note + (4 if bi % 4 == 2 else 0), {t % 12 for t in tones})
        rhythm = motif_r if bi % 2 == 0 else motif_r[::-1]
        for j, dur in enumerate(rhythm):
            if pos >= 4:
                break
            dur = min(dur, 4 - pos)
            if j > 0:
                note = snap(note + steps[j % len(steps)] * (1 if j % 2 else 2), scale_pc)
            # land on a chord tone on strong beats
            if pos in (0, 2):
                note = snap(note, {t % 12 for t in tones})
            if mood != "day" and rng.random() < 0.25:
                pos += dur
                continue
            put(flute(note, dur * beat * 0.98), start + pos * beat, 0.16)
            pos += dur

    loop = mix[: int(RATE * total)]
    tail = mix[int(RATE * total):]
    loop[: len(tail)] += tail[: len(loop)]  # wrap the last notes' tails onto the start
    loop = reverb(loop, 2.6 if mood != "day" else 2.0, 0.32 if mood != "day" else 0.25)
    loop = np.tanh(loop / (np.max(np.abs(loop)) or 1) * 1.2)  # gentle glue
    write_ogg(loop, os.path.join(out_dir, "music_" + name + ".ogg"))


def write_ogg(x, path, peak=0.7):
    wav = path + ".tmp.wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((x / (np.max(np.abs(x)) or 1) * peak * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", path], check=True)
    os.remove(wav)


def make_songs(out_dir):
    # Day: bright, easy, F major with a lift in the bridge.
    song("day", [("F", ""), ("D", "m"), ("Bb", ""), ("C", ""), ("A", "m"), ("D", "m"), ("G", "m"), ("C", "")],
         92, 21, 72, "day", out_dir)
    # Night: slow, warm minor.
    song("night", [("A", "m"), ("F", ""), ("C", ""), ("G", ""), ("D", "m"), ("A", "m"), ("E", "m"), ("A", "m")],
         64, 8, 69, "night", out_dir)
    # Old Town: low, sparse, uneasy.
    song("delve", [("D", "m"), ("Bb", ""), ("D", "m"), ("A", ""), ("G", "m"), ("D", "m"), ("Eb", ""), ("A", "")],
         56, 5, 62, "delve", out_dir)


def make_birds(out_dir, sec=40.0):
    """Quiet country air with an occasional bird: a few calls in 40 seconds,
    some far away, instead of constant chirping."""
    rng = np.random.default_rng(12)
    n = int(RATE * sec)
    # a soft wind bed that breathes
    air = rng.normal(0, 1, n)
    for _ in range(3):
        air = np.convolve(air, np.ones(40) / 40, "same")
    swell = 0.6 + 0.4 * np.sin(2 * np.pi * np.arange(n) / n * 3)  # whole cycles, so it loops
    out = air / (np.max(np.abs(air)) or 1) * 0.12 * swell
    calls = [2.5, 9.0, 16.5, 21.0, 29.5, 35.0]
    for i, at in enumerate(calls):
        far = 0.35 if i % 2 else 1.0
        kind = i % 3
        base = rng.uniform(2600, 3600)
        notes = [(0, 0.16, 1.0, 0.92), (0.24, 0.22, 0.85, 0.8)] if kind == 0 else \
                [(k * 0.07, 0.05, 1.1, 1.0) for k in range(5)] if kind == 1 else \
                [(0, 0.12, 0.9, 1.15), (0.2, 0.12, 0.9, 1.15), (0.42, 0.3, 1.2, 0.85)]
        for off, dur, f0, f1 in notes:
            x = tt(dur)
            f = np.linspace(base * f0, base * f1, len(x))
            c = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.sin(np.linspace(0, np.pi, len(x))) ** 2
            j = int((at + off) * RATE)
            out[j:j + len(c)] += c * 0.22 * far
    out = reverb(out, 1.4, 0.35, seed=9)
    write_ogg(out, os.path.join(out_dir, "ambient_birds.ogg"), 0.35)


def make_crickets(out_dir, sec=40.0):
    """A soft summer night (Dec 17: the first version was one pulsing tone and
    sounded like an alarm). A dozen crickets at different pitches and distances,
    each chirping in its own slow rhythm, over a hush of night air."""
    rng = np.random.default_rng(31)
    n = int(RATE * sec)
    air = rng.normal(0, 1, n)
    for _ in range(4):
        air = np.convolve(air, np.ones(60) / 60, "same")
    out = air / (np.max(np.abs(air)) or 1) * 0.05
    for c in range(12):
        f = rng.uniform(3600, 5000)
        far = rng.uniform(0.15, 1.0) ** 1.5      # most of them are some way off
        period = rng.uniform(0.7, 1.6)           # seconds between chirps
        pulses = int(rng.integers(2, 4))         # each chirp is 2-3 quick pulses
        rest = rng.uniform(2.0, 7.0)             # then it goes quiet for a while
        song_len = rng.uniform(3.0, 8.0)
        tcur = rng.uniform(0, 4)
        while tcur < sec - 0.3:
            end = min(sec - 0.3, tcur + song_len)
            while tcur < end:
                for p in range(pulses):
                    st = int((tcur + p * 0.045) * RATE)
                    ln = int(0.028 * RATE)
                    if st + ln >= n:
                        break
                    x = np.arange(ln) / RATE
                    envp = np.sin(np.pi * np.arange(ln) / ln) ** 2
                    tone = np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * f * 2 * x)
                    out[st:st + ln] += tone * envp * 0.16 * far
                tcur += period * rng.uniform(0.9, 1.1)
            tcur += rest
    # distance softens the highs: a gentle low-pass over everything
    soft = np.convolve(out, np.ones(3) / 3, "same")
    write_ogg(soft, os.path.join(out_dir, "ambient_crickets.ogg"), peak=0.32)
