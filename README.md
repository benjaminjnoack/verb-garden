<p align="center"><img src="images/verb-garden.svg" alt="Three smiling planters of overgrown herbs in a cosy garden corner: blue-flowered rosemary, green basil and red thyme" width="100%"></p>

# verb-garden

A mono guitar reverb for the Daisy
[Seed3](https://daisy.audio/products/seed3) in the
[Seed3 Pedal dev kit](https://daisy.audio/products/seed3-development-kit-pedal), with
three types on SW1: **hall**, **plate** and **spring**. Its knobs are in the
order of the signal chain, as on
[perennial](https://github.com/benjaminjnoack/perennial) and
[lotus](https://github.com/benjaminjnoack/lotus), and LED2 shows SW1's position
in [daisy-driver](https://github.com/benjaminjnoack/daisy-driver)'s colours. Started from flowerbox a466565 on 2026-12-15.

Chain: tight → pre-delay → hall | plate | spring → tone → mix with dry →
limiter. All three reverbs run all the time on the same input and
SW1 picks which one is heard, with a 20 ms crossfade, so switching type
keeps the tail and doesn't click.

| Type | What it is | Where its memory is |
|------|------------|---------------------|
| Hall | DaisySP's `ReverbSc` (LGPL), an 8-line feedback delay network | SDRAM (386 KB) |
| Plate | Dattorro's figure-of-eight plate (J. Dattorro, "Effect Design, Part 1", JAES 45(9), 1997), `plate.cpp` | SDRAM (145 KB) |
| Spring | A simplified dispersive model after Välimäki, Parker and Abel, "Parametric Spring Reverberation Effect", JAES 58(7/8), 2010: three loops of 40 stretched allpasses, a delay and a 4.4 kHz low-pass, `spring.cpp` | DTCM (39 KB) |

`ReverbSc`, `ATone` and `Tone` are in DaisySP's LGPL part
(`USE_DAISYSP_LGPL = 1`).

## Controls

| Control | Function |
|---------|----------|
| Knob 1 (VR1) | Tight: high-pass into the reverb, 20 Hz (full bass) to 800 Hz. The dry guitar keeps its bass |
| Knob 2 (VR2) | Pre-delay: none fully down, up to 150 ms. Glides when turned |
| Knob 3 (VR3) | Decay: RT60 0.3 s to 10 s, log scale. The spring stops at about 5 s and the plate starts at about 0.6 s (measured at 200 Hz-1 kHz; higher notes die away sooner) |
| Knob 4 (VR4) | Damping: how much sooner the highs die away. Fully down = most, a dark tail; fully up = least. In the spring nothing changes from noon up: it has no more highs to give |
| Knob 5 (VR5) | Tone: low-pass on the reverb, 800 Hz (dark) to 12 kHz (bright) |
| Knob 6 (VR6) | Mix: the volume of the reverb. Fully down = dry. Up to noon the dry guitar stays as loud as in bypass while the reverb comes up; from noon on it fades out. Fully clockwise = reverb only |
| Toggle SW1 (3-position) | Type: hall (lever towards the USB-C ports) / plate (centre) / spring (away from them) |
| Footswitch FSW1 | Each press switches the effect on or off. Bypass cuts the tail |
| Toggle SW3 | Moving it switches the effect on (lever away from the USB-C ports) or to bypass (towards them), whatever FSW1 did before. Its position decides at power-up |
| Toggle SW2 | Local (lever away from the USB-C ports) / remote (towards them) |
| LED1 (red) | Lit while the effect is on |
| LED2 (RGB) | Type: blue hall, green plate, red spring (daisy-driver's colours for the same SW1 positions) |
| Seed3 user LED (on the module) | Remote-control traffic |

There is no level knob: the dry guitar is as loud as in bypass up to noon on
the mix, and the mix sets the volume of the reverb. The output is clean up to
1.0 V peak and limited to 1.5 V, which loud playing into a long decay can
reach.

**Damping or tone?** Tone darkens the whole reverb from its first moment.
Damping starts bright and lets the highs die away sooner, like a room with
curtains. The seconds the decay knob promises hold for the middle
(`damping.h`). Measured with the decay at noon, 2 to 4 kHz dies away in:

| Damping | Hall | Plate | Spring |
|---|---|---|---|
| Fully down | 0.7 s | 1.3 s | 0.5 s |
| Noon | 1.6 s | 1.8 s | 1.2 s |
| Fully up | 1.7 s | 1.8 s | as at noon |

Connections: guitar into IN LEFT (J2); OUT LEFT (J3) and OUT RIGHT (J5)
carry the same signal. 9 V centre-negative supply on the barrel jack.
Seed3's own USB-C only to install the bootloader.

**Where to put it:** in the amp's FX loop, after the preamp, or in front of
the amp. **Not in the loop of a noise suppressor** such as the BOSS NS-2: the
gate mutes the reverb's output but the tail keeps ringing inside the pedal, so
after a quick palm mute the tail of what you played before comes back when the
gate opens for the next note. Put the reverb after the suppressor instead.

**Spread block processing:** the hall, plate and pre-delay are in the SDRAM,
and working on it in one burst per audio block, 1000 times a second, can put a
1 kHz tone into an amp's FX loop, even in bypass. So this pedal uses
flowerbox's spread block processing (`SpreadWork()` in `effect.cpp`): the same
work in 48 slices, evenly over each block, for 1 ms more delay from input to
output. It removed the tone this pedal had. How it was found and fixed:
[flowerbox/docs/fx-loop-tone.md](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/fx-loop-tone.md).

Keep the amp off while powering, restarting or flashing the pedal
([flowerbox/docs/pedal-kit.md](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/pedal-kit.md)).

## Remote control

Over USB serial on the kit's J7, SW2 on remote
([flowerbox/docs/remote-control.md](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/remote-control.md)).

| Command | Effect |
|---------|--------|
| `id`, `mode`, `get`, `stream <hz>`, `cpu`, `help` | As in flowerbox |
| `set <knob> <0..1>` | `tight`, `predelay`, `decay`, `damping`, `tone` or `mix` |
| `set fx on\|off` | Effect on / bypass (FSW1's and SW3's job in local mode) |
| `set type hall\|plate\|spring` | Reverb type (SW1's job in local mode) |

```sh
.venv/bin/python flowerbox/tools/bench/pedal_remote.py get
```

## Download

The latest version, ready to flash:
**[verb-garden releases](https://github.com/benjaminjnoack/verb-garden/releases/latest)** (the file ending in
`-seed3-pedal.bin`). No toolchain needed.

The easiest way to flash it is from its page in the
[Daisy Community Garden](https://bell.daisy.audio/garden), in Chrome or Edge:
it installs the bootloader too, if needed. By hand:

1. **Disconnect or switch off the amp:** flashing and restarting can send
   loud bursts to the output.
2. The Seed3 needs the Daisy Bootloader v6.4 in its "external" version, which
   takes programs over the kit's own USB-C port (J7). If yours is missing:
   [Install it once](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/flashing.md#install-it-once).
3. Connect J7 to the computer. Press and release RESET, then tap BOOT while
   the Seed3's USER LED pulses.
4. With [dfu-util](https://dfu-util.sourceforge.net/):

```sh
dfu-util -a 0 -s 0x90040000:leave -d ,0483:df11 -D verb-garden-v1.1.0-seed3-pedal.bin
```

"File downloaded successfully" is what counts; an error after it is normal.
`id` over the remote control reports the version. What changed in each one:
[CHANGELOG.md](CHANGELOG.md).

## Build and flash

```sh
git clone --recurse-submodules <this repository>   # or, in a clone:
flowerbox/tools/setup.sh   # once: submodules, libDaisy + DaisySP, bench venv
make
make flash                 # over J7, no buttons
make test                  # the same, then the bench tests
```

The pedal runs from SRAM under the Daisy Bootloader. If `make flash` can't
reach it (another firmware, or a crash), press and release RESET, tap BOOT
while the Seed3's USER LED pulses, and run it again. The bootloader adds about 2 s before the pedal starts. To run from
internal flash instead, which **replaces the Daisy Bootloader**, use
`make APP_TYPE=BOOT_NONE` and `make APP_TYPE=BOOT_NONE program-dfu` after
BOOT + RESET on the Seed3's own USB-C.

See [flowerbox/docs/flashing.md](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/flashing.md). To move to a
newer flowerbox: `flowerbox/tools/update.sh`.

`make test` needs the bench setup and SW2 on remote
([flowerbox/docs/testing.md](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/testing.md)) and takes about two
minutes. Besides the tests every pedal shares, it checks each type's
loudness, decay times and character, the pre-delay, damping, mix, the
limiter, tight and tone, that tails survive a type change, the noise
and the CPU load.

## Layout

| Path | What |
|------|------|
| `effect.cpp` | Knob names, the `type` setting, the chain, LED2 in `UpdateUi` |
| `plate.cpp`, `plate.h` | Dattorro plate |
| `spring.cpp`, `spring.h` | Spring model |
| `damping.h` | The damping knob's corner and what it does to the loop gain |
| `delay.h` | Delay line and allpass used by both |
| `Makefile` | `TARGET`, the LGPL flag, the extra sources; includes `flowerbox/pedal.mk` |
| `flowerbox/` | flowerbox, pinned |
| `tests/` | Bench tests of the reverbs, run by `make test` |
| `CHANGELOG.md` | What changed in each version |
| `STATUS.md` | The dated log of what was tried on hardware |
| `bench/` | This pedal's captures and `MANIFEST.md` |
| `images/` | The README banner, `verb-garden.svg`, and a 640×360 crop of it, `verb-garden-640x360.png` |

## To do

Both heard by the user on 2026-12-26 in the amp's FX loop. Not bugs as far as
is known: some combinations of settings may just not be very useful.

- **Look at the noise floor at the longest decay.** With VR3 (decay) fully up,
  and the mix at about noon, it differs a lot between the types: hall is
  the worst, plate raises it a little over effect off, and spring seems to
  lower it. The bench has the same order, reverb only at the longest decay
  and no input: hall 0.30, plate 0.25, spring 0.20 mV rms, against 0.21 in
  bypass (0f5593c, `STATUS.md`).
- **Look at the uneven sound with a long decay and a dark tone.** With VR3
  (decay) high and the tone low, the output, particularly of notes high
  on the fretboard, sounds uneven. Which types do it wasn't noted,
  and nothing has been measured.

## Status

What was tried on hardware and what happened, dated: [STATUS.md](STATUS.md).

## License

MIT: [LICENSE](LICENSE). [flowerbox](https://github.com/benjaminjnoack/flowerbox/blob/main/LICENSE) is MIT too. The
libraries it brings keep their own licenses: libDaisy and DaisySP are MIT,
and libDaisy includes ST and Arm code under their own terms.
The firmware also links `ReverbSc`, `ATone` and `Tone` from DaisySP-LGPL,
which is LGPL-2.1.
