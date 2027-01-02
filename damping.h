// The damping knob: how much sooner the highs die away than the rest. Each
// reverb has a one-pole low-pass in its feedback loop,
// (1 - p) / (1 - p z^-1), which takes a little treble off on every pass. A
// lower corner also takes some of the middle, which would shorten the decay,
// so the loop gain makes up for that at kHoldHz, as far as HeldGain() allows.
#pragma once
#include <cmath>

namespace verb
{
// The middle, on a log scale, of the 200 Hz-1 kHz the decay knob is for
constexpr float kHoldHz = 450.0f;

// Gain of the low-pass at kHoldHz
inline float DampingGain(float p, float sample_rate)
{
    const float c = cosf(2.0f * 3.14159265f * kHoldHz / sample_rate);
    return (1.0f - p) / sqrtf(1.0f - 2.0f * p * c + p * p);
}

// The loop gain g, for the decay asked for, times `hold` to make up for the
// low-pass. The low-pass leaves the bass alone, so that makes the bass ring
// longer: by at most 1 / 0.7, or it would boom at long decays (20 s in the
// hall for 10 asked; simulation, 2027-01-01).
inline float HeldGain(float g, float hold)
{
    const float most = powf(g, 0.7f);
    return g * hold > most ? most : g * hold;
}

// Knob 0..1 -> corner frequency: dark at 0, mid at noon, bright at 1, on a
// logarithmic scale on either side of noon.
inline float DampingHz(float knob, float dark, float mid, float bright)
{
    return knob < 0.5f ? dark * powf(mid / dark, 2.0f * knob)
                       : mid * powf(bright / mid, 2.0f * knob - 1.0f);
}
} // namespace verb
