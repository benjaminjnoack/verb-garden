// Spring reverb (spring.h).
#include "spring.h"
#include <cmath>

namespace verb
{
namespace
{
// Allpass coefficient: negative, so low frequencies are delayed most
// (group delay K (1 - a) / (1 + a) at DC, 20 samples per stage here,
// falling to 1.25 at fs / (2K)): the high part of a pluck arrives first.
constexpr float kA = -0.6f;
// Low-pass removing the stretched allpasses' repeats above the chirp
// (fs / (2K) = 4.8 kHz), two second-order sections, Butterworth Q.
constexpr float kLpHz = 4400.0f;
constexpr float kLpQ  = 0.7071f;
// Loop delays of the two springs: 40 and 47 ms
constexpr int kDelayA = 1920;
constexpr int kDelayB = 2256;
// Average extra delay of the allpass cascade in the loop, for the decay
// gain: about half of its 1000-sample delay at DC.
constexpr float kCascadeSeconds = 500.0f / 48000.0f;
// Real tanks ring for a few seconds at most
constexpr float kMaxRt60  = 5.0f;
constexpr float kMaxGain  = 0.92f;
// Brings the spring to the hall's level (about -5.5 dB RMS for noise at
// RT60 2 s, simulated on the host)
constexpr float kOutGain  = 0.6f;
} // namespace

void Spring::Init(float sample_rate)
{
    // RBJ Audio EQ Cookbook low-pass
    const float w0    = 2.0f * 3.14159265f * kLpHz / sample_rate;
    const float alpha = sinf(w0) / (2.0f * kLpQ);
    const float cosw  = cosf(w0);
    const float a0    = 1.0f + alpha;
    Biquad      lp;
    lp.b0 = (1.0f - cosw) * 0.5f / a0;
    lp.b1 = (1.0f - cosw) / a0;
    lp.b2 = lp.b0;
    lp.a1 = -2.0f * cosw / a0;
    lp.a2 = (1.0f - alpha) / a0;
    lp.z1 = lp.z2 = 0.0f;

    Loop* loops[] = {&a_, &b_};
    for(Loop* s : loops)
    {
        for(int i = 0; i < kStages; i++)
            for(int j = 0; j < kStretch; j++)
                s->ap[i][j] = 0.0f;
        s->fb  = 0.0f;
        s->lp1 = s->lp2 = lp;
    }
    a_.delay = kDelayA;
    b_.delay = kDelayB;
    line_a_.Clear();
    line_b_.Clear();
    k_ = 0;
    SetRt60(2.0f);
}

void Spring::SetRt60(float seconds)
{
    if(seconds > kMaxRt60)
        seconds = kMaxRt60;
    Loop* loops[] = {&a_, &b_};
    for(Loop* s : loops)
    {
        const float loop_s = s->delay / 48000.0f + kCascadeSeconds;
        float       g      = powf(10.0f, -3.0f * loop_s / seconds);
        s->gain            = g > kMaxGain ? kMaxGain : g;
    }
}

float Spring::Run(Loop& s, Line<2256>& line, float in)
{
    float x = in + s.gain * s.fb;
    for(int i = 0; i < kStages; i++)
    {
        const float wd = s.ap[i][k_];
        const float w  = x - kA * wd;
        s.ap[i][k_]    = w;
        x              = kA * w + wd;
    }
    const float delayed = line.Tap(s.delay);
    line.Write(x);
    s.fb = s.lp2.Process(s.lp1.Process(delayed));
    return s.fb;
}

float Spring::Process(float in)
{
    const float y = Run(a_, line_a_, in) + Run(b_, line_b_, in);
    if(++k_ == kStretch)
        k_ = 0;
    return kOutGain * y;
}
} // namespace verb
