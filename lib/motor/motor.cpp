
#include "motor.h"
#include <math.h>

// ==================================================
// КАНАЛ
// ==================================================

struct Channel {
    Servo servo;

    int rest = 1000;
    float cur = 1000;
    int target = 1000;
    int lastWritten = -1;
};

static Channel chA, chB, chC, chD;

static float rampUp = RAMP_UP_US_PER_S;
static float rampDown = RAMP_DOWN_US_PER_S;

static unsigned long lastUpdateMs = 0;

// ==================================================
// ВНУТРЕННИЕ ФУНКЦИИ
// ==================================================

static void hardWrite(Channel &ch, int us) {
    ch.cur = (float)us;
    ch.target = us;
    ch.lastWritten = us;

    ch.servo.writeMicroseconds(us);
}

static void setTarget(Channel &ch, int us) {
    ch.target = us;

    if (rampUp <= 0.0f || rampDown <= 0.0f) {
        hardWrite(ch, us);
    }
}

static void stepChannel(Channel &ch, float dt) {
    if (ch.cur == (float)ch.target) return;

    if (rampUp <= 0.0f || rampDown <= 0.0f) {
        hardWrite(ch, ch.target);
        return;
    }

    float fromRest = ch.cur - (float)ch.rest;
    float toRest = (float)ch.target - (float)ch.rest;

    bool sameSide = (fromRest * toRest) >= 0.0f;
    bool away = sameSide &&
                fabsf(toRest) > fabsf(fromRest);

    float speed = away ? rampUp : rampDown;
    float maxStep = speed * dt;

    float diff = (float)ch.target - ch.cur;

    float next;

    if (fabsf(diff) <= maxStep) {
        next = (float)ch.target;
    } else {
        next = ch.cur + (diff > 0 ? maxStep : -maxStep);
    }

    // Не перескакиваем точку останова.
    if (!sameSide &&
        (fromRest * (next - (float)ch.rest)) < 0.0f) {
        next = (float)ch.rest;
    }

    ch.cur = next;

    int us = (int)lroundf(next);

    if (us != ch.lastWritten) {
        ch.servo.writeMicroseconds(us);
        ch.lastWritten = us;
    }
}

// ==================================================
// SKYWALKER A/B
// ==================================================

static void setSkywalkerImpl(
    Channel &ch,
    int value,
    const char *name
) {
    if (value == 0) {
        setTarget(ch, SKYWALKER_STOP_US);

        Serial.print(name);
        Serial.println(": SKYWALKER STOP");

        return;
    }

    if (value < SKYWALKER_MIN_US ||
        value > SKYWALKER_MAX_US) {

        Serial.print(name);
        Serial.println(": вне диапазона Skywalker");

        return;
    }

    setTarget(ch, value);

    Serial.print(name);
    Serial.print(": Skywalker = ");
    Serial.println(value);
}

// ==================================================
// SIMONK C/D
// ==================================================

static void setSimonKImpl(
    Channel &ch,
    int value,
    const char *name
) {
    if (value == 0) {
        setTarget(ch, SIMONK_STOP);

        Serial.print(name);
        Serial.println(": STOP");

        return;
    }

    if (value < MIN_US || value > MAX_US) {
        Serial.print(name);
        Serial.println(": вне диапазона");

        return;
    }

    int us = constrain(
        value,
        SIMONK_STOP,
        SIMONK_FULL
    );

    setTarget(ch, us);

    Serial.print(name);
    Serial.print(": SimonK = ");
    Serial.println(us);
}

// ==================================================
// ИНИЦИАЛИЗАЦИЯ
// ==================================================

void motorsInit() {
    chA.servo.attach(
        PIN_A,
        SKYWALKER_MIN_US,
        SKYWALKER_MAX_US
    );

    chB.servo.attach(
        PIN_B,
        SKYWALKER_MIN_US,
        SKYWALKER_MAX_US
    );

    chC.servo.attach(PIN_C, MIN_US, MAX_US);
    chD.servo.attach(PIN_D, MIN_US, MAX_US);

    chA.rest = SKYWALKER_STOP_US;
    chB.rest = SKYWALKER_STOP_US;

    chC.rest = SIMONK_STOP;
    chD.rest = SIMONK_STOP;

    hardWrite(chA, SKYWALKER_STOP_US);
    hardWrite(chB, SKYWALKER_STOP_US);

    hardWrite(chC, SIMONK_ARM);
    hardWrite(chD, SIMONK_ARM);

    lastUpdateMs = millis();

    Serial.println("Motors initialized");
}

// ==================================================
// ОЖИДАНИЕ ESC
// ==================================================

void motorsWaitReady() {
    hardWrite(chA, SKYWALKER_STOP_US);
    hardWrite(chB, SKYWALKER_STOP_US);

    hardWrite(chC, SIMONK_ARM);
    hardWrite(chD, SIMONK_ARM);

    delay(3000);

    lastUpdateMs = millis();

    Serial.println("ESC ready wait complete");
}

// ==================================================
// АРМИНГ SIMONK
// ==================================================

void motorsArmSimonK() {
    Serial.println("SimonK: arming...");

    hardWrite(chC, SIMONK_ARM);
    hardWrite(chD, SIMONK_ARM);

    delay(2000);

    hardWrite(chC, SIMONK_STOP);
    hardWrite(chD, SIMONK_STOP);

    lastUpdateMs = millis();

    Serial.println("SimonK: ready");
}

// ==================================================
// АВАРИЙНЫЙ СТОП
// ==================================================

void motorsAllStop() {
    // Skywalker: минимальный газ
    hardWrite(chA, SKYWALKER_STOP_US);
    hardWrite(chB, SKYWALKER_STOP_US);

    // SimonK: стоп
    hardWrite(chC, SIMONK_STOP);
    hardWrite(chD, SIMONK_STOP);

    lastUpdateMs = millis();

    Serial.println("ALL: STOP");
}

// ==================================================
// УПРАВЛЕНИЕ A/B
// ==================================================

void motorSetBidir(char which, int value) {
    if (which == 'A') {
        setSkywalkerImpl(chA, value, "A");
    }
    else if (which == 'B') {
        setSkywalkerImpl(chB, value, "B");
    }
    else {
        Serial.println("Not a Skywalker motor");
    }
}

// ==================================================
// УПРАВЛЕНИЕ C/D
// ==================================================

void motorSetSimonK(char which, int value) {
    if (which == 'C') {
        setSimonKImpl(chC, value, "C");
    }
    else if (which == 'D') {
        setSimonKImpl(chD, value, "D");
    }
    else {
        Serial.println("Not a SimonK motor");
    }
}

// ==================================================
// ВСЕ МОТОРЫ
// ==================================================

void motorsSetAll(int value) {
    if (value == 0) {
        motorsAllStop();
        return;
    }

    if (value < MIN_US || value > MAX_US) {
        Serial.println("ALL: invalid range");
        return;
    }

    int sky = constrain(
        value,
        SKYWALKER_MIN_US,
        SKYWALKER_MAX_US
    );

    int simon = constrain(
        value,
        SIMONK_STOP,
        SIMONK_FULL
    );

    setTarget(chA, sky);
    setTarget(chB, sky);

    setTarget(chC, simon);
    setTarget(chD, simon);

    Serial.print("ALL: ");
    Serial.println(value);
}

// ==================================================
// РАМПА
// ==================================================

void motorsSetRamp(
    float upUsPerSec,
    float downUsPerSec
) {
    rampUp = upUsPerSec;
    rampDown = downUsPerSec;
}

// ==================================================
// ОБНОВЛЕНИЕ
// ==================================================

void motorsUpdate() {
    unsigned long now = millis();

    float dt =
        (float)(now - lastUpdateMs) / 1000.0f;

    lastUpdateMs = now;

    if (dt > RAMP_MAX_DT_S) {
        dt = RAMP_MAX_DT_S;
    }

    if (dt <= 0.0f) return;

    stepChannel(chA, dt);
    stepChannel(chB, dt);
    stepChannel(chC, dt);
    stepChannel(chD, dt);
}
