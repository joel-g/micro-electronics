# iRacing Dash parts and wiring

| Qty | Part | Notes |
| --- | --- | --- |
| 1 | [Hosyond 2.8-inch ESP32-S3](https://www.amazon.com/dp/B0FKG7WRWV) | 240 × 320 IPS, 16 MB flash, 8 MB PSRAM. PCB revision unknown. |
| 1 | USB-C data cable | USB power and telemetry from PC. Use the supplied cable or a slim USB-C plug. Some bulky plugs do not fit the [v5 enclosure](../../hardware/tft-esp32-28/README.md#v5-enclosure-fit-check). |
| 1 (optional) | [Fanatec mount assembly](../../hardware/tft-esp32-28/README.md) | See hardware guide for parts and fasteners. |

No external GPIO wiring. The [ES3C28P pin reference](https://github.com/Leshoraa/2.8_ESP32-S3Display)
maps ILI9341 CS to GPIO10, MOSI 11, SCK 12, MISO 13, DC 46 and backlight 45.
The display uses software reset. Touch, audio and SD are unused.
Check the pin map before substituting a different 2.8-inch module.

[Setup and tests](../README.md)
