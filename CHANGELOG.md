# Changelog

What changed in each version, newest first, in the format of
[Keep a Changelog](https://keepachangelog.com/). Each section becomes that
version's release notes: write it for people who play the pedal
([flowerbox/docs/releasing.md](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/releasing.md)).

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
