# Bench captures

Screenshots and instrument files from measurements of this pedal, one row
per file. Every capture is committed here with its row; see the policy in
[flowerbox/CLAUDE.md](../flowerbox/CLAUDE.md#bench-captures) and
[flowerbox/docs/bench.md](../flowerbox/docs/bench.md).

**File names:** `YYYY-MM-DD-HHMM-<what>-<condition>.<ext>`, using the time
the instrument shows on the capture (or the file time when there is none),
e.g. `2026-12-13-0920-j3-bypass-1khz-150mv-docked.png`.

**Each row says:** the firmware commit; the instrument and its settings;
what is connected where (probe tips and grounds, jumpers, ×1/×10); the
kit's and the laptop's power and USB state; the signal applied; what the
capture shows; and the user's or our reading of it, saying which. Mark
anything not recorded at the time as such.

`flowerbox/tools/bench/scope.py` appends its rows under "Script captures
(scope.py)" below. Add a hand-written section (date, common setup, then a
table) for screenshots and other instrument files.

## Script captures (scope.py)

Rows appended by the script. "Setup" refers to the standard setup in
docs/bench.md unless it says otherwise; the
firmware column is the repo HEAD at capture time, not a check of what
was flashed, unless it says "reported over J7". Add knob positions
and readings to "Note".

| File | Firmware | Mode / signal | Capture | Results | Setup | Note |
|------|----------|---------------|---------|---------|-------|------|
| `2026-12-15-1730-j3-hall-wet-1khz-150mv.csv`<br>`2026-12-15-1730-j3-hall-wet-1khz-150mv.png` | flashed: verb-garden a425d05 built Dec 15 2026 17:28:18 (reported over J7) | capture; W1 sine 1001.0 Hz 150 mV pk | 8192 samples at 100000 Hz, range 5 V, DC, avg filter | DC +4.3 mV, pk +106/-107 mV, gain -3.28 dB, THD 0.12%, H2 -62 H3 -68 H4 -68 dBc | standard (docs/bench.md) | verb-garden a425d05, type=hall wet only (mix=1), decay=0.5 (RT60 1.7 s), predelay=0, tight=0 (20 Hz), tone=1 (12 kHz), trim off, all set over J7 Pedal state t=68378 mode=remote fx=on type=hall trim=off level=0.499 mix=1.000 decay=0.500 tight=0.000 predelay=0.000 tone=1.000 \| phys fx=off type=plate trim=off knobs=0.499,0.784,1.000,0.237,0.490,0.842 cpu block=181887 avg=180460 max=207974 fx=178865 period=479642 load=37.624% peak=43.360% |
| `2026-12-15-1730-j3-plate-wet-1khz-150mv.csv`<br>`2026-12-15-1730-j3-plate-wet-1khz-150mv.png` | flashed: verb-garden a425d05 built Dec 15 2026 17:28:18 (reported over J7) | capture; W1 sine 1001.0 Hz 150 mV pk | 8192 samples at 100000 Hz, range 5 V, DC, avg filter | DC +4.0 mV, pk +183/-182 mV, gain -3.15 dB, THD 0.11%, H2 -64 H3 -68 H4 -71 dBc | standard (docs/bench.md) | verb-garden a425d05, type=plate wet only (mix=1), decay=0.5 (RT60 1.7 s), predelay=0, tight=0 (20 Hz), tone=1 (12 kHz), trim off, all set over J7 Pedal state t=72132 mode=remote fx=on type=plate trim=off level=0.499 mix=1.000 decay=0.500 tight=0.000 predelay=0.000 tone=1.000 \| phys fx=off type=plate trim=off knobs=0.499,0.784,1.000,0.237,0.490,0.842 cpu block=178475 avg=179756 max=207974 fx=178159 period=479566 load=37.483% peak=43.367% |
| `2026-12-15-1730-j3-spring-wet-1khz-150mv.csv`<br>`2026-12-15-1730-j3-spring-wet-1khz-150mv.png` | flashed: verb-garden a425d05 built Dec 15 2026 17:28:18 (reported over J7) | capture; W1 sine 1001.0 Hz 150 mV pk | 8192 samples at 100000 Hz, range 5 V, DC, avg filter | DC +4.0 mV, pk +566/-567 mV, gain +11.34 dB, THD 0.03%, H2 -77 H3 -73 H4 -83 dBc | standard (docs/bench.md) | verb-garden a425d05, type=spring wet only (mix=1), decay=0.5 (RT60 1.7 s), predelay=0, tight=0 (20 Hz), tone=1 (12 kHz), trim off, all set over J7 Pedal state t=75992 mode=remote fx=on type=spring trim=off level=0.499 mix=1.000 decay=0.500 tight=0.000 predelay=0.000 tone=1.000 \| phys fx=off type=plate trim=off knobs=0.499,0.784,1.000,0.237,0.490,0.842 cpu block=180819 avg=179748 max=207974 fx=178158 period=479832 load=37.461% peak=43.343% |
| `2026-12-15-1730-j3-hall-wet-silence.csv`<br>`2026-12-15-1730-j3-hall-wet-silence.png` | flashed: verb-garden a425d05 built Dec 15 2026 17:28:18 (reported over J7) | capture; W1 off | 8192 samples at 100000 Hz, range 5 V, DC, avg filter | DC +4.0 mV, pk +16/-16 mV | standard (docs/bench.md) | verb-garden a425d05, W1 off, type=hall wet only (mix=1), decay=1 (longest), tone=1: noise floor of the hall with no input, to check SDRAM contents don't leak out as noise Pedal state t=79294 mode=remote fx=on type=hall trim=off level=0.499 mix=1.000 decay=1.000 tight=0.000 predelay=0.000 tone=1.000 \| phys fx=off type=plate trim=off knobs=0.499,0.784,1.000,0.237,0.490,0.842 cpu block=179963 avg=180221 max=207974 fx=178626 period=479840 load=37.559% peak=43.342% **Read afterwards:** not silence: the hall still ringing at 1001 Hz from the earlier captures (all three types run all the time; decay 1 kept it going). Repeated as 1731 j3-hall-wet-silence-drained. |
| `2026-12-15-1730-j3-bypass-silence.csv`<br>`2026-12-15-1730-j3-bypass-silence.png` | flashed: verb-garden a425d05 built Dec 15 2026 17:28:18 (reported over J7) | capture; W1 off | 8192 samples at 100000 Hz, range 5 V, DC, avg filter | DC +4.2 mV, pk +1/-1 mV | standard (docs/bench.md) | verb-garden a425d05, W1 off, fx=off (bypass): reference noise floor for j3-hall-wet-silence Pedal state t=89841 mode=remote fx=off type=hall trim=off level=0.499 mix=1.000 decay=1.000 tight=0.000 predelay=0.000 tone=1.000 \| phys fx=off type=plate trim=off knobs=0.499,0.784,1.000,0.237,0.490,0.842 cpu block=179650 avg=180135 max=207974 fx=178541 period=479734 load=37.549% peak=43.352% |
| `2026-12-15-1730-j3-plate-wet-silence.csv`<br>`2026-12-15-1730-j3-plate-wet-silence.png` | flashed: verb-garden a425d05 built Dec 15 2026 17:28:18 (reported over J7) | capture; W1 off | 8192 samples at 100000 Hz, range 5 V, DC, avg filter | DC +4.1 mV, pk +1/-1 mV | standard (docs/bench.md) | verb-garden a425d05, W1 off, type=plate wet only (mix=1), decay=1, tone=1 Pedal state t=93112 mode=remote fx=on type=plate trim=off level=0.499 mix=1.000 decay=1.000 tight=0.000 predelay=0.000 tone=1.000 \| phys fx=off type=plate trim=off knobs=0.499,0.784,1.000,0.237,0.490,0.842 cpu block=180319 avg=180074 max=207974 fx=178478 period=479734 load=37.536% peak=43.352% |
| `2026-12-15-1731-j3-hall-wet-silence-drained.csv`<br>`2026-12-15-1731-j3-hall-wet-silence-drained.png` | flashed: verb-garden a425d05 built Dec 15 2026 17:28:18 (reported over J7) | capture; W1 off | 8192 samples at 100000 Hz, range 5 V, DC, avg filter | DC +4.5 mV, pk +1/-1 mV | standard (docs/bench.md) | verb-garden a425d05, W1 off, type=hall wet only (mix=1), tone=1. Repeat of 1730 j3-hall-wet-silence, which caught the hall still ringing at 1 kHz from the previous captures (all types run all the time): decay set to 0 for 10 s to drain the tail, then decay=1 for the capture. Checks that SDRAM contents don't come out as noise Pedal state t=117946 mode=remote fx=on type=hall trim=off level=0.499 mix=1.000 decay=1.000 tight=0.000 predelay=0.000 tone=1.000 \| phys fx=off type=plate trim=off knobs=0.499,0.784,1.000,0.237,0.490,0.842 cpu block=179491 avg=179867 max=207974 fx=178272 period=479854 load=37.484% peak=43.341% |
