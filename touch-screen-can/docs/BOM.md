# Touch Screen CAN bill of materials

Quantities are for one instrument.

| Item | Qty | Part | Notes |
| --- | --- | --- | --- |
| 1 | 1 | ESP32-S3 SuperMini, ESP32-S3FH4R2 | Blue development board with 4 MB flash, 2 MB PSRAM, and USB-C. |
| 2 | 1 | 2.8-inch TFT SPI 240×320 V1.2 | ILI9341 display and XPT2046-compatible resistive touch. The 14-pin header carries both interfaces. |
| 3 | 1 | 3.3 V Classic CAN transceiver module | TXD/RXD logic pins and CANH/CANL bus pins. An SN65HVD230-style module fits this interface. The fitted board's exact part number and termination are unrecorded. |
| 4 | 1 set | Header wiring and a twisted CAN pair | Split the display and touch clock and data-input connections as shown in the wiring diagram. Include the ECU ground reference. |
| 5 | 1 | USB-C data/power cable | Firmware upload, diagnostics, and USB-C power from a suitable regulated 5 V source. Exact cable and source models are unrecorded. |
| 6 | 0 or 1 | [Pololu D36V28F5, item 3782](https://www.pololu.com/product/3782), 5 V step-down regulator | Optional vehicle-power supply; omit when powering through USB-C from another suitable source. Fixed 5 V output; 5.3–50 V input; advertised typical maximum 3.2 A depends on input voltage and cooling. Owner identified this as the regulator used with the 2.8-inch screen. |
| 7 | 0 or 1 set | Fused vehicle-power wiring and regulator-to-USB-C power lead | Required with item 6. Connect switched vehicle power to VIN and regulated VOUT/GND to the ESP32 USB-C power input. Fuse rating, wire sizes, connector models, and cable assembly are unrecorded. |

Choose one power source at a time: an existing regulated USB-C supply, or the
optional D36V28F5 feeding the same ESP32 USB-C input. The regulator is not needed
for USB-powered use. See the [power connections](../README.md#power-options)
for regulator pin wiring and verification limits.

See the [wiring diagram](../README.md#wiring-diagram) and the
[vehicle connection notes](../../dual-gauge-can/docs/vehicle-connection.md)
for power and bus termination. With the TFT jumper J1 open, use 5 V at TFT
VCC and 3.3 V at the backlight enable and logic pins.
