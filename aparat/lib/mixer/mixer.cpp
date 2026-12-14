
#include "mixer.h"
#include <math.h>

// ==================================================
// УТИЛИТЫ
// ==================================================

float Mixer::clamp(float v, float lo, float hi) {
    return v < lo ? lo : (v > hi ? hi : v);
}

// ==================================================
// НОРМАЛИЗАЦИЯ ОСИ
// ==================================================

float Mixer::norm(int raw, int center) {
    float diff = (float)(raw - center);

    float span = (diff >= 0)
        ? (float)(4095 - center)
        : (float)center;

    if (span < 1.0f) span = 1.0f;

    float v = clamp(diff / span, -1.0f, 1.0f);

    float a = fabsf(v);

    if (a < DEADZONE) return 0.0f;

    float scaled = (a - DEADZONE) / (1.0f - DEADZONE);

    return v < 0.0f ? -scaled : scaled;
}

// ==================================================
// НОРМАЛИЗАЦИЯ ВСЕХ ОСЕЙ
// ==================================================

Normalized Mixer::normalize(const Axes::Data& d) const {
    Normalized n;

    n.x  = norm(d.x, cx);
    n.y  = norm(d.y, cy);
    n.x2 = norm(d.x2, cx2);
    n.y2 = norm(d.y2, cy2);

    return n;
}

// ==================================================
// МИКШЕР
// ==================================================

MixerOutput Mixer::mix(const Axes::Data& d) const {
    MixerOutput out;

    Normalized n = normalize(d);

    // ------------------------------------------------
    // ДЖОЙСТИК 1: МАРШЕВЫЕ SIMONK C/D
    // ------------------------------------------------

    float throttle =
        clamp(n.y, 0.0f, 1.0f) * 100.0f;

    float balance = n.x;

    float c = throttle * (1.0f + balance);
    float d2 = throttle * (1.0f - balance);

    // Сохраняем соотношение тяги при ограничении
    float peak = fmaxf(c, d2);

    if (peak > 100.0f) {
        float k = 100.0f / peak;

        c *= k;
        d2 *= k;
    }

    out.thrustC = clamp(c, 0.0f, 100.0f);
    out.thrustD = clamp(d2, 0.0f, 100.0f);

    // ------------------------------------------------
    // ДЖОЙСТИК 2: SKYWALKER A/B
    // ------------------------------------------------

    // Отклонение в любую сторону даёт тягу.
    // Оба двигателя работают одинаково.

    float vertical = fabsf(n.x2) * 100.0f;

    out.vertA = vertical;
    out.vertB = vertical;

    // ------------------------------------------------
    // ОБЩИЙ ЛИМИТ МОЩНОСТИ
    // ------------------------------------------------

    out.thrustC *= limit;
    out.thrustD *= limit;

    out.vertA *= limit;
    out.vertB *= limit;

    return out;
}
