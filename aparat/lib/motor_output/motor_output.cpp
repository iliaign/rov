
#include "motor_output.h"
#include "motor.h"
#include <math.h>

static int lastA = -1;
static int lastB = -1;
static int lastC = -1;
static int lastD = -1;

// ==================================================
// SKYWALKER: 0..100% -> PWM
// ==================================================

static int skywalkerPercentToUs(float pct) {
    if (pct <= 0.0f) return 0;

    pct = constrain(pct, 0.0f, 100.0f);

    return SKYWALKER_MIN_US +
        (int)lroundf(
            pct * (SKYWALKER_MAX_US - SKYWALKER_MIN_US) / 100.0f
        );
}

// ==================================================
// SIMONK: 0..100% -> PWM
// ==================================================

static int simonkPercentToUs(float pct) {
    if (pct <= 0.0f) return 0;

    pct = constrain(pct, 0.0f, 100.0f);

    return SIMONK_STOP +
        (int)lroundf(
            pct * (SIMONK_FULL - SIMONK_STOP) / 100.0f
        );
}

// ==================================================
// РАСЧЁТ
// ==================================================

MotorCommands motorOutputCompute(const MixerOutput& m) {
    MotorCommands c;

    c.a = skywalkerPercentToUs(m.vertA);
    c.b = skywalkerPercentToUs(m.vertB);

    c.c = simonkPercentToUs(m.thrustC);
    c.d = simonkPercentToUs(m.thrustD);

    return c;
}

// ==================================================
// ПРИМЕНЕНИЕ
// ==================================================

void motorOutputApply(const MixerOutput& m) {
    MotorCommands c = motorOutputCompute(m);

    if (c.a != lastA) {
        motorSetBidir('A', c.a);
        lastA = c.a;
    }

    if (c.b != lastB) {
        motorSetBidir('B', c.b);
        lastB = c.b;
    }

    if (c.c != lastC) {
        motorSetSimonK('C', c.c);
        lastC = c.c;
    }

    if (c.d != lastD) {
        motorSetSimonK('D', c.d);
        lastD = c.d;
    }
}

// ==================================================
// АВАРИЙНЫЙ СТОП
// ==================================================

void motorOutputStop() {
    motorsAllStop();

    lastA = 0;
    lastB = 0;
    lastC = 0;
    lastD = 0;
}
