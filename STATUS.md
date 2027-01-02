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
  use of the
  [kit](https://daisy.audio/products/seed3-development-kit-pedal)'s SDRAM, and the CPU cost of running all three types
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
- 2026-12-25 18:41-19:23: **bench tests added: `make test`** (`tests/`,
  flowerbox 137f320). The effect is unchanged since 979032c. Standard setup,
  J7 connected, all set over J7, no buttons. c8e4f2b: 45 passed in 109 s
  after a 3.9 s flash. Measured with noise over whole bands, because single
  tones don't repeat (14:20 above):
  - **Decay times, measured on hardware for the first time**, RT60 at
    200 Hz-1 kHz with VR3 at 0, 0.5 and 1 (0.3, 1.73 and 10 s asked for):
    hall 0.32, 1.71, 9.7 s; plate 0.62, 1.88, 10.1; spring 0.33, 1.99, 5.2.
    Runs differ by up to 10%. The README's earlier limits (hall about 6 s,
    spring about 2.5 s) came from a simulation; corrected there.
  - Loudness against bypass, 100 Hz-4 kHz, half decay: hall -1.3, plate -1.2,
    spring -1.2 dB (-1.3 designed). The hall's moves by several tenths of a
    dB from run to run, because its delays wander at random.
  - Pre-delay -0.1, 74.9 and 150.0 ms at VR5 0, 0.5 and 1. Tone and tight
    within 0.25 dB of their design. Wet only, no input, decay 1: 0.21-0.28 mV
    rms, bypass 0.22. A tail goes on after a type change and stops in bypass.
  - Load 48.8%, highest peak 60.4% (57% at 14:20).
  - **The tests can fail:** builds with a linear mix, pre-delay only to
    140 ms, the hall's decay set for the wrong loop length, tone only to
    6 kHz, the spring 2.3 dB louder, and hall and plate swapped each failed
    the tests meant to catch them (not committed).
  - One of five repeat runs failed from its 22nd test on: the computer went
    to sleep in the middle of it (18:55-19:09, kernel log), which cut off the
    [AD2](https://digilent.com/shop/analog-discovery-2-100ms-s-usb-oscilloscope-logic-analyzer-and-variable-power-supply/). Another failed on the hall's loudness, which was then averaged over
    one second; it is now three, with limits centred on the measurements.
  Not checked: clicks when switching type or turning the pre-delay, the
  controls by hand, the LEDs, a cold start, and playing a guitar. Left on the
  board: c8e4f2b.
  [`bench/2026-12-25-1923-test-results.csv`](bench/2026-12-25-1923-test-results.csv),
  [manifest](bench/MANIFEST.md).
- 2026-12-25: moved to flowerbox 77d63be (a25f6df), which changes only
  documentation and one comment in `core/`. Builds; not flashed.
- 2026-12-26: **VR1 is the level; the trim on SW4 is removed**, as on
  daisy-driver (its c99536a) and oshibana (its 1529b15). Silent fully down,
  0 dB at noon, +12 dB fully up, always active, so also as soon as the pedal
  starts. SW4 does nothing and `set trim` is gone. New limiter with
  oshibana's values: straight up to 1.0 V peak at J3, never above 1.5 V.
  Builds: SRAM 112532 B (23%), DTCM 106024 B (81%). **Simulated only, not
  flashed or measured** (`effect.cpp` on the computer, scripts not kept):
  - 972 combinations of type, settings, signal and level, up to a full-scale
    input: level at noon gives exactly the old output wherever that is below
    1.0 V; never above 1.500 V; zero with the level fully down. The old one,
    trim off, reached 5.83 V, beyond the converter's full scale (2.94 V).
  - **Loud, steady input into a long decay reaches the limiter at noon:** the
    bench tests' noise at 0.5 V peak, decay 1, comes to 1.46 V in the hall
    (limited) and 1.1 V in the plate and spring. At decay 0.5 and below it
    stays under 0.7 V. So the decay test at 1 now runs with the level at 0.35.
- 2026-12-26 15:22-15:26, **84c55e0 flashed over J7 and measured**, standard
  setup, no amp: **48 passed**
  ([results](bench/2026-12-26-1524-test-results.csv),
  [manifest](bench/MANIFEST.md)).
  - Level at 0.25, noon and full up, dry: -12.06, 0.00 and +12.03 dB against
    bypass. THD 0.06% full up at 0.6 V. Fully down: under 0.5 mV rms, dry
    and reverb.
  - Limiter, 1.3 V in, dry, level full up: 1.56 V peak, 1.43 V rms (the leads
    add 0.2 dB).
  - Loudness, decay times, pre-delay, filters and noise are still within
    their limits. Load 48.9%, highest peak 61%.
  - The first flash worked, but `make test` stopped: J7 came up with wrong
    USB names (manufacturer "Daisy Seed External", product garbled), so the
    tools, which find the port by name, didn't see it. The firmware answered
    normally on `/dev/ttyACM0`. A second flash, started with
    `pedal_remote.py --port /dev/ttyACM0 bootloader`, came up right. The
    kernel log has the same once before, 2026-12-16 20:12. Cause not known.
  Not checked: the limiter with reverb, the controls by hand, a guitar, the
  amp, the output during a flash or power on and off. Left on the board:
  84c55e0.
- 2026-12-26, by 17:46, played with a guitar (user; build not stated, last
  flashed was 84c55e0):
  - **Don't use it in the loop of a noise suppressor** (BOSS NS-2). When the
    guitar cuts in and out quickly, as with a quick palm mute, the reverb of
    what was played before resumes as the gate opens for the next note: "It
    just sounds weird". Expected from the chain, not measured: the gate mutes
    the pedal's output, but the tail goes on inside it. No firmware change;
    the README now says where to put the pedal.
  - Outside the suppressor's loop it works as it should, also in the amp's
    FX loop.
  - **The tone in the amp's FX loop is still there** (first heard 2026-12-15,
    flowerbox's README, "Find the cause of the tone"). Not measured.
  Settings, reverb type and power supply not recorded.
- 2026-12-26 19:19-19:31: **a fix for the FX-loop tone, on the bench only so
  far.** flowerbox traced such a tone to bursts of SDRAM work, one per audio
  block (`flowerbox/docs/fx-loop-tone.md`). 0f5593c (branch `spread-work`)
  runs the reverbs one sample at a time, evenly over the block. The DSP is
  unchanged; the delay from input to output is 1 ms longer (by design, not
  measured). Standard setup, J7 connected, no amp.
  - `make test`: 48 passed. Load 49.4%, as before, highest peak 64%. No late
    blocks, also with knobs set over J7 without a pause.
  - 1 kHz at J3, W1 off, 5 s records (not saved): 4 to 8 µV peak in bypass and
    with the effect on, which is the noise. 84c55e0 had about 30 µV in bypass
    at 17:55 the same day (a coarser measurement).
  - Output: no input, hall, level, mix and decay full up: 2.9 mV peak. 150 mV
    in, level and mix at 0.5: 176 mV peak. 700 mV in, dry, level full up:
    1.56 V peak, the limiter's level, as before.
  - Tried first: 2-sample audio blocks (5550073, branch `small-blocks`). 8
    tests failed, with 8% THD: there wasn't time for them.
  **Not checked: the amp's FX loop**, a guitar, the controls by hand, power
  on and off. Left on the board: this build's firmware.
  [tests](bench/2026-12-26-1929-test-results.csv),
  [bypass, no input](bench/2026-12-26-1930-j3-spread-bypass-no-input.png),
  [hall, loudest, no input](bench/2026-12-26-1930-j3-spread-hall-loudest-no-input.png),
  [level and mix at noon](bench/2026-12-26-1930-j3-spread-noon-1khz-150mv.png),
  [level full up, 700 mV](bench/2026-12-26-1930-j3-spread-level-full-1khz-700mv.png),
  [2-sample tests, failed](bench/2026-12-26-1921-test-results.csv),
  [manifest](bench/MANIFEST.md).
- 2026-12-26, by 20:26, user, in the amp's FX loop (build not stated; last
  flashed was f0a4593, whose firmware source is 0f5593c's): **the tone is
  gone.** "It works wonderfully", played for a long time. That confirms the
  cause: the reverbs' SDRAM work in one burst per audio block. Powered as
  always in the guitar rig (`flowerbox/docs/bench.md`, "Guitar rig"); amp
  settings not recorded. Two other things noticed, neither necessarily a bug,
  now in the README's to-do:
  - With VR3 (decay) fully up, level at noon and mix at noon or a little less,
    the noise floor depends on the type: hall the worst, plate somewhat above
    effect off, spring seemingly below it.
  - With VR3 high and VR6 (tone) low the output sounds uneven.
- 2026-12-27 08:00: **moved to flowerbox v0.1.0**, 07cde50, flashed over J7.
  The effect is 0f5593c's, unchanged. Standard setup, no amp. `make test`:
  48 passed, load 49.5%, no late blocks
  ([results](bench/2026-12-27-0802-test-results.csv),
  [manifest](bench/MANIFEST.md)). Not played on this build.
- 2026-12-27, by 08:07: **1.0.0 released** (flowerbox v0.1.0). The `.bin` from
  GitHub, flashed over J7: `id` reports `v1.0.0`, 48 passed
  (`make release-check`, results not saved). Standard setup, no amp. Not
  played. Left on the board.
- 2026-12-27, by 08:43: **1.0.0 flashed from the Community Garden** with its
  flasher in Chrome, over J7, in place of daisy-driver 1.0.0 (user). `id`:
  `v1.0.0`, the release's build time. Standard setup, no amp. `make
  test-only`: **46 passed, 1 failed**, 1 skipped (the start-up test), load
  49.7%, no late blocks ([results](bench/2026-12-27-0845-test-results.csv),
  [manifest](bench/MANIFEST.md)).
  - The failure was `test_tail`: 0.624 mV rms in bypass just after cutting a
    ringing tail, limit 0.6 (0.22 to 0.28 in the five saved runs before).
    **Not the reverb leaking through, and not the flashing:** the excess is
    below 40 Hz and gone 0.25 s after the switch, back to bypass's usual 0.23
    to 0.27 mV, while the tail lasts 10 s (six repeats, not saved).
    Probably the output settling after the signal is cut mid-wave; the size
    changes from one cut to the next.
  - The test measured 0.05 s after the switch. It now waits 0.3 s; the limit
    is the same. Eight runs passed. Left on the board: 1.0.0.
- 2026-12-28 07:38-07:46: **the FX-loop tone measured before and after, for
  [the write-up](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/fx-loop-tone.md)**
  (moved to flowerbox on 2026-12-30). Standard setup as left on the
  bench (cables checked only by the bypass gain, +0.20 dB), J7 connected, no
  amp. 20 s records, W1 off, hall, knobs at 0.5. The line at 1 kHz, V peak:
  - 84c55e0 (before the fix): 27.2 µV in bypass, 21.6 with the effect on;
    25.5 in bypass when flashed again at the end.
  - v1.0.0 built from its tag: 1.0 and 1.9 µV, against noise of up to 1.9.
    `make test-only ANY=1`: 47 passed, 1 skipped (results not saved).
  - v1.0.0 with `SpreadWork()` returning false: 25.1 and 22.5 µV.
  - flowerbox's SW1 load build, rebuilt from its patch, VR1 0.5: SDRAM bursts
    100.5 µV, chip memory 2.7, spread 0.5, effect off 1.2. On 2026-12-26 it
    read 36 for SDRAM and 21 for chip memory. Why they differ is not known.
  - Also a line near 3.03 kHz in every build, about 10 µV, not a multiple of
    the block rate. Source not known.
  Not played. Left on the board: lotus 1.0.0, GitHub's `.bin`, as it was found.
  [summary](bench/2026-12-28-0745-j3-tone-summary.csv),
  [manifest](bench/MANIFEST.md).
- 2026-12-30 13:41-14:01: **FSW1 switches the effect, besides SW3**
  (40261bd, flowerbox v0.1.0-10-gb1b6267, flashed over J7). Standard setup, no amp.
  `make test`: 48 passed, load 49.5%, no late blocks; results not saved. By hand in
  local mode (user, by 14:01): each press of FSW1 switches LED1. Not
  checked: a guitar, an amp, how switching sounds.
- 2026-12-31 19:27, released 19:47: **1.1.0 released**. The `.bin` GitHub Actions
  built, downloaded (checksums OK) and flashed over J7 (`make release-check`):
  `id` reports `v1.1.0`, 48 passed, load 49.6%; results not
  saved. Standard setup, no amp. Not checked: a guitar, an amp, the controls by
  hand, flashing it from the Community Garden. Left on the board: lotus 2.0.0.
- 2027-01-01 20:19-20:27: **knobs in signal-chain order, damping instead of
  level, pre-delay without its switch, and the mix as the reverb's volume**
  (b0ddf77, flashed over J7; the last run on the next commit, which adds only
  captures). Standard setup, no amp.
  - `make test`: 51 passed, load 50.4%, peak 57%, no late blocks
    ([results](bench/2027-01-01-2027-test-results.csv), [manifest](bench/MANIFEST.md)).
  - **Damping**, decay at noon, RT60 at 2-4 kHz with the knob at 0, 0.5 and 1:
    hall 0.73, 1.57, 1.63 s; plate 1.23, 1.82, 1.87; spring 0.49, 1.29, 1.28.
    At 200 Hz-1 kHz with the knob down 1.74, 1.85, 2.07. **The upper half does
    little**; the user was asked whether 1.1.0's sound should move from noon to
    fully up.
  - Simulated (`effect.cpp` on the computer, scripts not kept): at noon the decay
    times, loudness and peaks of all three types are 1.1.0's. Damping down at the
    longest decay, 100-200 Hz rings for 14 s in hall and plate. 20 s of loud noise
    or a held tone at the longest decay, at any damping, never passed 1.5 V and
    died away; a held 220 Hz of 150 mV in the hall came to 1.45 V.
  - **Peak output at J3**, mix at noon, tone full up, 1 kHz, 150 mV in. Other
    notes land elsewhere on the reverb's response and can be louder:

    | State | Hall | Plate | Spring |
    |---|---|---|---|
    | [Bypass](bench/2027-01-01-2023-j3-bypass-150mv.png) | 0.154 V | | |
    | All at noon, no pre-delay | [0.17](bench/2027-01-01-2023-j3-hall-noon-150mv.png) | [0.34](bench/2027-01-01-2023-j3-plate-noon-150mv.png) | [0.49](bench/2027-01-01-2023-j3-spring-noon-150mv.png) |
    | Decay and damping full up | [0.67](bench/2027-01-01-2023-j3-hall-longest-bright-150mv.png) | [0.19](bench/2027-01-01-2023-j3-plate-longest-bright-150mv.png) | [0.35](bench/2027-01-01-2023-j3-spring-longest-bright-150mv.png) |

  - **Noise without input**, mV rms, hall, plate, spring
    ([results](bench/2027-01-01-2024-noise-no-input.csv)): bypass and mix down
    0.21. Mix at noon: 0.24, 0.24, 0.24 with the decay at noon; 0.34, 0.30, 0.26
    at the longest.
  - **The tests can fail:** a build with the old equal-power mix, damping fixed
    at noon, pre-delay only to 140 ms and the limiter at 2.2 V failed all eight
    new or changed tests (not committed).
  - `rt60()` first read damped highs as 1.4 to 1.7 s: the thump of stopping W1
    outlasted them, and the sample rate was too low. It now filters to the band.
  Not checked: a guitar, an amp, the controls by hand, clicks when turning
  damping, pre-delay or mix. Left on the board: this, effect off.
- 2027-01-01, by 20:47, user, having played 9511ce6's firmware (b0ddf77's source;
  where and with what settings not stated): **damping "doesn't really do much past
  noon".**
- 2027-01-01 20:47-20:51: **damping uses the whole knob, 1.1.0's sound fully up**
  (5618c33, flashed over J7). Standard setup, no amp. `make test`: 51 passed,
  no late blocks ([results](bench/2027-01-01-2051-test-results.csv), [manifest](bench/MANIFEST.md)).
  Decay at noon, RT60 at 2-4 kHz with the knob at 0, 0.5 and 1, three runs: hall
  0.7, 1.2, 1.5 to 1.6 s; plate 1.2 to 1.3, 1.6, 1.8; spring 0.5, 1.1, 1.3. A setting
  below noon on b0ddf77 is now at twice that on the knob. Simulated, the knob
  fully up gives 1.1.0's decay times and levels. Not checked: a guitar, an amp on
  this build. Left on the board: this, effect off.
- 2027-01-02, by 08:11, user: asked for the release of 5618c33's firmware. Whether
  and how it was played after the damping change was not stated.
- 2027-01-02, released 08:18: **2.0.0 released** (flowerbox v0.2.0). The `.bin` GitHub
  Actions built, downloaded (checksums OK) and flashed over J7 (`make
  release-check`): `id` reports `v2.0.0`, 51 passed, load 50.575%, no late blocks;
  results not saved. Standard setup, no amp. Not checked: this `.bin` with a
  guitar or an amp, flashing it from the Community Garden. Left on the board:
  2.0.0.
