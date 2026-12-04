# Security Policy & Threat Model

## Hardware & Electrical Safeguards
- **ADC Over-Voltage Clamping:** Dual 10kΩ/20kΩ voltage dividers limit ACS712 5V outputs to ≤3.33V on ESP32 GPIO 34 and GPIO 35.
- **Fail-Safe Tamper Loop:** GPIO 14 uses an internal pull-up resistor (`INPUT_PULLUP`) in an Active-LOW configuration so any severed tamper wire immediately triggers an alert.

## Cyber & Telemetry Safeguards
- **Credential Hygiene:** Wi-Fi credentials are isolated in `firmware/secrets.h` (git-ignored) and templated via `firmware/secrets.example.h`.
- **XSS Prevention:** The GridGuard web dashboard validates all numeric sensor payloads and renders log strings via safe DOM APIs without `eval()` or raw HTML injection.
