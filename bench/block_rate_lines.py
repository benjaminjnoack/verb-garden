#!/usr/bin/env python3
"""Find very weak steady lines at J3, such as the FX-loop tone at 1 kHz.

scope.py's captures last 82 ms, too short to see a 30 uV line in 200 uV of
noise. This takes a continuous record (the AD2's record mode) with W1 off:

  record      one state of the flashed firmware: sets the controls over J7,
              records, prints the lines, keeps the raw samples in --raw
  summarise   all states in --raw: spectra, averaged-block and summary CSVs
              in bench/
  plot        the figures in flowerbox/docs/images/, from those CSVs; commit
              them in flowerbox

Run from the repository's top, WaveForms closed, no amp connected:
  .venv/bin/python bench/block_rate_lines.py record --raw DIR --name before \\
      --set "fx=off type=hall"
  .venv/bin/python bench/block_rate_lines.py summarise --raw DIR
  .venv/bin/python bench/block_rate_lines.py plot --stamp 2026-12-28-0745

Lines: the power spectra of 5 s pieces (0.2 Hz bins, Blackman-Harris) are
averaged; a line is the energy of +-4 bins, in V peak. Averaged block: the
samples are folded at the block rate, which is searched within 0.1 Hz of
BLOCK_RATE for the strongest result, because the pedal and the AD2 have separate
clocks. That search can only make a quiet state look worse, not better.
flowerbox/docs/fx-loop-tone.md uses the results.
"""
import argparse
import ctypes as C
import csv
import datetime as dt
import json
import sys
import time
from pathlib import Path

import numpy as np

TOP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOP / "flowerbox/tools/bench"))
import scope  # noqa: E402
from pedal_remote import Pedal  # noqa: E402

FS = 100_000
PIECE = 5 * FS
ACQMODE_RECORD = 3  # Digilent dwfconstants.py, acqmodeRecord
PHASE_BINS = 100
# The line's frequency by this AD2's clock (84c55e0, 2026-12-28). The nominal
# 1 kHz is a little off, which also tells it from USB's 1000.00 Hz frame rate.
BLOCK_RATE = 1000.275


def record(dev, seconds):
    d, h = dev.dwf, dev.h
    total = int(seconds * FS)
    d.FDwfAnalogInAcquisitionModeSet(h, ACQMODE_RECORD)
    d.FDwfAnalogInFrequencySet(h, C.c_double(FS))
    d.FDwfAnalogInRecordLengthSet(h, C.c_double(seconds))
    dev._ok(d.FDwfAnalogInConfigure(h, 1, 0), "configure record")
    got = C.c_double()
    d.FDwfAnalogInFrequencyGet(h, C.byref(got))
    if abs(got.value - FS) > 1e-6 * FS:
        sys.exit(f"scope gave {got.value} Hz")
    time.sleep(1)
    dev._ok(d.FDwfAnalogInConfigure(h, 0, 1), "start record")
    out, n, t0 = [], 0, time.time()
    while n < total:
        sts, avail, lost, bad = C.c_byte(), C.c_int(), C.c_int(), C.c_int()
        dev._ok(d.FDwfAnalogInStatus(h, 1, C.byref(sts)), "scope status")
        d.FDwfAnalogInStatusRecord(h, C.byref(avail), C.byref(lost), C.byref(bad))
        if lost.value or bad.value:
            sys.exit(f"record lost {lost.value} and corrupted {bad.value} samples; run it again")
        if avail.value:
            buf = (C.c_double * avail.value)()
            dev._ok(d.FDwfAnalogInStatusData(h, 0, buf, avail.value), "read record")
            out.append(np.frombuffer(buf, dtype=np.float64).copy())
            n += avail.value
        elif sts.value == scope.STATE_DONE:
            break
        if time.time() - t0 > seconds + 15:
            sys.exit("record timed out")
        time.sleep(0.002)
    x = np.concatenate(out)[:total]
    if len(x) < total:
        sys.exit(f"record ended after {len(x)} of {total} samples")
    return x


def line_spectrum(x):
    """V peak of a line centred on each 0.2 Hz bin (energy of +-4 bins)."""
    w = scope.bh4(PIECE)
    p = np.mean([np.abs(np.fft.rfft((s - s.mean()) * w)) ** 2
                 for s in x[:len(x) // PIECE * PIECE].reshape(-1, PIECE)], axis=0)
    return np.sqrt(4 * np.convolve(p, np.ones(9), "same") / (PIECE * np.sum(w ** 2)))


def line_at(amp, f):
    b = round(f * PIECE / FS)
    return amp[b - 2:b + 3].max()


def noise_near(amp, f):
    b = round(f * PIECE / FS)
    return float(np.median(np.r_[amp[b - 400:b - 25], amp[b + 26:b + 401]]))


def fine_line(x, f):
    """V peak at exactly f over the whole record, and the 95th percentile of
    its neighbours: the most sensitive test for one line at a known place."""
    x, n = x - x.mean(), len(x)
    w = scope.bh4(n)
    mag = np.abs(np.fft.rfft(x * w)) * 2 / w.sum()
    k = round(f * n / FS)
    near = np.r_[mag[k - 400:k - 10], mag[k + 11:k + 401]]
    a = abs((x * w * np.exp(-2j * np.pi * f * np.arange(n) / FS)).sum()) * 2 / w.sum()
    return a, float(np.percentile(near, 95))


def averaged_block(x):
    """(block rate, mean waveform of one block in PHASE_BINS steps)."""
    x = x - x.mean()
    t = np.arange(len(x)) / FS

    def fold(f):
        b = ((t * f) % 1 * PHASE_BINS).astype(int)
        return np.bincount(b, x, PHASE_BINS) / np.bincount(b, minlength=PHASE_BINS)
    f, step = BLOCK_RATE, 0.01
    for _ in range(3):
        tries = f + step * np.arange(-10, 11)
        f = max(tries, key=lambda c: np.var(fold(c)))
        step /= 10
    y = fold(f)
    return f, y - y.mean()


def cmd_record(a):
    a.raw.mkdir(parents=True, exist_ok=True)
    with Pedal() as p:
        p.require_remote()
        if a.set:
            p.apply(a.set)
        time.sleep(a.settle)
        dev = scope.AD2()
        try:
            x = record(dev, a.seconds)
        finally:
            dev.close()
        meta = {"id": p.id().removeprefix("id "), "state": p.get(), "cpu": p.command("cpu"),
                "when": dt.datetime.now().isoformat(timespec="seconds")}
    np.savez(a.raw / f"{a.name}.npz", x=x, meta=json.dumps(meta))
    amp = line_spectrum(x)
    f, y = averaged_block(x)
    print(f"{a.name}: {meta['id']}\n  {meta['state']}\n  {meta['cpu']}")
    print(f"  rms {x.std() * 1e6:.0f} uV, peak {np.abs(x - x.mean()).max() * 1e3:.2f} mV; lines uV pk: "
          + " ".join(f"{k}k={line_at(amp, BLOCK_RATE * k) * 1e6:.1f}({noise_near(amp, BLOCK_RATE * k) * 1e6:.1f})"
                     for k in range(1, 14)))
    print(f"  averaged block at {f:.4f} Hz: {np.ptp(y) * 1e6:.1f} uV p-p, {y.std() * 1e6:.1f} rms")


def cmd_summarise(a):
    states = sorted(((json.loads(str(z["meta"])), p.stem, z["x"])
                     for p in a.raw.glob("*.npz") for z in [np.load(p)]), key=lambda s: s[0]["when"])
    stamp = dt.datetime.fromisoformat(states[-1][0]["when"]).strftime("%Y-%m-%d-%H%M")
    cells = np.arange(200, 14000, 5)
    lines, blocks, summary = [], [], []
    for meta, name, x in states:
        amp = line_spectrum(x)
        idx = np.round(cells * PIECE / FS).astype(int)
        # Cells are centred on their frequency, so 1000 Hz is inside one
        lines.append([amp[i - 12:i + 13].max() * 1e6 for i in idx])
        f, y = averaged_block(x)
        blocks.append(y * 1e6)
        cpu = dict(i.split("=") for i in meta["cpu"].split()[1:])
        summary.append([name, meta["when"], meta["id"], meta["state"].split("|")[0].strip(),
                        cpu["avg"], cpu["period"], cpu["load"], cpu.get("late", ""),
                        f"{x.std() * 1e6:.1f}", f"{f:.4f}", f"{np.ptp(y) * 1e6:.2f}"]
                       + [f"{line_at(amp, BLOCK_RATE * k) * 1e6:.2f}" for k in range(1, 14)]
                       + [f"{noise_near(amp, 1000) * 1e6:.2f}"]
                       + [f"{v * 1e6:.2f}" for v in fine_line(x, f)])
    names = [s[1] for s in states]

    def save(kind, header, rows):
        p = TOP / "bench" / f"{stamp}-j3-tone-{kind}.csv"
        with p.open("w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(rows)
        print("saved", p.relative_to(TOP))
    save("spectra", ["cell_centre_hz"] + [n + "_uV_pk" for n in names],
         [[c] + [f"{v:.2f}" for v in r] for c, r in zip(cells, zip(*lines))])
    save("averaged-block", ["fraction_of_block"] + [n + "_uV" for n in names],
         [[(i + 0.5) / PHASE_BINS] + [f"{v:.2f}" for v in r] for i, r in enumerate(zip(*blocks))])
    save("summary", ["state", "when", "firmware", "controls", "cpu_avg_cycles", "cpu_period_cycles", "load",
                     "late", "rms_uV", "fold_hz", "averaged_block_uV_pp"]
         + [f"line_{k}khz_uV_pk" for k in range(1, 14)] + ["floor_near_1khz_uV_pk", "whole_record_line_uV_pk", "whole_record_floor95_uV_pk"], summary)


BURST, SPREAD, OTHER = "#f47230", "#257de0", "#666666"
INK, MUTED = "#191919", "#666666"


def cmd_plot(a):
    """The figures of flowerbox/docs/fx-loop-tone.md, from the CSVs summarise wrote."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
                         "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": "#cccccc",
                         "axes.spines.top": False, "axes.spines.right": False, "svg.hashsalt": "tone"})

    def load(kind):
        with (TOP / "bench" / f"{a.stamp}-j3-tone-{kind}.csv").open() as fh:
            rows = list(csv.reader(fh))
        return {h: [r[i] for r in rows[1:]] for i, h in enumerate(rows[0])}
    spec, block, summ = load("spectra"), load("averaged-block"), load("summary")
    info = {n: {k: v[i] for k, v in summ.items()} for i, n in enumerate(summ["state"])}
    hz = np.array(spec["cell_centre_hz"], float) / 1000
    out = TOP / "flowerbox/docs/images"
    out.mkdir(parents=True, exist_ok=True)

    def panels(fname, rows, title, ymax, labels):
        fig, axs = plt.subplots(len(rows), 1, sharex=True, squeeze=False,
                                figsize=(9, 1.2 + (2.9 if len(rows) == 1 else 1.75 * len(rows))))
        for ax, (name, text, colour) in zip(axs[:, 0], rows):
            y = np.array(spec[name + "_uV_pk"], float)
            ax.plot(hz, y, color=colour, lw=1.3)
            ax.set_ylim(0, ymax)
            ax.set_xlim(0, 14)
            ax.grid(axis="y", color="#e8e8e8", lw=0.8)
            ax.set_axisbelow(True)
            ax.set_title(text, loc="left", fontsize=10, color=INK)
            for k in labels.get(name, ()):
                v = y[np.argmin(np.abs(hz - k))]
                ax.annotate(f"{k} kHz: {v:.0f} \u00b5V", (k, v), (6, -4), textcoords="offset points",
                            fontsize=9, color=INK)
        axs[-1, 0].set_xlabel("Frequency (kHz)")
        axs[-1, 0].set_xticks(range(0, 15))
        fig.supylabel("Level at the output (\u00b5V peak)", fontsize=10, color=MUTED)
        fig.suptitle(title, x=0.012, ha="left", fontsize=12, fontweight="bold")
        fig.tight_layout()
        fig.savefig(out / fname, dpi=130, facecolor="white")
        plt.close(fig)
        print("saved", (out / fname).relative_to(TOP))

    panels("problem-spectrum.png", [("before_fx_off", "Old firmware (84c55e0), bypassed, no input", BURST)],
           "A steady line at 1 kHz that should not be there", 34, {"before_fx_off": [1]})
    panels("before-after-spectrum.png", [
        ("before_fx_off", "Before: old firmware (84c55e0)", BURST),
        ("switched_off_fx_off", "Release 1.0.0 with only the spreading switched off", BURST),
        ("after_fx_off", "After: release 1.0.0", SPREAD)],
        "Spreading the work removes the line (bypassed, no input)", 34,
        {"before_fx_off": [1], "switched_off_fx_off": [1]})
    panels("cause-spectrum.png", [
        ("load_off", "No extra work", OTHER),
        ("load_chip", "Memory inside the chip, one burst per block", OTHER),
        ("load_sdram", "External SDRAM, one burst per block", BURST),
        ("load_spread", "External SDRAM, 48 slices per block", SPREAD)],
        "A clean passthrough given artificial work", 115, {"load_sdram": [1, 2, 4]})

    # One block, averaged; only what is below 20 kHz
    fig, ax = plt.subplots(figsize=(9, 3.9))
    t = np.array(block["fraction_of_block"], float)
    for name, text, colour in (("before_fx_off", "Before (84c55e0)", BURST), ("after_fx_off", "After (1.0.0)", SPREAD)):
        f = np.fft.rfft(np.array(block[name + "_uV"], float))
        f[20:] = 0
        y = np.fft.irfft(f, PHASE_BINS)
        ax.plot(np.r_[t, t + 1], np.r_[y, y], color=colour, lw=2, label=text)
    ax.legend(frameon=False, loc="upper right", ncols=2)
    ax.set_ylim(-50, 60)
    ax.set_xlim(0, 2)
    ax.grid(axis="y", color="#e8e8e8", lw=0.8)
    ax.set_xlabel("Time (ms; the same averaged block shown twice, start arbitrary)")
    ax.set_ylabel("Output (\u00b5V)")
    ax.set_title("What repeats in every audio block (20,000 blocks averaged)", loc="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out / "averaged-block.png", dpi=130, facecolor="white")
    plt.close(fig)

    # When the processor works, to scale from the measured averages
    fig, axs = plt.subplots(2, 1, figsize=(9, 3.3), sharex=True)
    b, s = float(info["before_fx_off"]["load"].rstrip("%")) / 100, float(info["after_fx_off"]["load"].rstrip("%")) / 100
    step = 9900 / 480000  # core/main.cpp, kSliceCycles
    for ax, bars, text, colour in (
            (axs[0], [(n, b) for n in range(3)], "Before: one burst per block, repeating at 1 kHz", BURST),
            (axs[1], [(n + i * step, s / 48) for n in range(3) for i in range(48)],
             "After: the same work in 48 slices, repeating at about 48 kHz", SPREAD)):
        ax.broken_barh(bars, (0, 1), facecolors=colour, linewidth=0)
        ax.set_title(text, loc="left", fontsize=10)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.set_xlim(0, 3)
    axs[1].set_xlabel("Time (ms; one audio block is 1 ms). Filled: processor and SDRAM busy")
    fig.tight_layout()
    fig.savefig(out / "burst-vs-spread.svg", facecolor="white", metadata={"Date": None})
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="mode", required=True)
    r = sub.add_parser("record")
    r.add_argument("--name", required=True)
    r.add_argument("--set", default="", help='controls over J7 first, e.g. "fx=off type=hall"')
    r.add_argument("--seconds", type=float, default=20)
    r.add_argument("--settle", type=float, default=3)
    s = sub.add_parser("summarise")
    for q in (r, s):
        q.add_argument("--raw", type=Path, required=True, help="directory for raw records, outside the repository")
    g = sub.add_parser("plot")
    g.add_argument("--stamp", required=True, help="the CSVs' date and time, e.g. 2026-12-28-0745")
    a = p.parse_args()
    {"record": cmd_record, "summarise": cmd_summarise, "plot": cmd_plot}[a.mode](a)


if __name__ == "__main__":
    main()
