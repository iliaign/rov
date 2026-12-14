#ifndef AXES_H
#define AXES_H

#include <Arduino.h>

class Axes {
public:
    struct Data {
        int x  = 2048;
        int y  = 2048;
        int x2 = 2048;
        int y2 = 2048;
    };

private:
    Data values;

public:
    void setData(int x, int y, int x2, int y2) {
        values.x  = x;
        values.y  = y;
        values.x2 = x2;
        values.y2 = y2;
    }

    Data getData() const { return values; }

    int getX()  const { return values.x;  }
    int getY()  const { return values.y;  }
    int getX2() const { return values.x2; }
    int getY2() const { return values.y2; }
};

#endif