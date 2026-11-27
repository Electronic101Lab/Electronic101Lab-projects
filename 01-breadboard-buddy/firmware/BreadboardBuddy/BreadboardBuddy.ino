/*
  Breadboard Buddy Rev. A - firmware de demostración (Electronic101Lab)

  Semáforo con los 3 LED del módulo:
    - BTN1 cambia el modo (semáforo -> parpadeo -> carrera -> semáforo ...)
    - BTN2 pausa / sigue
    - El potenciómetro (POT) cambia la velocidad (100 ms a 2 s por paso)

  Conexión del header J1 del módulo (pin del módulo -> pin de la placa):
    1 GND -> GND
    2 VCC -> 5V en Arduino Uno R3 / UNO R4, 3V3 en ESP32 / UNO Q
    3 LED_R, 4 LED_Y, 5 LED_G, 6 BTN1, 7 BTN2, 8 POT -> según la tabla de abajo

  Los LED encienden con HIGH (cada uno tiene su resistencia de 470 ohm a GND en el módulo).
  Los pulsadores van a GND: se usa INPUT_PULLUP (pulsado = LOW).
*/

#if defined(ARDUINO_ARCH_ESP32)
  // ESP32 genérico (DevKit). OJO: el ESP32 genérico NO define LED_BUILTIN.
  const uint8_t PIN_LED_R = 25;
  const uint8_t PIN_LED_Y = 26;
  const uint8_t PIN_LED_G = 27;
  const uint8_t PIN_BTN1  = 32;
  const uint8_t PIN_BTN2  = 33;
  const uint8_t PIN_POT   = 34;     // ADC1, solo entrada: sirve para el potenciómetro
  const int     ADC_MAX   = 4095;   // 12 bits
  #define NOMBRE_PLACA "ESP32"
#elif defined(ARDUINO_ARCH_RENESAS) || defined(ARDUINO_ARCH_RENESAS_UNO)
  // Arduino UNO R4 (Minima / WiFi): 5 V, máximo 8 mA por pin -> por eso 470 ohm en el módulo
  const uint8_t PIN_LED_R = 9;
  const uint8_t PIN_LED_Y = 10;
  const uint8_t PIN_LED_G = 11;
  const uint8_t PIN_BTN1  = 2;
  const uint8_t PIN_BTN2  = 3;
  const uint8_t PIN_POT   = A0;
  const int     ADC_MAX   = 1023;   // analogRead() de 10 bits por defecto
  #define NOMBRE_PLACA "UNO R4"
#elif defined(ARDUINO_ARCH_ZEPHYR)
  // Arduino UNO Q (lado microcontrolador, núcleo Zephyr): lógica de 3,3 V
  const uint8_t PIN_LED_R = 9;
  const uint8_t PIN_LED_Y = 10;
  const uint8_t PIN_LED_G = 11;
  const uint8_t PIN_BTN1  = 2;
  const uint8_t PIN_BTN2  = 3;
  const uint8_t PIN_POT   = A0;
  const int     ADC_MAX   = 1023;
  #define NOMBRE_PLACA "UNO Q"
#elif defined(ARDUINO_ARCH_AVR)
  // Arduino Uno R3 (ATmega328P), 5 V
  const uint8_t PIN_LED_R = 9;
  const uint8_t PIN_LED_Y = 10;
  const uint8_t PIN_LED_G = 11;
  const uint8_t PIN_BTN1  = 2;
  const uint8_t PIN_BTN2  = 3;
  const uint8_t PIN_POT   = A0;
  const int     ADC_MAX   = 1023;
  #define NOMBRE_PLACA "Uno AVR"
#else
  #error "Placa no prevista: agrega sus pines en BreadboardBuddy.ino"
#endif

enum Modo { SEMAFORO = 0, PARPADEO = 1, CARRERA = 2, NUM_MODOS = 3 };

Modo modo = SEMAFORO;
bool pausa = false;
uint8_t paso = 0;
unsigned long tPaso = 0;

// Antirrebote simple: devuelve true una sola vez por cada pulsación (flanco HIGH -> LOW)
struct Boton {
  uint8_t pin;
  bool estable;
  bool ultimo;
  unsigned long tCambio;
};
Boton btn1 = {PIN_BTN1, HIGH, HIGH, 0};
Boton btn2 = {PIN_BTN2, HIGH, HIGH, 0};

bool pulsado(Boton &b) {
  bool lectura = digitalRead(b.pin);
  if (lectura != b.ultimo) {
    b.ultimo = lectura;
    b.tCambio = millis();
  }
  if (millis() - b.tCambio > 30 && lectura != b.estable) {
    b.estable = lectura;
    return b.estable == LOW;
  }
  return false;
}

void leds(bool r, bool y, bool g) {
  digitalWrite(PIN_LED_R, r ? HIGH : LOW);
  digitalWrite(PIN_LED_Y, y ? HIGH : LOW);
  digitalWrite(PIN_LED_G, g ? HIGH : LOW);
}

unsigned long periodo() {
  long v = analogRead(PIN_POT);                 // 0 .. ADC_MAX
  return 100 + (unsigned long)(v * 1900L / ADC_MAX);   // 100 ms .. 2000 ms
}

void mostrar() {
  switch (modo) {
    case SEMAFORO: {                            // rojo (2 pasos) -> verde (2 pasos) -> amarillo (1 paso)
      static const uint8_t sec[5] = {0, 0, 2, 2, 1};
      uint8_t c = sec[paso % 5];
      leds(c == 0, c == 1, c == 2);
      break;
    }
    case PARPADEO:
      leds(paso % 2 == 0, paso % 2 == 0, paso % 2 == 0);
      break;
    case CARRERA: {                             // R -> Y -> G -> Y -> R ...
      static const uint8_t sec[4] = {0, 1, 2, 1};
      uint8_t c = sec[paso % 4];
      leds(c == 0, c == 1, c == 2);
      break;
    }
    default:
      break;
  }
}

void setup() {
  pinMode(PIN_LED_R, OUTPUT);
  pinMode(PIN_LED_Y, OUTPUT);
  pinMode(PIN_LED_G, OUTPUT);
  pinMode(PIN_BTN1, INPUT_PULLUP);
  pinMode(PIN_BTN2, INPUT_PULLUP);
#ifdef LED_BUILTIN
  pinMode(LED_BUILTIN, OUTPUT);                 // latido en la placa (si la placa lo define)
#endif
  Serial.begin(115200);
  Serial.print("Breadboard Buddy Rev A en ");
  Serial.println(NOMBRE_PLACA);
  mostrar();
}

void loop() {
  if (pulsado(btn1)) {
    modo = (Modo)((modo + 1) % NUM_MODOS);
    paso = 0;
    Serial.print("Modo: ");
    Serial.println(modo == SEMAFORO ? "semaforo" : modo == PARPADEO ? "parpadeo" : "carrera");
    mostrar();
  }
  if (pulsado(btn2)) {
    pausa = !pausa;
    Serial.println(pausa ? "Pausa" : "Sigue");
  }
  if (!pausa && millis() - tPaso >= periodo()) {
    tPaso = millis();
    paso++;
    mostrar();
#ifdef LED_BUILTIN
    digitalWrite(LED_BUILTIN, (paso % 2) ? HIGH : LOW);
#endif
  }
}
