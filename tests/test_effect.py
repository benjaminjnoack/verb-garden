"""Bench tests of the reverbs (README.md "Controls"), run by `make test`
after the tests every pedal shares: flowerbox/docs/testing.md.

A steady tone says little about a reverb: it lands on a random point of a
jagged response, which the modulated delays keep moving. So these tests play
noise and compare its power over whole bands with bypass or with another
knob position. The noise repeats every 81.92 ms, the length of one capture,
so its tones fall on FFT bins (scope.py, multitone).

Limits: in five runs on 2026-12-25 RT60 moved by up to 10%, the filters'
worst error was 0.47 dB, and the pre-delay was within 0.3 ms."""

import math
import time

import numpy as np
import pytest

import scope
from pedal_test import BYPASS_THD_PCT

FS = 48000.0
TYPES = ["hall", "plate", "spring"]


def db(power_ratio):
    return 10 * np.log10(power_ratio)


class Noise:
    """Noise with equal power in every octave, and its power at J3."""

    def __init__(self, dev):
        self.dev = dev

    def play(self, lo=100.0, hi=4000.0, amp=0.5):
        f_rep = scope.MT_FS / scope.MT_N
        self.bins = np.arange(math.ceil(lo / f_rep), int(hi / f_rep) + 1)
        self.freqs = self.bins * f_rep
        phase = np.random.default_rng(1).uniform(0, 2 * np.pi, len(self.bins))
        i = np.arange(scope.AWG_N)[:, None]
        x = (np.cos(2 * np.pi * self.bins * i / scope.AWG_N + phase) / np.sqrt(self.bins)).sum(axis=1)
        self.dev.custom(x / np.max(np.abs(x)), f_rep, amp)

    def power(self, settle=0.8, captures=10):
        """Mean power at each of the noise's tones. Ten captures take about
        a second, one turn of the plate's modulation."""
        time.sleep(settle)
        fs, n = self.dev.set_rate(scope.MT_FS, scope.MT_N)
        assert (round(fs), n) == (scope.MT_FS, scope.MT_N), f"scope gave {fs} Hz, {n} samples"
        total = np.zeros(len(self.bins))
        for _ in range(captures):
            x = self.dev.acquire(n)[0]
            assert np.max(np.abs(x)) < 2.45, "the output exceeds the scope's range"
            total += np.abs(np.fft.rfft(x)[self.bins]) ** 2
            time.sleep(0.02)
        return total / captures


@pytest.fixture
def noise(bench):
    return Noise(bench.dev)


DRY = {}


def dry_power(pedal, noise):
    """noise.power() in bypass, measured once a run for each band."""
    band = (noise.freqs[0], noise.freqs[-1])
    if band not in DRY:
        pedal.set("fx", "off")
        DRY[band] = noise.power(settle=0.3, captures=2)
        pedal.set("fx", "on")
    return DRY[band]


def capture(dev, seconds):
    fs, n = dev.set_rate(8192 / seconds, 8192)
    x = dev.acquire(n)[0]
    return x - x.mean(), fs


# ------------------------------------------------------------------- types

@pytest.mark.parametrize("kind", TYPES)
def test_loudness(pedal, noise, check, kind):
    """The types are equally loud: designed for -1.3 dB against bypass, on
    average over 100 Hz-4 kHz at half decay (aa06967), and measured at -0.7
    to -1.7. The mix is equal-power, so halfway the powers of dry and reverb
    add up."""
    pedal.set("type", kind)
    pedal.set("decay", 0.5)
    noise.play()
    # The hall's delays wander at random: over one second its level still
    # moves by 1 dB, over three by 0.45 dB (300 captures, 2026-12-25).
    captures = 30 if kind == "hall" else 10
    wet = noise.power(settle=1.5, captures=captures).sum()
    pedal.set("mix", 0.5)
    half = noise.power(settle=0.3, captures=captures).sum()
    dry = dry_power(pedal, noise).sum()
    check("reverb_db", db(wet / dry), -2.3, -0.1)
    check("half_mix_db", db(half / dry) - db((1 + wet / dry) / 2), -1.2, 1.2)


# Bursts repeat every 0.82 s, the length of one capture at 10 kHz.
BURST_FS, BURST_N = 10_000.0, 8192


def burst_response(dev):
    """Envelope at J3 (V) from the start of a 4 ms burst, one value per
    0.1 ms. The dry signal must be in the mix: its peak marks the start."""
    fs, n = dev.set_rate(BURST_FS, BURST_N)
    i = np.arange(scope.AWG_N)
    t = i * BURST_N / BURST_FS / scope.AWG_N
    dev.custom(np.where(t < 0.004, np.sin(2 * np.pi * 1000 * t) * np.sin(np.pi * t / 0.004) ** 2, 0),
               fs / n, 1.0)
    time.sleep(1.2)  # over a period, for the previous signal to die away
    x = dev.acquire(n)[0]
    spectrum = np.fft.fft(x - x.mean())
    f = np.abs(np.fft.fftfreq(n, 1 / fs))
    spectrum[(f < 500) | (f > 1500)] = 0
    spectrum[n // 2:] = 0
    env = 2 * np.abs(np.fft.ifft(spectrum))
    return np.roll(env, 20 - int(np.argmax(env)))  # the peak is 2 ms in


FIRST_MS = {"hall": (30, 55), "plate": (6, 20), "spring": (30, 75)}
TREBLE_DB = {"hall": (-6, -1), "plate": (-5, 0), "spring": (-30, -14)}


@pytest.mark.parametrize("kind", TYPES)
def test_character(pedal, bench, noise, check, kind):
    """Each name selects its own reverb. The plate answers at once, the hall
    and the spring after their shortest delay line (40 ms); only the spring
    has nothing above 4.4 kHz."""
    pedal.set("type", kind)
    noise.play(500, 9000)
    gain = noise.power() / dry_power(pedal, noise)
    f = noise.freqs
    check("treble_db", db(gain[f > 6000].mean() / gain[f < 3000].mean()), *TREBLE_DB[kind])
    pedal.set("mix", 0.5)
    env = burst_response(bench.dev)
    late = env[60:]  # after the dry burst
    check("first_ms", 6 + 0.1 * int(np.argmax(late > 0.25 * late.max())), *FIRST_MS[kind])


# ------------------------------------------------------------------- decay

def rt60(dev, seconds):
    """Stop W1 and fit the slope of the level, in 40 ms steps, down to 10 dB
    above the noise: seconds to fall by 60 dB."""
    dev.tone_off()
    x, fs = capture(dev, seconds)
    w = int(0.04 * fs)
    level = db(np.mean(x[:len(x) // w * w].reshape(-1, w) ** 2, axis=1) + 1e-12)
    quiet = np.nonzero(level < -58)[0]
    end = quiet[0] if len(quiet) else len(level)
    assert end >= 4, "no tail to measure"
    return -60 / np.polyfit(np.arange(1, end) * w / fs, level[1:end], 1)[0]


# What the knob asks for is 0.3, 1.73 and 10 s. The plate's diffusers alone
# ring for 0.57 s, and the spring stops at 5 s.
RT60_S = {"hall": {0.0: 0.3, 0.5: 1.73, 1.0: 10}, "plate": {0.0: 0.6, 0.5: 1.73, 1.0: 10},
          "spring": {0.0: 0.3, 0.5: 1.73, 1.0: 5}}


@pytest.mark.parametrize("knob", [0.0, 0.5, 1.0])
@pytest.mark.parametrize("kind", TYPES)
def test_decay(pedal, noise, check, kind, knob):
    """RT60 at 200 Hz-1 kHz, below the damping in the loops."""
    pedal.set("type", kind)
    pedal.set("decay", knob)
    if knob == 1.0:  # down 6.2 dB: built up this long, it can reach the limiter
        pedal.set("level", 0.35)
    noise.play(200, 1000)
    time.sleep(0.6 + 1.9 * knob)
    want = RT60_S[kind][knob]
    check("rt60_s", rt60(noise.dev, 2.0 if knob else 1.0), want * 0.75, want * 1.3)


def test_tail(pedal, noise, check):
    """Changing the type keeps what was played ringing, in the new type;
    bypass cuts it."""
    pedal.set("decay", 1.0)
    noise.play()
    time.sleep(2)
    noise.dev.tone_off()
    levels = {}
    for name, value in (("type", "hall"), ("type", "spring"), ("fx", "off")):
        pedal.set(name, value)
        # Cutting the tail mid-wave leaves a step that settles below 40 Hz for
        # up to 0.25 s, 0.2 to 0.6 mV by chance. The tail lasts 10 s, so one
        # that got through bypass would still show after that.
        time.sleep(0.3 if value == "off" else 0.05)
        x, _ = capture(noise.dev, 0.2)
        levels[value] = 1000 * np.sqrt(np.mean(x ** 2))
    check("hall_mv", levels["hall"], 15, 1000)
    check("spring_mv", levels["spring"], 15, 1000)
    check("bypass_mv", levels["off"], 0, 0.6)


# ------------------------------------------------------- the other controls

def test_predelay(pedal, bench, check):
    """The plate answers 0 to 150 ms later with the pre-delay on; off, the
    knob does nothing."""
    pedal.set("mix", 0.5)

    def answer(knob):
        pedal.set("predelay", knob)
        env = burst_response(bench.dev)
        env[:60] = 0  # the dry burst
        return env

    reference = answer(0.0)

    def later_ms(env):
        match = np.fft.irfft(np.fft.rfft(env) * np.conj(np.fft.rfft(reference)))
        lag = int(np.argmax(match))
        return 0.1 * (lag - len(env) if lag > len(env) // 2 else lag)

    check("off_ms", later_ms(answer(1.0)), -2, 2)
    pedal.set("pre", "on")
    for knob in (0.0, 0.5, 1.0):
        check(f"on_{knob:g}_ms", later_ms(answer(knob)), 150 * knob - 2, 150 * knob + 2)


def coefficient(hz):
    """DaisySP's Tone and ATone (tone.cpp, atone.cpp)."""
    b = 2 - math.cos(2 * math.pi * hz / FS)
    return b - math.sqrt(b * b - 1)


def tone_power(freqs, knob):
    """Low-pass, 800 Hz to 12 kHz."""
    c = coefficient(800 * 15 ** knob)
    return np.abs((1 - c) / (1 - c * np.exp(-2j * np.pi * freqs / FS))) ** 2


def tight_power(freqs, knob):
    """High-pass, 20 to 800 Hz."""
    c = coefficient(20 * 40 ** knob)
    z = np.exp(-2j * np.pi * freqs / FS)
    return np.abs(c * (1 - z) / (1 - c * z)) ** 2


def test_filters(pedal, noise, check):
    """Tone and tight against their design, in six bands, 60 Hz-8 kHz,
    relative to both where they filter least."""
    noise.play(60, 8000)
    open_power = noise.power()
    f = noise.freqs
    band = np.digitize(f, np.geomspace(60, 8000, 7)[1:-1])
    for name, model, open_at, knobs in (("tone", tone_power, 1.0, (0.0, 0.5)),
                                        ("tight", tight_power, 0.0, (0.5, 1.0))):
        for knob in knobs:
            pedal.set(name, knob)
            got = noise.power(settle=0.8)
            want = open_power * model(f, knob) / model(f, open_at)
            error = db(np.bincount(band, got) / np.bincount(band, want))
            check(f"{name}_{knob:g}_error_db", np.max(np.abs(error)), 0, 1)
        pedal.set(name, open_at)


def test_dry(pedal, bench, check):
    """With the mix fully down the effect sounds like bypass."""
    pedal.set("mix", 0.0)
    on = bench.tone()
    pedal.set("fx", "off")
    check("gain_db", on["gain_db"] - bench.tone()["gain_db"], -0.05, 0.05)
    check("thd_pct", on["thd"] * 100, *BYPASS_THD_PCT)


def test_level_knob(pedal, bench, check):
    """The level knob follows its square law, 0 dB at noon, and at full
    level normal playing (0.6 V) is still below the limiter. At 0.25 the
    tone is only 38 mV, where bypass itself reads 0.39-0.42 % THD
    (daisy-driver, 2026-12-26), hence the wider limit."""
    pedal.set("mix", 0.0)
    pedal.set("fx", "off")
    bypass = bench.tone()["gain_db"]
    pedal.set("fx", "on")
    for level, want, thd in ((0.25, -12.04, 0.6), (0.5, 0, 0.15), (1.0, 12.04, 0.15)):
        pedal.set("level", level)
        r = bench.tone()
        check(f"{level:g}_db", r["gain_db"] - bypass, want - 0.1, want + 0.1)
        check(f"{level:g}_thd_pct", r["thd"] * 100, 0, thd)


@pytest.mark.parametrize("mix", [0.0, 1.0])
def test_level_down_is_silent(pedal, bench, check, mix):
    pedal.set("mix", mix)
    pedal.set("level", 0.0)
    check("rms_v", bench.tone()["rms_ac"], 0, 0.002)


def test_level_is_limited(pedal, bench, check):
    """A 1.3 V input with the level full up: the limiter flattens the output
    at 1.5 V (1.53 at J3 with the leads' +0.2 dB), so its rms can't pass
    that. The peak can: the codec's filter overshoots sharp edges, on
    daisy-driver to 0.84 V from a 0.6 V limit (2026-12-26). Dry only, as a
    steady tone's level in the reverb is not predictable."""
    pedal.set("mix", 0.0)
    pedal.set("level", 1.0)
    r = bench.tone(amp=1.3)
    check("peak_v", max(abs(r["pk_pos"]), abs(r["pk_neg"])), 1.0, 2.3)
    check("rms_v", r["rms_ac"], 0.7, 1.57)


# ----------------------------------------------------------- noise and load

@pytest.mark.parametrize("kind", TYPES)
def test_silence(pedal, bench, check, kind):
    """Nothing builds up without input at the longest decay, and the SDRAM
    the delay lines are in adds nothing."""
    pedal.set("type", kind)
    pedal.set("pre", "on")
    bench.dev.tone_off()
    time.sleep(1.5)  # empties the reverbs, at the baseline's shortest decay
    pedal.set("decay", 1.0)
    check("noise_mv", 1000 * bench.noise(settle=1)["rms"], 0, 0.6)


def test_cpu_load(pedal, check):
    """All three types run all the time, whichever is heard."""
    time.sleep(2.1)  # a full averaging window
    check("load_pct", float(pedal.cpu()["load"].rstrip("%")), 0, 53)
