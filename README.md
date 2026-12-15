<p align="center"><img src="images/verb-garden.svg" alt="Three smiling planters of overgrown herbs in a cosy garden corner: blue-flowered rosemary, green basil and red thyme" width="100%"></p>

# verb-garden

A mono guitar reverb for the Daisy Seed3 in the Seed3 Pedal dev kit, with
three types on SW1: **hall**, **plate** and **spring**. Its controls follow
[daisy-driver](https://github.com/benjaminjnoack/daisy-driver)'s: the same
trim, mix, tight and tone, and LED2 shows SW1's position in the same
colours. Started from flowerbox a466565 on 2026-12-15.

Chain: tight → pre-delay → hall | plate | spring → tone → mix with dry →
trim. All three reverbs run all the time on the same input and SW1 picks
which one is heard, with a 20 ms crossfade, so switching type keeps the
tail and doesn't click.

| Type | What it is | Where its memory is |
|------|------------|---------------------|
| Hall | DaisySP's `ReverbSc` (LGPL), an 8-line feedback delay network | SDRAM (386 KB) |
| Plate | Dattorro's figure-of-eight plate (J. Dattorro, "Effect Design, Part 1", JAES 45(9), 1997), `plate.cpp` | SRAM (145 KB) |
| Spring | A simplified dispersive model after Välimäki, Parker and Abel, "Parametric Spring Reverberation Effect", JAES 58(7/8), 2010: two loops of 50 stretched allpasses, a delay and a 4.4 kHz low-pass, `spring.cpp` | DTCM (18 KB) |

`ReverbSc`, `ATone` and `Tone` are in DaisySP's LGPL part
(`USE_DAISYSP_LGPL = 1`).

## Controls

| Control | Function |
|---------|----------|
| Knob 1 (VR1) | Level trim while the effect is on: -12 dB to +12 dB. Only while the trim is on (SW4); otherwise 0 dB. As daisy-driver |
| Button SW4 | Trim on/off: off after reset (0 dB, VR1 ignored); each press toggles. Set VR1 near noon before turning it on |
| Knob 2 (VR2) | Mix: fully down = dry, fully clockwise = reverb only. Equal-power (the tail isn't in phase with the dry signal, so daisy-driver's linear mix would dip in the middle) |
| Knob 3 (VR3) | Decay: RT60 0.3 s to 10 s, log scale. The spring stops at about 2.5 s and the hall at about 6 s (simulated) |
| Knob 4 (VR4) | Tight: high-pass into the reverb, 20 Hz (full bass) to 800 Hz. As daisy-driver |
| Knob 5 (VR5) | Pre-delay: 0 to 150 ms, glides when turned. Only while pre-delay is on (SW5); otherwise none |
| Button SW5 | Pre-delay on/off: off after reset (no pre-delay, VR5 ignored); each press toggles. Glides either way, so no click |
| Knob 6 (VR6) | Tone: low-pass on the reverb, 800 Hz (dark) to 12 kHz (bright). As daisy-driver |
| Toggle SW1 (3-position) | Type: hall (lever towards the USB-C ports) / plate (centre) / spring (away from them) |
| Toggle SW3 | Effect on (lever away from the USB-C ports) / bypass. Bypass cuts the tail |
| Toggle SW2 | Local (lever away from the USB-C ports) / remote (towards them) |
| LED1 (red) | Lit while the effect is on |
| LED2 (RGB) | Type: blue hall, green plate, red spring (daisy-driver's colours for the same SW1 positions) |
| Seed3 user LED (on the module) | Remote-control traffic |

Connections: guitar into IN LEFT (J2); OUT LEFT (J3) and OUT RIGHT (J5)
carry the same signal. 9 V centre-negative supply on the barrel jack.
Seed3's own USB-C for flashing only.

## Remote control

Over USB serial on the kit's J7, SW2 on remote
([flowerbox/docs/remote-control.md](flowerbox/docs/remote-control.md)).

| Command | Effect |
|---------|--------|
| `id`, `mode`, `get`, `stream <hz>`, `cpu`, `help` | As in flowerbox |
| `set <knob> <0..1>` | `level`, `mix`, `decay`, `tight`, `predelay` or `tone` |
| `set fx on\|off` | Effect on / bypass (SW3's job in local mode) |
| `set type hall\|plate\|spring` | Reverb type (SW1's job in local mode) |
| `set trim on\|off` | Trim on (VR1 / `level` applies) or off (SW4's job in local mode) |
| `set pre on\|off` | Pre-delay on (VR5 / `predelay` applies) or off (SW5's job in local mode) |

```sh
.venv/bin/python flowerbox/tools/bench/pedal_remote.py get
```

## Build and flash

```sh
git clone --recurse-submodules <this repository>   # or, in a clone:
flowerbox/tools/setup.sh   # once: submodules, libDaisy + DaisySP, bench venv
make
make program-dfu           # after BOOT + RESET, on the Seed3's own USB-C; then RESET
```

See [flowerbox/docs/flashing.md](flowerbox/docs/flashing.md). To move to a
newer flowerbox: `flowerbox/tools/update.sh`.

## Layout

| Path | What |
|------|------|
| `effect.cpp` | Knob names, the `type`, `trim` and `pre` settings, the chain, LED2 in `UpdateUi` |
| `plate.cpp`, `plate.h` | Dattorro plate |
| `spring.cpp`, `spring.h` | Spring model |
| `delay.h` | Delay line and allpass used by both |
| `Makefile` | `TARGET`, the LGPL flag, the extra sources; includes `flowerbox/pedal.mk` |
| `flowerbox/` | flowerbox, pinned |
| `bench/` | This pedal's captures and `MANIFEST.md` |
| `images/` | The README banner, `verb-garden.svg`, and the script that draws it (`python3 images/verb_garden_banner.py images/verb-garden.svg`) |

## Status

- 2026-12-15: started from flowerbox a466565 (passthrough).
- 2026-12-15: hall (ReverbSc in SDRAM), plate (Dattorro) and spring
  (dispersive allpass loops) on SW1, with daisy-driver's trim, mix, tight
  and tone, plus decay and pre-delay (4c58d75). Builds; FLASH 111968 B
  (85%). Decay times and output levels checked only in a host simulation
  (commit messages d7e2f76, 36456d0, 4c58d75). Not yet flashed: the first
  use of the kit's SDRAM, and the CPU cost of running all three types
  (`cpu`) is not known.
- 2026-12-15 17:29, first run on hardware: a425d05 (FLASH 111960 B)
  flashed over ROM DFU (usual `Error 74`), RESET (user), SW2 on remote.
  Over J7: `id` reports `verb-garden a425d05`; `help` lists
  `set type hall|plate|spring` and `set trim off|on`; `set type`, `trim`,
  `fx` and all six knobs work, and a bad type or an unknown name gets
  `err`. **CPU** (`cpu`, all three types running, no input and with a
  1 kHz tone): average 37.6% of the block (about 180000 cycles, of which
  the effect about 178600), peak 43-44%. Not split per type.
- 2026-12-15 17:30, wet only (mix=1), 1 kHz 150 mV into J2, decay 0.5,
  tight 20 Hz, tone 12 kHz, all set over J7: hall -3.3 dB, plate
  -3.2 dB, both THD 0.1%; **spring +11.3 dB** (566 mV peak from 150 mV):
  a steady tone near a resonance of the spring's two feedback loops gets
  far more gain than the noise the levels were matched with, so a hard
  attack could clip. Needs tuning.
  [hall](bench/2026-12-15-1730-j3-hall-wet-1khz-150mv.png),
  [plate](bench/2026-12-15-1730-j3-plate-wet-1khz-150mv.png),
  [spring](bench/2026-12-15-1730-j3-spring-wet-1khz-150mv.png)
  ([manifest](bench/MANIFEST.md)).
- 2026-12-15 17:31, **SDRAM works**: with no input and the hall's tail
  drained, the hall wet at decay 1 reads 0.4 mV RMS at J3, against
  0.3 mV in bypass and 0.3 mV for the plate wet; no noise from
  uninitialised SDRAM.
  [hall](bench/2026-12-15-1731-j3-hall-wet-silence-drained.png),
  [bypass](bench/2026-12-15-1730-j3-bypass-silence.png),
  [plate](bench/2026-12-15-1730-j3-plate-wet-silence.png). The first
  hall attempt at 17:30 caught the hall still ringing at 1 kHz from the
  tone captures (all types run all the time).
  Not yet played by ear; SW1's lever direction for hall not yet recorded.
- 2026-12-15 17:49, spring retuned (aa06967, FLASH 112320 B): flashed
  over ROM DFU, RESET (user); `id` reports `verb-garden aa06967`. **CPU**
  43.2% average, 47.4% peak (was 37.6 / 44 with the two-loop spring).
  Single 1 kHz tone, wet only, decay 0.5: hall -10.8, plate -6.8, spring
  -1.4 dB. A single tone lands on a random point of a reverb's
  response, and the hall read -3.3 dB at 17:30 with unchanged code, so
  these say little about level; the sweeps below do.
  [hall](bench/2026-12-15-1749-j3-hall-wet-1khz-150mv.png),
  [plate](bench/2026-12-15-1749-j3-plate-wet-1khz-150mv.png),
  [spring](bench/2026-12-15-1749-j3-spring-wet-1khz-150mv.png).
- 2026-12-15 17:50, stepped-sine sweeps (30 points, 100 Hz-4 kHz,
  150 mV, wet only, decay 0.5, tight 20 Hz, tone 12 kHz). Power average
  / maximum / median gain: hall -1.8 / +3.6 / -2.8 dB, plate -1.0 / +5.4
  / -1.6, spring -1.0 / +7.3 / -4.0. The three levels now agree within
  0.8 dB, as simulated (-1.3 each), and the spring's worst resonance is
  +7.3 dB instead of +11.3 at one frequency.
  [hall](bench/2026-12-15-1750-j3-hall-wet-sweep-150mv.png),
  [plate](bench/2026-12-15-1750-j3-plate-wet-sweep-150mv.png),
  [spring](bench/2026-12-15-1750-j3-spring-wet-sweep-150mv.png)
  ([manifest](bench/MANIFEST.md)). Not yet played by ear.
- 2026-12-15 18:40, pre-delay behind SW5 (a368240, FLASH 112348 B):
  flashed over ROM DFU, RESET (user). Over J7: `id` reports
  `verb-garden a368240`; `help` lists `set pre off|on`; `get` shows
  `pre=off` after reset in both the effective and physical parts;
  `set pre on|off` works and a bad value gets `err`. CPU 43.0% average,
  46.6% peak. Not yet checked: a physical SW5 press, and the pre-delay
  time itself (not measured).
- 2026-12-15 (user): SW1 lever towards the USB-C ports gives LED2 blue
  (hall), centre green (plate), away from them red (spring), on a368240.
  So libDaisy's `POS_LEFT` is the lever towards the USB-C ports; recorded
  in flowerbox a3e6e7c.
