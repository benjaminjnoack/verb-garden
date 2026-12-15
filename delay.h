// Small fixed-size delay line for the plate and spring reverbs. Unlike
// DaisySP's DelayLine it can be read at several taps per sample, which
// the plate's output taps and allpasses need.
#pragma once

namespace verb
{
template <int N>
class Line
{
  public:
    void Clear()
    {
        for(int i = 0; i < N; i++)
            buf_[i] = 0.0f;
        w_ = 0;
    }

    // x[n - d] for d = 1..N, where x[n] is the next Write().
    float Tap(int d) const
    {
        int i = static_cast<int>(w_) - d;
        if(i < 0)
            i += N;
        return buf_[i];
    }

    // Linearly interpolated tap, 1 <= d <= N - 1.
    float TapFrac(float d) const
    {
        const int   di = static_cast<int>(d);
        const float f  = d - static_cast<float>(di);
        const float a  = Tap(di);
        const float b  = Tap(di + 1);
        return a + (b - a) * f;
    }

    void Write(float x)
    {
        // w_ is always below N; the test lets the compiler see that
        // (otherwise -Warray-bounds), and costs one compare.
        const unsigned w = w_ < N ? w_ : 0;
        buf_[w]          = x;
        w_               = w + 1 == N ? 0 : w + 1;
    }

  private:
    float    buf_[N];
    unsigned w_;
};

// Schroeder allpass H(z) = (g + z^-M) / (1 + g z^-M), M = N:
//   w = x - g w[n-M], y = g w + w[n-M].
// The delay line holds w, so taps into it read the allpass's inner signal.
template <int N>
class Allpass
{
  public:
    void  Clear() { line_.Clear(); }
    float Process(float x, float g)
    {
        const float wd = line_.Tap(N);
        const float w  = x - g * wd;
        line_.Write(w);
        return g * w + wd;
    }
    // The same with a modulated delay d (fractional, d <= N - 1).
    float Process(float x, float g, float d)
    {
        const float wd = line_.TapFrac(d);
        const float w  = x - g * wd;
        line_.Write(w);
        return g * w + wd;
    }
    const Line<N>& line() const { return line_; }

  private:
    Line<N> line_;
};
} // namespace verb
