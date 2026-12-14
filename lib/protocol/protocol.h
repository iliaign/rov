#ifndef PROTOCOL_H
#define PROTOCOL_H

#include <Arduino.h>
#include "axes.h"

class Protocol {
public:
    // ---- Конфигурация транспорта ----
    static constexpr uint32_t BAUD   = 9600;
    static constexpr int      RX_PIN = 16;

private:
    HardwareSerial* uart = nullptr;

    char   buffer[32];
    size_t bufferIndex = 0;

    bool parseLine(const char* line, Axes& axes);

public:
    void begin();
    bool poll(Axes& axes);
};

#endif