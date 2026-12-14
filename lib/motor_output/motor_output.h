
#ifndef MOTOR_OUTPUT_H
#define MOTOR_OUTPUT_H

#include "mixer.h"

struct MotorCommands {
    int a = 0;
    int b = 0;
    int c = 0;
    int d = 0;
};

// Проценты -> микросекунды
MotorCommands motorOutputCompute(const MixerOutput& m);

// Применение команд к ESC
void motorOutputApply(const MixerOutput& m);

// Аварийный стоп
void motorOutputStop();

#endif
