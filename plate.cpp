// Dattorro plate (plate.h). Figure and constants from J. Dattorro,
// "Effect Design, Part 1", JAES 45(9), 1997: Fig. 1, Table 1.
#include "plate.h"
#include "damping.h"
#include <cmath>

namespace verb
{
namespace
{
// Paper rate -> 48 kHz: 48000 / 29761
constexpr float kScale = 48000.0f / 29761.0f;

// Table 1 coefficients
constexpr float kInDiff1    = 0.75f;
constexpr float kInDiff2    = 0.625f;
constexpr float kDecayDiff1 = 0.70f; // tank allpass 1, sign reversed (Fig. 1)
constexpr float kDecayDiff2 = 0.50f;

// Modulated allpass delays and their excursion: 672 and 908 samples,
// excursion 16 samples, at 29761 Hz; LFO about 1 Hz.
constexpr float kLAp1   = 1084.0f;
constexpr float kRAp1   = 1464.0f;
constexpr float kExcur  = 16.0f * kScale;
constexpr float kLfoHz  = 1.0f;

// Tank damping: one-pole low-pass at this corner. The paper's 0.0005 is
// almost no damping; a gentle roll-off keeps the tail from sounding
// metallic. That is the damping knob (VR4) at noon. A pass through the tank
// takes 0.36 s, so the corner has to go lower than the hall's to be heard.
// VR5 (tone) still shapes the whole wet signal afterwards.
constexpr float kDarkHz   = 1200.0f;
constexpr float kDampHz   = 8000.0f;
constexpr float kBrightHz = 20000.0f;

// Loop length of the tank: 672 + 4453 + 1800 + 3720 + 908 + 4217 + 2656
// + 3163 = 21589 samples at 29761 Hz. The decay gain is applied four
// times per round trip (Fig. 1).
constexpr float kLoopSeconds = 21589.0f / 29761.0f;

// Output taps for the left output (Table 2 of the paper, "yL"), scaled
constexpr int kTap1 = 429;  // +266 in the right delay 4217
constexpr int kTap2 = 4797; // +2974 in the right delay 4217
constexpr int kTap3 = 3085; // -1913 in the right allpass 2656
constexpr int kTap4 = 3219; // +1996 in the right delay 3163
constexpr int kTap5 = 3210; // -1990 in the left delay 4453
constexpr int kTap6 = 302;  // -187 in the left allpass 1800
constexpr int kTap7 = 1719; // -1066 in the left delay 3720
} // namespace

void Plate::Init(float sample_rate)
{
    in1_.Clear();
    in2_.Clear();
    in3_.Clear();
    in4_.Clear();
    l_ap1_.Clear();
    l_d1_.Clear();
    l_ap2_.Clear();
    l_d2_.Clear();
    r_ap1_.Clear();
    r_d1_.Clear();
    r_ap2_.Clear();
    r_d2_.Clear();
    l_lp_ = r_lp_ = 0.0f;
    lfo_s_        = 0.0f;
    lfo_c_        = 1.0f;
    lfo_w_        = 2.0f * 3.14159265f * kLfoHz / sample_rate;
    excursion_    = kExcur;
    sample_rate_  = sample_rate;
    SetDecay(2.0f, 0.5f);
}

void Plate::SetDecay(float seconds, float damping)
{
    const float w = -2.0f * 3.14159265f / sample_rate_;
    damp_ = expf(w * DampingHz(damping, kDarkHz, kDampHz, kBrightHz));
    // Two decay gains for each low-pass, hence the square root
    const float hold = sqrtf(DampingGain(expf(w * kDampHz), sample_rate_)
                             / DampingGain(damp_, sample_rate_));
    // decay^(4 * T / loop) = 10^-3
    float g = HeldGain(powf(10.0f, -3.0f * kLoopSeconds / (4.0f * seconds)), hold);
    decay_  = g > 0.97f ? 0.97f : g;
}

float Plate::Process(float in)
{
    // Quadrature LFO ("magic circle", stable for small w)
    lfo_s_ += lfo_w_ * lfo_c_;
    lfo_c_ -= lfo_w_ * lfo_s_;

    float x = in1_.Process(in, kInDiff1);
    x       = in2_.Process(x, kInDiff1);
    x       = in3_.Process(x, kInDiff2);
    x       = in4_.Process(x, kInDiff2);

    // Ends of the two halves, from earlier samples
    const float l_end = l_d2_.Tap(6000);
    const float r_end = r_d2_.Tap(5101);

    // Left half
    float l = l_ap1_.Process(x + decay_ * r_end,
                             -kDecayDiff1,
                             kLAp1 + excursion_ * lfo_s_);
    float l_out = l_d1_.Tap(7182);
    l_d1_.Write(l);
    l_lp_ = l_out + damp_ * (l_lp_ - l_out);
    l     = l_ap2_.Process(decay_ * l_lp_, kDecayDiff2);
    l_d2_.Write(l);

    // Right half
    float r = r_ap1_.Process(x + decay_ * l_end,
                             -kDecayDiff1,
                             kRAp1 + excursion_ * lfo_c_);
    float r_out = r_d1_.Tap(6801);
    r_d1_.Write(r);
    r_lp_ = r_out + damp_ * (r_lp_ - r_out);
    r     = r_ap2_.Process(decay_ * r_lp_, kDecayDiff2);
    r_d2_.Write(r);

    const float y = r_d1_.Tap(kTap1) + r_d1_.Tap(kTap2)
                    - r_ap2_.line().Tap(kTap3) + r_d2_.Tap(kTap4)
                    - l_d1_.Tap(kTap5) - l_ap2_.line().Tap(kTap6)
                    - l_d2_.Tap(kTap7);
    // 0.6 in the paper; 0.42 brings the plate's average steady-state gain
    // over 100 Hz-4 kHz to the hall's, -1.3 dB at RT60 1.7 s (host
    // simulation, 2026-12-15).
    return 0.42f * y;
}
} // namespace verb
