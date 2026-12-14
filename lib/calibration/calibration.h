#ifndef CALIBRATION_H
#define CALIBRATION_H

#include <Arduino.h>
#include "axes.h"

// Усредняет положение осей за заданное время (стики должны быть отпущены)
class AxisCalibrator {
public:
    static constexpr unsigned long DURATION_MS = 3000;
    static constexpr int MIN_SAMPLES = 5;
    // Допустимый разброс центра, иначе считаем калибровку неудачной
    static constexpr int CENTER_MIN = 1500;
    static constexpr int CENTER_MAX = 2600;

    void start() {
        startMs = millis();
        sumX = sumY = sumX2 = sumY2 = 0;
        samples = 0;
        finished = false;
        valid = false;
    }

    // Вызывать на каждый принятый пакет. true = калибровка завершена
    void addSample(const Axes::Data& d) {
        if (finished) return;
        sumX += d.x; sumY += d.y; sumX2 += d.x2; sumY2 += d.y2;
        samples++;
    }

    // Вызывать в loop(). true в момент завершения
    bool update() {
        if (finished) return false;
        if (millis() - startMs < DURATION_MS) return false;

        finished = true;
        if (samples >= MIN_SAMPLES) {
            cx  = sumX  / samples;
            cy  = sumY  / samples;
            cx2 = sumX2 / samples;
            cy2 = sumY2 / samples;
            valid = inRange(cx) && inRange(cy) && inRange(cx2) && inRange(cy2);
        }
        if (!valid) { cx = cy = cx2 = cy2 = 2048; }
        return true;
    }

    bool isFinished() const { return finished; }
    bool isValid()    const { return valid; }
    int  getSamples() const { return (int)samples; }
    int  getX()  const { return cx; }
    int  getY()  const { return cy; }
    int  getX2() const { return cx2; }
    int  getY2() const { return cy2; }

private:
    static bool inRange(long v) { return v >= CENTER_MIN && v <= CENTER_MAX; }

    unsigned long startMs = 0;
    long sumX = 0, sumY = 0, sumX2 = 0, sumY2 = 0;
    long samples = 0;
    bool finished = false;
    bool valid = false;
    int cx = 2048, cy = 2048, cx2 = 2048, cy2 = 2048;
};

#endif