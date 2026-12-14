#include "protocol.h"
#include <stdio.h>

// ======================================
// ИНИЦИАЛИЗАЦИЯ
// ======================================

void Protocol::begin() {
    uart = &Serial2;
    uart->begin(BAUD, SERIAL_8N1, RX_PIN);
    bufferIndex = 0;
}

// ======================================
// ПАРСИНГ "x,y,x2,y2"
// ======================================

bool Protocol::parseLine(const char* line, Axes& axes) {
    long nx, ny, nx2, ny2;
    int consumed = 0;

    if (sscanf(line, "%ld,%ld,%ld,%ld%n",
               &nx, &ny, &nx2, &ny2, &consumed) != 4 || consumed == 0) {
        return false;
    }
    if (line[consumed] != '\0') return false;

    if (nx  < 0 || nx  > 4095 ||
        ny  < 0 || ny  > 4095 ||
        nx2 < 0 || nx2 > 4095 ||
        ny2 < 0 || ny2 > 4095) {
        return false;
    }

    axes.setData((int)nx, (int)ny, (int)nx2, (int)ny2);
    return true;
}

// ======================================
// ЧТЕНИЕ UART
// ======================================

bool Protocol::poll(Axes& axes) {
    if (!uart) return false;

    bool received = false;
    while (uart->available()) {
        char c = uart->read();

        if (c == '\n') {
            if (bufferIndex > 0) {
                buffer[bufferIndex] = '\0';
                if (parseLine(buffer, axes)) received = true;
            }
            bufferIndex = 0;
        }
        else if (c != '\r') {
            if (bufferIndex < sizeof(buffer) - 1) {
                buffer[bufferIndex++] = c;
            } else {
                bufferIndex = 0;
            }
        }
    }
    return received;
}