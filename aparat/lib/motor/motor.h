
#ifndef MOTOR_H
#define MOTOR_H

#include <Arduino.h>
#include <ESP32Servo.h>

// ==================================================
// ПИНЫ
// ==================================================


const int PIN_A = 19;  // Skywalker V2 40A
const int PIN_B = 26;  // Skywalker V2 40A
const int PIN_C = 25;  // SimonK
const int PIN_D = 21;  // SimonK

// ==================================================
// SKYwalker A/B
// ==================================================

#ifndef SKYWALKER_MIN_US
#define SKYWALKER_MIN_US 1000
#endif

#ifndef SKYWALKER_MAX_US
#define SKYWALKER_MAX_US 2000
#endif

#ifndef SKYWALKER_STOP_US
#define SKYWALKER_STOP_US SKYWALKER_MIN_US
#endif

// ==================================================
// ОБЩИЕ ЗНАЧЕНИЯ
// ==================================================

const int MIN_US = 1000;
const int MAX_US = 2000;

// Совместимость со старым кодом.
// Для Skywalker это НЕ нейтраль!
const int NEUTRAL = 1000;

// ==================================================
// SIMONK C/D
// ==================================================

const int SIMONK_ARM  = 1000;
const int SIMONK_STOP = 1060;
const int SIMONK_FULL = 1860;

// ==================================================
// РАМПЫ
// ==================================================

#ifndef RAMP_UP_US_PER_S
#define RAMP_UP_US_PER_S 600.0f
#endif

#ifndef RAMP_DOWN_US_PER_S
#define RAMP_DOWN_US_PER_S 1200.0f
#endif

#ifndef RAMP_MAX_DT_S
#define RAMP_MAX_DT_S 0.1f
#endif

// ==================================================
// API
// ==================================================

void motorsInit();
void motorsWaitReady();
void motorsArmSimonK();
void motorsAllStop();

// Старое имя сохранено ради совместимости.
// A/B теперь однонаправленные Skywalker.
void motorSetBidir(char which, int value);

void motorSetSimonK(char which, int value);

void motorsSetAll(int value);

void motorsSetRamp(float upUsPerSec, float downUsPerSec);

void motorsUpdate();

#endif
