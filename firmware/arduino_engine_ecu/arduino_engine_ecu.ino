// Simulated engine ECU: Arduino UNO + MCP2515.
// Libraries: "mcp2515" (autowp) and "DHT sensor library" (Adafruit).
// Wiring: CS=D10, MOSI=D11, MISO=D12, SCK=D13, DHT11 data=D2, pot wiper=A0.
#include <SPI.h>
#include <mcp2515.h>
#include <DHT.h>

// ---- Configuration: match these to your hardware ----
const uint8_t CAN_CS_PIN = 10, DHT_PIN = 2, POT_PIN = A0;
const CAN_CLOCK CRYSTAL = MCP_8MHZ;        // read the crystal: 8 or 16 MHz
const CAN_SPEED BITRATE = CAN_500KBPS;
const unsigned long TX_INTERVAL_MS = 100;  // keep well below the Pi timeout
const unsigned long DHT_INTERVAL_MS = 2000;
const bool SIMULATE_TEMPERATURE = false;   // true = no DHT11 needed
const uint16_t IDLE_RPM = 800, MAX_RPM = 6500;

const int16_t TEMP_INVALID = 0x7FFF;
const uint8_t ST_RUNNING = 0x01, ST_SENSOR_FAULT = 0x02, ST_TEMP_SIMULATED = 0x04;

MCP2515 can(CAN_CS_PIN);
DHT dht(DHT_PIN, DHT11);
int16_t tempX10 = TEMP_INVALID;
uint16_t counter = 0, txErrors = 0, sensorErrors = 0;
unsigned long lastTx = 0, lastDht = 0;
uint8_t consecutiveTxErrors = 0;

bool initCan() {
  if (can.reset() != MCP2515::ERROR_OK) return false;
  if (can.setBitrate(BITRATE, CRYSTAL) != MCP2515::ERROR_OK) return false;
  return can.setNormalMode() == MCP2515::ERROR_OK;
}

void putU16(uint8_t *p, uint16_t v) { p[0] = v >> 8; p[1] = v & 0xFF; }  // big-endian

void readTemperature() {
  if (SIMULATE_TEMPERATURE) { tempX10 = 300; return; }
  float t = dht.readTemperature();
  if (isnan(t)) { tempX10 = TEMP_INVALID; sensorErrors++; }
  else tempX10 = (int16_t)(t * 10);
}

bool send(struct can_frame &f) {
  if (can.sendMessage(&f) == MCP2515::ERROR_OK) { consecutiveTxErrors = 0; return true; }
  txErrors++;
  consecutiveTxErrors++;
  return false;
}

void setup() {
  Serial.begin(115200);
  SPI.begin();
  dht.begin();
  while (!initCan()) { Serial.println(F("CAN init failed, retrying")); delay(1000); }
  delay(1000);  // DHT11 settling time
  readTemperature();
}

void loop() {
  unsigned long now = millis();
  if (now - lastDht >= DHT_INTERVAL_MS) { lastDht = now; readTemperature(); }
  if (now - lastTx < TX_INTERVAL_MS) return;
  lastTx = now;

  uint8_t throttle = map(analogRead(POT_PIN), 0, 1023, 0, 100);
  uint16_t rpm = map(throttle, 0, 100, IDLE_RPM, MAX_RPM);  // simulated RPM

  uint8_t status = ST_RUNNING;
  if (tempX10 == TEMP_INVALID) status |= ST_SENSOR_FAULT;
  if (SIMULATE_TEMPERATURE) status |= ST_TEMP_SIMULATED;

  struct can_frame engine = {};
  engine.can_id = 0x100;
  engine.can_dlc = 8;
  putU16(&engine.data[0], rpm);
  putU16(&engine.data[2], (uint16_t)tempX10);
  engine.data[4] = throttle;
  engine.data[5] = status;
  putU16(&engine.data[6], counter++);
  send(engine);

  if (counter % 10 == 0) {  // diagnostic frame at 1/10 of the engine rate
    struct can_frame diag = {};
    diag.can_id = 0x200;
    diag.can_dlc = 8;
    diag.data[0] = (status & ST_SENSOR_FAULT) ? 1 : 0;
    putU16(&diag.data[1], txErrors);
    putU16(&diag.data[3], sensorErrors);
    send(diag);
  }

  if (consecutiveTxErrors >= 20) {  // e.g. bus-off or wiring fault
    Serial.println(F("Repeated TX errors, resetting CAN"));
    initCan();
    consecutiveTxErrors = 0;
  }
}
