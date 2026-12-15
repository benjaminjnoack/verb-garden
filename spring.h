// Spring reverb: a simplified dispersive model after V. Välimäki,
// J. Parker and J. S. Abel, "Parametric Spring Reverberation Effect",
// J. Audio Eng. Soc. 58(7/8), 2010. Each "spring" is a feedback loop of
// a cascade of stretched first-order allpasses (the descending chirp
// heard in a spring tank), a delay and a low-pass at the top of the
// chirp. Two springs of different length are summed, as in a two-spring
// tank. Assumes 48 kHz. Init() sets every member, so an instance may
// live in a section that is not cleared at startup (DTCM).
#pragma once
#include "delay.h"

namespace verb
{
class Spring
{
  public:
    void  Init(float sample_rate);
    void  SetRt60(float seconds);
    float Process(float in);

    // Allpasses per spring and their stretch K (each is
    // (a + z^-K) / (1 + a z^-K)); the chirp spans 0 to fs / (2K).
    static constexpr int kStages  = 50;
    static constexpr int kStretch = 5;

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
        float  ap[kStages][kStretch]; // allpass states
        float  fb;                    // low-pass output, fed back
        float  gain;                  // loop gain from the RT60
        int    delay;                 // loop delay in samples
        Biquad lp1, lp2;
    };

    float Run(Loop& s, Line<2256>& line, float in);

    Loop       a_, b_;
    Line<2256> line_a_, line_b_;
    int        k_; // shared position in the stretched allpasses
};
} // namespace verb
