// Spring reverb (spring.h).
#include "spring.h"
#include "damping.h"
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
// Loop delays (samples), modulation rates (Hz) and diffuser lengths of
// the springs, chosen with no common factors so their resonances
// interleave.
constexpr float kDelay[] = {1920.0f, 2256.0f, 2087.0f, 2411.0f};
constexpr float kRate[]  = {0.43f, 0.57f, 0.71f, 0.37f};
constexpr float kDiff[]  = {461.0f, 397.0f, 431.0f, 353.0f};
// Delay modulation depth, samples: moves every loop resonance by more
// than its width, so a held note can't sit on one.
constexpr float kDepth    = 24.0f;
constexpr float kDiffGain = 0.5f;
// Average extra delay of the allpass cascade in the loop, for the decay
// gain: about half of its delay at DC.
constexpr float kCascadeSamples = 0.5f * Spring::kStages * 20.0f;
// Real tanks ring for a few seconds at most
constexpr float kMaxRt60 = 5.0f;
constexpr float kMaxGain = 0.92f;
// Damping (VR4) fully down: corner of a low-pass on what goes round again.
// It opens up towards noon and is out of the loop from there on: the spring
// can't be brighter, because kLpHz has to stay below the chirp's repeats.
constexpr float kDarkHz = 1500.0f;
constexpr float kOpenHz = 20000.0f;
// Output level: brings the spring's average steady-state gain over
// 100 Hz-4 kHz (log-spaced sines) to the hall's, -1.3 dB at RT60 1.7 s
// (host simulation, 2026-12-15).
constexpr float kOutGain = 0.345f;
constexpr float kTwoPi   = 6.2831853f;
} // namespace

void Spring::Init(float sample_rate)
{
    // RBJ Audio EQ Cookbook low-pass
    const float w0    = kTwoPi * kLpHz / sample_rate;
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

    for(int n = 0; n < kLoops; n++)
    {
        Loop& s = loops_[n];
        for(int i = 0; i < kStages; i++)
            for(int j = 0; j < kStretch; j++)
                s.ap[i][j] = 0.0f;
        s.line.Clear();
        s.diff.Clear();
        s.fb       = 0.0f;
        s.damped   = 0.0f;
        s.lp1      = lp;
        s.lp2      = lp;
        s.delay    = kDelay[n];
        s.diff_len = kDiff[n];
        s.lfo_s    = 0.0f;
        s.lfo_c    = 1.0f;
        s.lfo_w    = kTwoPi * kRate[n] / sample_rate;
    }
    k_           = 0;
    sample_rate_ = sample_rate;
    SetDecay(2.0f, 0.5f);
}

void Spring::SetDecay(float seconds, float damping)
{
    // Falls to exactly 0 at noon, so there is no step there
    const float corner = DampingHz(damping, kDarkHz, kOpenHz, kOpenHz);
    const float open   = expf(-kTwoPi * kOpenHz / sample_rate_);
    damp_ = (expf(-kTwoPi * corner / sample_rate_) - open) / (1.0f - open);
    const float hold = 1.0f / DampingGain(damp_, sample_rate_);
    if(seconds > kMaxRt60)
        seconds = kMaxRt60;
    for(int n = 0; n < kLoops; n++)
    {
        Loop&       s      = loops_[n];
        const float loop_s = (s.delay + s.diff_len + kCascadeSamples) / 48000.0f;
        float       g      = HeldGain(powf(10.0f, -3.0f * loop_s / seconds), hold);
        s.gain             = g > kMaxGain ? kMaxGain : g;
    }
}

float Spring::Run(Loop& s, float in)
{
    float x = in + s.gain * s.damped;
    for(int i = 0; i < kStages; i++)
    {
        const float wd = s.ap[i][k_];
        const float w  = x - kA * wd;
        s.ap[i][k_]    = w;
        x              = kA * w + wd;
    }
    s.lfo_s += s.lfo_w * s.lfo_c;
    s.lfo_c -= s.lfo_w * s.lfo_s;
    const float delayed = s.line.TapFrac(s.delay + kDepth * s.lfo_s);
    s.line.Write(x);
    const float d = s.diff.Process(delayed, kDiffGain, s.diff_len);
    s.fb          = s.lp2.Process(s.lp1.Process(d));
    s.damped      = s.fb + damp_ * (s.damped - s.fb);
    return s.fb;
}

float Spring::Process(float in)
{
    float y = 0.0f;
    for(int n = 0; n < kLoops; n++)
        y += Run(loops_[n], in);
    if(++k_ == kStretch)
        k_ = 0;
    return kOutGain * y;
}
} // namespace verb
