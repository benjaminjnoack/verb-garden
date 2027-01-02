// Spring reverb: a simplified dispersive model after V. Välimäki,
// J. Parker and J. S. Abel, "Parametric Spring Reverberation Effect",
// J. Audio Eng. Soc. 58(7/8), 2010. Each "spring" is a feedback loop of
// a cascade of stretched first-order allpasses (the descending chirp
// heard in a spring tank), a slowly modulated delay, a diffusing allpass
// and a low-pass at the top of the chirp. Several springs of different
// length are summed, as in a multi-spring tank. Assumes 48 kHz.
// Init() sets every member, so an instance may live in a section that
// is not cleared at startup (DTCM).
#pragma once
#include "delay.h"

namespace verb
{
class Spring
{
  public:
    void  Init(float sample_rate);
    // RT60 in seconds, and the damping knob (0 dark, 0.5 and above as in
    // 1.1.0)
    void  SetDecay(float seconds, float damping);
    float Process(float in);

    // Allpasses per spring and their stretch K (each is
    // (a + z^-K) / (1 + a z^-K)); the chirp spans 0 to fs / (2K).
    static constexpr int kStages  = 40;
    static constexpr int kStretch = 5;
    static constexpr int kLoops   = 3;
    // Longest loop delay plus the modulation depth and interpolation
    static constexpr int kMaxDelay = 2600;
    static constexpr int kDiffLen  = 470;

  private:
    struct Biquad
    {
        float b0, b1, b2, a1, a2, z1, z2;
        float Process(float x)
        {
            const float y = b0 * x + z1;
            z1            = b1 * x - a1 * y + z2;
            z2            = b2 * x - a2 * y;
            return y;
        }
    };

    struct Loop
    {
        float              ap[kStages][kStretch]; // allpass states
        Line<kMaxDelay>    line;                  // loop delay
        Allpass<kDiffLen>  diff;                  // diffusion in the loop
        float              fb;                    // out of the loop
        float              damped;                // fed back
        float              gain;                  // loop gain from RT60
        float              delay;                 // centre delay, samples
        float              diff_len;              // diffuser delay used
        float              lfo_s, lfo_c, lfo_w;   // delay modulation
        Biquad             lp1, lp2;
    };

    float Run(Loop& s, float in);

    Loop loops_[kLoops];
    float damp_; // one-pole low-pass in the feedback; 0: none
    float sample_rate_;
    int  k_; // shared position in the stretched allpasses
};
} // namespace verb
