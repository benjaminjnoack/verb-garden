# verb-garden

verb-garden is a mono guitar reverb for the Daisy Seed3 in the Seed3 Pedal dev kit. A three-way toggle picks a **hall**, a **plate** or a **spring**.

All three run all the time on the same input, and the toggle crossfades between them over 20 ms. You can change type while a tail is ringing and it carries on in the new type.

## The three reverbs

- **Hall:** DaisySP's `ReverbSc`, an eight-line feedback delay network.
- **Plate:** Jon Dattorro's figure-of-eight plate, from "Effect Design, Part 1" (JAES, 1997).
- **Spring:** a simplified version of the model in "Parametric Spring Reverberation Effect" by Välimäki, Parker and Abel (JAES, 2010). Three loops of stretched allpass filters spread each note out in time to give the spring's chirp.

The signal path is: tight → pre-delay → reverb → tone → mix with dry → level → limiter.

## Controls

| Control | What it does |
|---------|--------------|
| Knob 1 | Level: silent fully down, same level as the dry guitar at noon, +12 dB fully up |
| Knob 2 | Mix, from dry to reverb only |
| Knob 3 | Decay, 0.3 to 10 s |
| Knob 4 | Tight: cuts bass going into the reverb, 20 to 800 Hz |
| Knob 5 | Pre-delay, 0 to 150 ms, when switched on with SW5 |
| Knob 6 | Tone: low-pass on the reverb, 800 Hz (dark) to 12 kHz (bright) |
| SW1 | Type: hall (lever towards the USB-C ports), plate (centre), spring (away from them) |
| SW2 | Local control (lever away from the USB-C ports) or remote control over USB (towards them) |
| Footswitch 1 | Each press switches the effect on or off |
| SW3 | Moving it switches the effect on (lever away from the USB-C ports) or to bypass (towards them). Its position decides at power-up |
| SW5 | Pre-delay on/off |
| LED1 | Lit while the effect is on |
| LED2 | Type: blue for hall, green for plate, red for spring |

The level knob works as soon as the pedal starts. Pre-delay is off at power-up, so knob 5 does nothing until you press SW5.

The limiter leaves the output alone up to 1 V peak and holds it to about 1.5 V. Loud playing into a long decay can reach it: turn the level down if you hear it.

**Keep the amp off while powering, restarting or flashing the pedal:** flashing daisy-driver, which shares this pedal's base, was measured to send short bursts near full scale to the output, and powering up may do the same.

The decay range depends on the type: the plate's shortest is about 0.6 s and the spring's longest is about 5 s. Bypass cuts the tail.

## Connections

- Guitar into IN LEFT. OUT LEFT and OUT RIGHT carry the same mono signal.
- 9 V centre-negative supply on the barrel jack.
- It belongs in the amp's FX loop, but also works in front of the amp.
- **Don't put it in the loop of a noise suppressor** such as the BOSS NS-2. The gate mutes the output while the tail keeps ringing in the pedal, so after a quick palm mute the old tail comes back with the next note. Put the reverb after the suppressor.

## Flash it

The firmware here is ready to flash, with no toolchain needed. **Disconnect the amp first.**

**In Chrome or Edge:** use this page's flash button and follow its steps. They have been tried on the pedal kit. There are two USB ports:

1. **The Seed3's own USB-C**, only to install the bootloader: the Daisy Bootloader v6.4 for external USB pins. If your Daisy already has that one, skip this.
2. **The kit's own USB-C (J7)**, to flash the pedal. Tap RESET, then tap BOOT while the Seed3's USER LED pulses.

**With [dfu-util](https://dfu-util.sourceforge.net/):** with that bootloader installed, connect J7, tap RESET, then tap BOOT while the USER LED pulses, and run:

```sh
dfu-util -a 0 -s 0x90040000:leave -d ,0483:df11 -D verb-garden-v1.1.0-seed3-pedal.bin
```

An error after "File downloaded successfully" is normal.

Unplug the Seed3's own USB-C before playing. Every version, with checksums and licences, is on [GitHub](https://github.com/benjaminjnoack/verb-garden/releases).

## Build it yourself

The source is at [github.com/benjaminjnoack/verb-garden](https://github.com/benjaminjnoack/verb-garden).

```sh
git clone --recurse-submodules https://github.com/benjaminjnoack/verb-garden.git
cd verb-garden
flowerbox/tools/setup.sh   # once: libraries and Python tools
make
```

The default build runs from SRAM under the Daisy Bootloader. If a flowerbox-based pedal is already running on the kit, connect J7 and run `make flash`, which flashes over the kit's own USB port (J7) without any button presses.

If the pedal can't be reached that way, press and release RESET, tap BOOT while the Seed3's USER LED pulses, and run `make flash` again. This needs the Daisy Bootloader on the Seed3; `flowerbox/docs/flashing.md` in the repository has the details.

## Remote control

With SW2 on remote, every knob and setting can be driven over USB serial, which is handy for testing or for saving a sound as a script:

```text
set type plate
set decay 0.6
set mix 0.4
```

## Measured on the pedal

- The three types are matched in loudness to within about 1 dB.
- With no input, the reverb at full wet and longest decay adds little noise: 0.30 mV RMS for the hall, 0.25 mV for the plate and 0.20 mV for the spring, against 0.21 mV in bypass.
- CPU load is about 50% on average, with all three reverbs running. The highest peak seen was 64%.

The repository includes the bench tests behind these numbers and a dated log of what was tried on hardware.

## Built on flowerbox

verb-garden is built on [flowerbox](https://github.com/benjaminjnoack/flowerbox), a shared base for Seed3 pedal programs that handles the hardware, audio and remote control. The effect itself is a few small C++ files. Its level, tight and tone controls and its LED colours follow [daisy-driver](https://github.com/benjaminjnoack/daisy-driver), another pedal on the same base.

## License

MIT. The firmware also links `ReverbSc`, `ATone` and `Tone` from DaisySP-LGPL, which are LGPL-2.1. libDaisy and DaisySP keep their own licenses.
