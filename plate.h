// Plate reverb: Jon Dattorro's figure-of-eight tank ("Effect Design,
// Part 1: Reverberator and Other Filters", J. Audio Eng. Soc. 45(9),
// 1997, Fig. 1 and Table 1). Written for verb-garden; mono in, the left
// output taps out. The paper's delays are for 29761 Hz and are scaled to
// 48 kHz here: the buffer sizes below assume a 48 kHz sample rate.
// Init() sets every member and there are no member initialisers, so an
// instance may live in SDRAM: a constructor would write to it before
// libDaisy has started it.
#pragma once
#include "delay.h"

namespace verb
{
class Plate
{
  public:
    void  Init(float sample_rate);
    // RT60 in seconds, and the damping knob (0 dark, 0.5 as in 1.1.0, 1
    // bright): set the tank's decay gain and low-pass.
    void  SetDecay(float seconds, float damping);
    float Process(float in);

  private:
    // Input diffusers (Table 1: 142, 107, 379, 277 at 29761 Hz)
    Allpass<229> in1_;
    Allpass<173> in2_;
    Allpass<611> in3_;
    Allpass<447> in4_;
    // Left half of the tank: modulated allpass 672, delay 4453, damping,
    // allpass 1800, delay 3720. Right half: 908, 4217, damping, 2656,
    // 3163. The modulated allpasses get room for the excursion.
    Allpass<1114> l_ap1_;
    Line<7182>    l_d1_;
    Allpass<2903> l_ap2_;
    Line<6000>    l_d2_;
    Allpass<1494> r_ap1_;
    Line<6801>    r_d1_;
    Allpass<4284> r_ap2_;
    Line<5101>    r_d2_;

    float decay_;
    float damp_; // one-pole low-pass coefficient in the tank
    float l_lp_;
    float r_lp_;
    float lfo_s_; // quadrature LFO for the modulated allpasses
    float lfo_c_;
    float lfo_w_;
    float excursion_;
    float sample_rate_;
};
} // namespace verb
