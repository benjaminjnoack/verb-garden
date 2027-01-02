// verb-garden: a mono reverb with three types on SW1: hall, plate and
// spring. The interface is flowerbox/core/effect.h. The knobs are in
// perennial's order, that of the signal chain, VR1 to VR6: tight, pre-delay,
// decay, damping, tone, mix. LED2 shows SW1's position in daisy-driver's
// colours.
//
// Signal chain:
//   guitar -> tight -> pre-delay -> hall | plate | spring -> tone
//   -> mix with dry -> limiter
// All three reverbs run all the time on the same input; SW1 chooses which
// one is heard, with a 20 ms crossfade, so switching type keeps the tail
// of what was just played and doesn't click.
//
//   hall:   DaisySP's ReverbSc (LGPL), an 8-line feedback delay network.
//   plate:  Dattorro's figure-of-eight tank (plate.cpp).
//   spring: a dispersive allpass model (spring.cpp).
//
// Tight (ATone) and tone (Tone) are DaisySP's first-order filters (LGPL),
// with daisy-driver's ranges.
#include "effect.h"
#include "daisysp.h"
#include "pedal_devkit.h"
#include "damping.h"
#include "plate.h"
#include "spring.h"
#include <cmath>
#include <type_traits>

using namespace daisysp;

namespace effect
{
const char* const kKnobNames[kNumKnobs]
    = {"tight", "predelay", "decay", "damping", "tone", "mix"};

enum Knob
{
    KNOB_TIGHT,    // VR1, pot[0]
    KNOB_PREDELAY, // VR2, pot[1]
    KNOB_DECAY,    // VR3, pot[2]
    KNOB_DAMPING,  // VR4, pot[3]
    KNOB_TONE,     // VR5, pot[4]
    KNOB_MIX,      // VR6, pot[5]
};

// Settings (flowerbox/core/effect.h), in Params::setting order:
//   type: SW1, reverb type. Index 0 (hall) at libDaisy's POS_LEFT (D7 low),
//         1 (plate) centre, 2 (spring) POS_RIGHT (D8 low), as core maps
//         them (flowerbox/core/effect.h, Source::kSw1): hall with the
//         lever towards the USB-C ports, spring away from them
//         (flowerbox/docs/pedal-kit.md "Controls in firmware").
enum SettingIndex
{
    SET_TYPE,
};
const char* const kTypeNames[] = {"hall", "plate", "spring", nullptr};
const Setting     kSettings[]  = {
    {"type", Source::kSw1, kTypeNames, 1},
    {},
};

namespace
{
constexpr int kNumTypes = 3;

// Pre-delay: 0 to 150 ms. DaisySP's DelayLine reads the sample just
// written at delay 1 (Source/Utility/delayline.h:70-93), so 1 + samples.
constexpr float kMaxPredelayMs = 150.0f;
// 29 KB, in the SDRAM (see below); Init clears it.
DelayLine<float, 7210> DSY_SDRAM_BSS predelay;
float predelay_target  = 1.0f; // samples, from VR2
float predelay_samples = 1.0f; // smoothed, per sample
// Per-sample slew of the pre-delay time, so turning VR2 glides instead
// of clicking (time constant about 20 ms)
constexpr float kPredelaySlew = 0.001f;

// Where the delay lines live. The default build runs from SRAM and has
// only the 128 KB DTCM for variables and the stack (flowerbox/docs/
// flashing.md), so the long lines are in the SDRAM (libDaisy
// src/dev/sdram.h:81; flowerbox/docs/seed3.md "Memory"). SDRAM is not
// cleared at startup, and static constructors run before it works, so
// what lives there must have none that write, and an Init that clears it.
//
// The hall's ReverbSc: 386 KB of delay lines (DaisySP-LGPL
// Source/Effects/reverbsc.h:13, :67), cleared in ReverbSc::Init
// (reverbsc.cpp:135-137).
ReverbSc DSY_SDRAM_BSS hall;
// The plate's lines, about 145 KB.
static_assert(std::is_trivially_default_constructible<verb::Plate>::value,
              "Plate is in SDRAM: its constructor must not write");
verb::Plate DSY_SDRAM_BSS plate;
// The spring's 39 KB, the busiest memory, in the DTCM (libDaisy src/daisy_core.h:31), which is
// not cleared at startup either; Spring::Init sets every member.
verb::Spring DTCM_MEM_SECTION spring;

// ReverbSc's eight delays average 3018 samples at 48 kHz (1933-4127,
// reverbsc.cpp kReverbParams), and its junction is lossless, so each
// pass through a line multiplies the tail by the feedback.
constexpr float kHallLoopSeconds = 3018.0f / 48000.0f;
// Damping inside the hall (VR4): the corner fully down and fully up
constexpr float kHallDarkHz = 2000.0f;
constexpr float kHallLpHz   = 10000.0f;

// Type crossfade: each type's gain moves towards 1 (selected) or 0 at
// this rate per sample: 20 ms at 48 kHz.
constexpr float kTypeFadeStep        = 1.0f / 960.0f;
int             type                 = 1;
float           type_gain[kNumTypes] = {0.0f, 1.0f, 0.0f};

// Output levels, as fractions of full scale, which is about 2.94 V peak at J3
// (flowerbox/docs/pedal-kit.md "Measured full scale"). oshibana's values:
//   kLevelKnee: the limiter leaves everything below this alone.
//   kLevelMax:  it rounds off the rest and never passes this.
// Higher than daisy-driver's 0.3 and 0.6 V, which would distort hard playing:
// a guitar strummed as hard as it goes peaks at 1.28 V in bypass
// (daisy-driver's STATUS.md, 2026-12-26).
constexpr float kFullScaleVolts = 2.94f;
constexpr float kLevelKnee      = 1.0f / kFullScaleVolts;
constexpr float kLevelMax       = 1.5f / kFullScaleVolts;

float dry_gain = 1.0f; // mix (VR6)
float wet_gain = 0.0f;
ATone tight;           // high-pass into the reverbs
Tone  tone;            // low-pass on the wet signal

// The coefficient p of ReverbSc's low-pass (reverbsc.cpp, damp_fact)
float HallPole(float hz)
{
    const float b = 2.0f - cosf(TWOPI_F * hz / 48000.0f);
    return b - sqrtf(b * b - 1.0f);
}

// Knob 0..1 -> frequency on a logarithmic scale from lo to hi Hz
float KnobToFreq(float knob, float lo, float hi)
{
    return lo * powf(hi / lo, knob);
}

// Straight up to kLevelKnee, then bends over to kLevelMax. SoftClip starts
// with a slope of 1 and stays within +-1 (DaisySP Source/Utility/dsp.h:242).
float Limit(float x)
{
    const float a = fabsf(x);
    if(a <= kLevelKnee)
        return x;
    constexpr float range = kLevelMax - kLevelKnee;
    return copysignf(kLevelKnee + range * SoftClip((a - kLevelKnee) / range), x);
}
} // namespace

void Init(float sample_rate)
{
    predelay.Init();
    hall.Init(sample_rate);
    hall.SetLpFreq(kHallLpHz);
    plate.Init(sample_rate);
    spring.Init(sample_rate);
    tight.Init(sample_rate);
    tone.Init(sample_rate);
}

void SetParams(const Params& p)
{
    const float* k = p.knob;

    // VR1: tight. Fully down = full bass (20 Hz), fully clockwise = 800 Hz.
    // ATone::SetFreq takes a non-const reference (DaisySP-LGPL
    // Source/Filters/atone.h:38), hence the variable.
    float tight_hz = KnobToFreq(k[KNOB_TIGHT], 20.0f, 800.0f);
    tight.SetFreq(tight_hz);

    // VR2: pre-delay, 0 to 150 ms, linear.
    predelay_target = 1.0f + k[KNOB_PREDELAY] * kMaxPredelayMs * 48.0f;

    // VR3: decay, RT60 0.3 to 10 s on a log scale. VR4: damping, how much
    // sooner the highs die away (damping.h): dark fully down, as in 1.1.0 fully
    // up. There is no more: brighter than that hardly changed anything
    // (STATUS.md, 2027-01-01). Each type turns the two into its own loop gain
    // and low-pass.
    const float rt60    = 0.3f * powf(10.0f / 0.3f, k[KNOB_DECAY]);
    const float damping = k[KNOB_DAMPING];
    const float hall_hz = verb::DampingHz(damping, kHallDarkHz, kHallLpHz);
    const float hold    = verb::DampingGain(HallPole(kHallLpHz), 48000.0f)
                       / verb::DampingGain(HallPole(hall_hz), 48000.0f);
    const float fb = verb::HeldGain(powf(10.0f, -3.0f * kHallLoopSeconds / rt60), hold);
    hall.SetFeedback(fb > 0.98f ? 0.98f : fb);
    hall.SetLpFreq(hall_hz);
    plate.SetDecay(rt60, damping);
    spring.SetDecay(rt60, damping);

    // VR5: tone. Fully down = dark (800 Hz), fully clockwise = bright (12 kHz).
    tone.SetFreq(KnobToFreq(k[KNOB_TONE], 800.0f, 12000.0f));

    // VR6: mix, the volume of the reverb, as on perennial. Up to noon the dry
    // signal stays at 0 dB and the reverb comes up to 0 dB; from there the
    // dry signal fades out.
    const float m = 2.0f * k[KNOB_MIX];
    dry_gain      = fminf(2.0f - m, 1.0f);
    wet_gain      = fminf(m, 1.0f);

    type = p.setting[SET_TYPE];
}

float Process(float in)
{
    float pre = tight.Process(in); // ATone takes a reference
    predelay_samples += (predelay_target - predelay_samples) * kPredelaySlew;
    predelay.Write(pre);
    const float x = predelay.Read(predelay_samples);

    float hall_l, hall_r;
    hall.Process(x, x, &hall_l, &hall_r); // mono: the left output only
    const float out[kNumTypes] = {hall_l, plate.Process(x), spring.Process(x)};

    float wet = 0.0f;
    for(int i = 0; i < kNumTypes; i++)
    {
        float& g = type_gain[i];
        if(i == type)
            g = g + kTypeFadeStep > 1.0f ? 1.0f : g + kTypeFadeStep;
        else
            g = g - kTypeFadeStep < 0.0f ? 0.0f : g - kTypeFadeStep;
        wet += g * out[i];
    }
    wet = tone.Process(wet);

    return Limit(dry_gain * in + wet_gain * wet);
}

// The hall, plate and pre-delay work on the SDRAM, and one burst of that per
// audio block repeats at 1 kHz, which can be heard in an amp's FX loop, in
// bypass too (flowerbox/docs/fx-loop-tone.md). So spread it out.
bool SpreadWork()
{
    return true;
}

// LED2 shows the reverb type picked with SW1, in daisy-driver's colours
// for the same positions: blue hall, green plate, red spring.
void UpdateUi(daisy::pedal_devkit::Hardware& hw, const Params& p, bool on)
{
    (void)on;
    const int t = p.setting[SET_TYPE];
    hw.led2.Set(t == 2, t == 1, t == 0); // red, green, blue
    hw.led2.Update();
}
} // namespace effect
