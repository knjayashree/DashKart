// Untested starter: ESP32 + MFRC522. SS=5, RST=22.
#include <WiFi.h>
#include <HTTPClient.h>
#include <SPI.h>
#include <MFRC522.h>

MFRC522 rfid(5, 22);

void setup() {
  SPI.begin();
  rfid.PCD_Init();
  WiFi.begin("YOUR_WIFI", "YOUR_PASSWORD");
  while (WiFi.status() != WL_CONNECTED) delay(500);
}

void loop() {
  if (!rfid.PICC_IsNewCardPresent() || !rfid.PICC_ReadCardSerial()) return;
  String tag;
  for (byte i = 0; i < rfid.uid.size; i++) {
    if (rfid.uid.uidByte[i] < 16) tag += "0";
    tag += String(rfid.uid.uidByte[i], HEX);
  }
  tag.toUpperCase();
  HTTPClient http;
  http.begin("http://YOUR_PC_IP:5000/scan");
  http.addHeader("Content-Type", "application/json");
  http.POST("{\"tag\":\"" + tag + "\"}");
  http.end();
  rfid.PICC_HaltA();
  delay(1000);
}
