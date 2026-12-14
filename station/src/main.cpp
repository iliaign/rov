#include <Arduino.h>

#ifndef PASWORD
#error "PASWORD не задан. Добавь -DPASWORD=... в secrets.ini"
#endif
#ifndef IDNETWORK
#error "IDNETWORK не задан. Добавь -DIDNETWORK=\\\"...\\\" в secrets.ini"
#endif

// Режим выбирается окружением PlatformIO (-DMODE_WEB или -DMODE_JOYSTICK).
const int PINS[4] = {34, 35, 32, 33};   // x, y, x2, y2
int v[4] = {2048, 2048, 2048, 2048};
unsigned long lastSend = 0;

#ifdef MODE_WEB
#include <WiFi.h>
#include <WebServer.h>
WebServer server(80);
unsigned long lastMsg = 0;
#endif

void setup() {
  Serial.begin(115200);
  Serial2.begin(9600, SERIAL_8N1, -1, 17);   // только TX = GPIO17
  Serial.printf("IDNETWORK=%s\n", IDNETWORK);

#ifdef MODE_WEB
  WiFi.softAP(IDNETWORK, "12345678");
  server.on("/joy", [] {
    v[0] = constrain(server.arg("x").toInt(),  0, 4095);
    v[1] = constrain(server.arg("y").toInt(),  0, 4095);
    v[2] = constrain(server.arg("x2").toInt(), 0, 4095);
    v[3] = constrain(server.arg("y2").toInt(), 0, 4095);
    lastMsg = millis();
    server.send(204);
  });
  server.begin();
  Serial.println(WiFi.softAPIP());
#endif
}

void loop() {
#ifdef MODE_WEB
  server.handleClient();
  if (millis() - lastMsg > 500)
    for (int i = 0; i < 4; i++) v[i] = 2048;
#else
  for (int i = 0; i < 4; i++) v[i] = analogRead(PINS[i]);
#endif

  if (millis() - lastSend < 50) return;
  lastSend = millis();

  char line[32];
  snprintf(line, sizeof(line), "%d,%d,%d,%d\n", v[0], v[1], v[2], v[3]);
  Serial2.print(line);
  Serial.print(line);
}