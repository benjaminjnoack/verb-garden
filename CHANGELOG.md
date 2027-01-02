# Changelog

What changed in each version, newest first, in the format of
[Keep a Changelog](https://keepachangelog.com/). Each section becomes that
version's release notes: write it for people who play the pedal
([flowerbox/docs/releasing.md](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/releasing.md)).

## [Unreleased]

### Changed

- **The knobs are in the order of the signal chain**, 1 to 6: tight, pre-delay,
  decay, damping, tone, mix. Only decay is where it was. Set them all before
  you play: where the tone was is now the mix.
- **Mix is now the volume of the reverb.** Up to noon the dry guitar stays as
  loud as in bypass; from there it fades out, to reverb only. Before, it got
  quieter as soon as the mix went up. At noon, everything is 3 dB louder than
  before with the level at noon.
- **Pre-delay is always on.** Fully down means none.

### Added

- **Damping** on knob 4: how much sooner the highs die away than the rest. At
  noon the tails are as before; lower is darker, higher is brighter. The
  spring only gets darker.

### Removed

- **The level knob.** Everything is at the volume it had with the level at
  noon, apart from the mix. Knob 1 no longer silences the pedal or boosts it.
- **The pre-delay switch on SW5**, which does nothing now.

## [1.1.0] - 2026-12-30

### Changed

- **Footswitch FSW1 switches the effect on and off**, as well as SW3. Moving
  SW3 sets it to the lever's position, which also decides at power-up.

## [1.0.0] - 2026-12-27

The first numbered version: a mono guitar reverb with three types.

- **Hall, plate and spring** on SW1. Changing type keeps the tail.
- **Decay:** 0.3 to 10 s. The plate starts at about 0.6 s and the spring ends
  at about 5 s.
- **Pre-delay:** 0 to 150 ms, switched on with SW5.
- **Tight and tone:** bass cut into the reverb, low-pass on it.
- **Mix and level:** dry to reverb only; silent to +12 dB, with a limiter at
  about 1.5 V.
- Every control can also be set over USB.

### Known issues

- With the longest decay, the hall adds a little noise.
- A long decay with a dark tone can sound uneven.
