# verb-garden status

The dated log of what was tried on hardware, oldest first: the firmware
commit, what was tried and what happened, with links to the captures in
[bench/](bench/MANIFEST.md).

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
- 2026-12-25 14:20-14:24: **runs from SRAM under the Daisy Bootloader**
  (v6.4 extdfu-2000ms), now flowerbox's default build. To fit the 128 KB
  for variables and stack, the plate and pre-delay moved to SDRAM (952ca41);
  the DSP is unchanged. 979032c (flowerbox 3220b9b): SRAM 112468 B (23% of
  480 KB), DTCM 106024 B (81%, 25 KB left for the stack), SDRAM 570 KB.
  Flashed over J7 without buttons; `id` reports `app=sram`. Standard setup,
  J7 connected:
  - **CPU** 48.9% average (all three types run whatever SW1 says), 57%
    highest peak; 43.0% and 46.6% from internal flash with the plate in SRAM
    (2026-12-15 18:40). Probably the SDRAM's slower access; not split by
    cause.
  - bypass +0.20 dB, THD 0.08% ([plot](bench/2026-12-25-1421-j3-bypass-1khz-150mv-sram.png)).
  - Sweeps with the 2026-12-15 17:50 settings, power average gain: hall
    -2.1 dB ([plot](bench/2026-12-25-1421-j3-hall-wet-sweep-150mv-sram.png)), plate -1.4
    ([plot](bench/2026-12-25-1421-j3-plate-wet-sweep-150mv-sram.png)), spring -1.0
    ([plot](bench/2026-12-25-1422-j3-spring-wet-sweep-150mv-sram.png)); then -1.8, -1.0, -1.0.
    Single points differ by up to 19 dB from then, but a repeat minutes later
    on this build (0.3 s settle, not saved) differed as much (up to 18.5 dB;
    averages -1.8, -1.9, -2.7), so single points of these sweeps are not
    comparable from run to run.
  - No input, tails drained, wet only, decay 1, pre-delay 150 ms: 0.3-0.4 mV
    RMS, as in bypass on 2026-12-15, so no noise from SDRAM
    ([hall](bench/2026-12-25-1422-j3-hall-wet-silence-sram.png), [plate](bench/2026-12-25-1422-j3-plate-wet-silence-sram.png),
    [spring](bench/2026-12-25-1423-j3-spring-wet-silence-sram.png)).
  - **Pre-delay time**, measured for the first time, by the shift of the
    plate's response to a 4 ms, 1 kHz burst against pre-delay off (not
    saved): 0, 74.5 and 149.0 ms at VR5 0, 0.5 and 1 (0, 75 and 150 set).
  Not checked: the controls by hand (SW5 never has been), a cold start, and
  playing a guitar through it. Left on the board.
  [manifest](bench/MANIFEST.md).
- 2026-12-25, by 14:26, by hand (user): on the SRAM build above
  (979032c), the hand checks (knobs, SW1, SW3, SW4 and, for the first time,
  SW5) are done and it starts by itself after a power cycle. Playing a guitar
  through this build was not reported.
