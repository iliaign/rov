#include <Arduino.h>
#include "protocol.h"
#include "axes.h"
#include "mixer.h"
#include "motor_output.h"
#include "motor.h"
#include "calibration.h"

// ======================================
// РЕЖИМ СБОРКИ (задаётся флагом -DRUN_MODE=N)
// ======================================
#define MODE_MOTOR_TEST     1
#define MODE_JOYSTICK_TEST  2
#define MODE_RELEASE        3

#ifndef RUN_MODE
#define RUN_MODE MODE_MOTOR_TEST   // по умолчанию: тест моторов с клавиатуры
#endif

// Ограничение мощности в микшере, % (флаг -DPOWER_LIMIT_PERCENT=N)
#ifndef POWER_LIMIT_PERCENT
#define POWER_LIMIT_PERCENT 15
#endif

// ======================================
// РЕЖИМ 1: ТЕСТ МОТОРОВ (ввод мкс с клавиатуры)
// ======================================
#if RUN_MODE == MODE_MOTOR_TEST

static void printHelp() {
    Serial.println();
    Serial.println("=== ТЕСТ МОТОРОВ ===");
    Serial.println("A 1500   - мотор A (bidir), мкс 1000..2000, 0 = нейтраль");
    Serial.println("B 1500   - мотор B (bidir)");
    Serial.println("C 1100   - мотор C (SimonK), 0 = стоп");
    Serial.println("D 1100   - мотор D (SimonK)");
    Serial.println("all 1500 - одно значение всем");
    Serial.println("s        - стоп всех");
    Serial.println("arm      - повторный арминг SimonK");
    Serial.println("h        - эта справка");
    Serial.println("Лимит мощности микшера здесь НЕ действует.");
    Serial.println();
}

static bool parseValue(const String& s, int& out) {
    String t = s;
    t.trim();
    if (t.length() == 0) return false;
    for (unsigned i = 0; i < t.length(); i++) {
        if (!isDigit(t[i])) return false;
    }
    out = t.toInt();
    return true;
}

static void handleCommand(String s) {
    s.trim();
    s.toUpperCase();
    if (s.length() == 0) return;

    if (s == "S" || s == "STOP") { motorsAllStop(); return; }
    if (s == "ARM")              { motorsArmSimonK(); return; }
    if (s == "H" || s == "?")    { printHelp(); return; }

    int v;
    if (s.startsWith("ALL")) {
        if (parseValue(s.substring(3), v)) motorsSetAll(v);
        else Serial.println("Ошибка: all <мкс>");
        return;
    }

    char which = s[0];
    if (which >= 'A' && which <= 'D') {
        if (!parseValue(s.substring(1), v)) {
            Serial.println("Ошибка: <мотор> <мкс>");
            return;
        }
        if (which == 'A' || which == 'B') motorSetBidir(which, v);
        else                              motorSetSimonK(which, v);
        return;
    }

    Serial.println("Неизвестная команда (h - справка)");
}

void setup() {
    Serial.begin(115200);
    motorsInit();
    motorsWaitReady();
    motorsArmSimonK();
    printHelp();
}

void loop() {
    motorsUpdate();              // <-- ИСПРАВЛЕНО: двигает cur к target с рампой
    if (Serial.available()) {
        String line = Serial.readStringUntil('\n');
        handleCommand(line);
    }
}

// ======================================
// РЕЖИМ 2: ТЕСТ ДЖОЙСТИКА (моторы НЕ трогаются)
// ======================================
#elif RUN_MODE == MODE_JOYSTICK_TEST

Protocol       protocol;
Axes           axes;
Mixer          mixer;
AxisCalibrator calib;

static unsigned long lastPrint = 0;
static const unsigned long PRINT_PERIOD_MS = 500;

// Для вывода: 0 -> реальное значение "стопа"/нейтрали
static int shownUs(int us, int zeroValue) { return us == 0 ? zeroValue : us; }

void setup() {
    Serial.begin(115200);
    protocol.begin();
    mixer.setPowerLimit(POWER_LIMIT_PERCENT);

    Serial.println("=== ТЕСТ ДЖОЙСТИКА (моторы отключены) ===");
    Serial.printf("Лимит мощности: %d%%\n", (int)POWER_LIMIT_PERCENT);
    Serial.println("Калибровка нуля 3 сек, не трогай стики...");
    calib.start();
}

void loop() {
    bool got = protocol.poll(axes);

    // ---- Калибровка ----
    if (!calib.isFinished()) {
        if (got) calib.addSample(axes.getData());
        if (calib.update()) {
            mixer.setCenter(calib.getX(), calib.getY(), calib.getX2(), calib.getY2());
            Serial.print("Калибровка ");
            Serial.print(calib.isValid() ? "OK" : "НЕ УДАЛАСЬ (центр 2048)");
            Serial.print(", сэмплов: ");
            Serial.print(calib.getSamples());
            Serial.print(", центры X/Y/X2/Y2: ");
            Serial.print(calib.getX());  Serial.print('/');
            Serial.print(calib.getY());  Serial.print('/');
            Serial.print(calib.getX2()); Serial.print('/');
            Serial.println(calib.getY2());
        }
        return;
    }

    // ---- Вывод ----
    if (millis() - lastPrint < PRINT_PERIOD_MS) return;
    lastPrint = millis();

    Axes::Data    d = axes.getData();
    Normalized    n = mixer.normalize(d);
    MixerOutput   m = mixer.mix(d);
    MotorCommands c = motorOutputCompute(m);

    Serial.printf("RAW  x=%4d y=%4d x2=%4d y2=%4d\n", d.x, d.y, d.x2, d.y2);
    Serial.printf("AXES x=%+4.0f%% y=%+4.0f%% x2=%+4.0f%% y2=%+4.0f%%\n",
                  n.x * 100, n.y * 100, n.x2 * 100, n.y2 * 100);
    Serial.printf("MIX  C=%5.1f%% (%4d us)  D=%5.1f%% (%4d us)  "
                  "A=%+6.1f%% (%4d us)  B=%+6.1f%% (%4d us)\n",
                  m.thrustC, shownUs(c.c, SIMONK_STOP),
                  m.thrustD, shownUs(c.d, SIMONK_STOP),
                  m.vertA,   shownUs(c.a, NEUTRAL),
                  m.vertB,   shownUs(c.b, NEUTRAL));
    Serial.println();
}

// ======================================
// РЕЖИМ 3: РАБОЧИЙ (управление моторами с джойстика)
// ======================================
#elif RUN_MODE == MODE_RELEASE

Protocol       protocol;
Axes           axes;
Mixer          mixer;
AxisCalibrator calib;

static const unsigned long RX_TIMEOUT_MS = 2500;
static unsigned long lastRx = 0;
static bool failsafe = false;

void setup() {
    Serial.begin(115200);
    motorsInit();
    motorsWaitReady();
    motorsArmSimonK();

    protocol.begin();
    mixer.setPowerLimit(POWER_LIMIT_PERCENT);
    Serial.printf("Лимит мощности: %d%%\n", (int)POWER_LIMIT_PERCENT);

    Serial.println("Калибровка нуля 3 сек, не трогай стики...");
    calib.start();
    lastRx = millis();
}

void loop() {
    motorsUpdate();              // <-- ИСПРАВЛЕНО: всегда в начале, до любых return

    bool got = protocol.poll(axes);
    if (got) {
        lastRx = millis();
        if (failsafe) {
            failsafe = false;
            Serial.println("Связь восстановлена");
        }
    }

    // ---- Калибровка: моторы стоят ----
    if (!calib.isFinished()) {
        if (got) calib.addSample(axes.getData());
        if (calib.update()) {
            mixer.setCenter(calib.getX(), calib.getY(), calib.getX2(), calib.getY2());
            if (calib.isValid()) {
                Serial.printf("Калибровка OK, центры: %d/%d/%d/%d\n",
                              calib.getX(), calib.getY(), calib.getX2(), calib.getY2());
            } else {
                Serial.println("Калибровка НЕ УДАЛАСЬ (нет данных или стик не в центре), центр 2048");
            }
            motorOutputStop();
        }
        return;
    }

    // ---- Работа ----
    if (got) {
        motorOutputApply(mixer.mix(axes.getData()));
    }

    // ---- Failsafe: нет связи, всё в стоп (один раз) ----
    if (!failsafe && millis() - lastRx > RX_TIMEOUT_MS) {
        failsafe = true;
        Serial.println("FAILSAFE: нет связи");
        motorOutputStop();
    }
}

#else
#error "Неизвестный RUN_MODE"
#endif