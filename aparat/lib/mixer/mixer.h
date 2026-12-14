
#ifndef MIXER_H
#define MIXER_H

#include "axes.h"

struct Normalized {
    float x = 0;
    float y = 0;
    float x2 = 0;
    float y2 = 0;
};

struct MixerOutput {
    float thrustC = 0;
    float thrustD = 0;

    // Skywalker A/B: только положительная тяга 0..100%
    float vertA = 0;
    float vertB = 0;
};

class Mixer {
public:
    static constexpr float DEADZONE = 0.05f;

    static constexpr bool INVERT_VERT_A = false;
    static constexpr bool INVERT_VERT_B = false;

    void setCenter(int x, int y, int x2, int y2) {
        cx = x;
        cy = y;
        cx2 = x2;
        cy2 = y2;
    }

    void setPowerLimit(float percent) {
        if (percent < 0.0f) percent = 0.0f;
        if (percent > 100.0f) percent = 100.0f;

        limit = percent / 100.0f;
    }

    float getPowerLimit() const {
        return limit * 100.0f;
    }

    Normalized normalize(const Axes::Data& d) const;

    MixerOutput mix(const Axes::Data& d) const;

private:
    int cx = 2048;
    int cy = 2048;
    int cx2 = 2048;
    int cy2 = 2048;

    float limit = 1.0f;

    static float norm(int raw, int center);
    static float clamp(float v, float lo, float hi);
};

#endif
