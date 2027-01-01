# Micro-electronics

ESP32-S3 firmware and hardware documentation for gauge displays.
Choose a project for its wiring, controls, calibration, and test results.

| Project | Hardware and features | Parts |
| --- | --- | --- |
| [iRacing Dash](iracing-dash/README.md) | USB shift lights and gear indicator for the integrated Fanatec display. [SimHub setup](iracing-dash/docs/SIMHUB.md) | [BOM](iracing-dash/docs/BOM.md) |
| [Round Touch CAN — planned](round-touch-can/README.md) | Compact 1.85-inch integrated round touchscreen CAN engine gauge; hardware and firmware planning only. | [Planned BOM](round-touch-can/docs/BOM.md) |
| [Touch Screen CAN](touch-screen-can/README.md) | One 2.8-inch touchscreen with two configurable Link Generic Dash gauges and a bench demo mode. | [BOM](touch-screen-can/docs/BOM.md) |
| [Dual Gauge CAN](dual-gauge-can/README.md) | Two displays with configurable horizon, compass, and engine-data faces for a Link ECU using Generic Dash CAN. | [BOM](dual-gauge-can/docs/BOM.md) |
| [Dual Gauge with Buttons](dual-gauge-with-buttons/README.md) | Two displays run the horizon and compass together, with independent buttons for display modes, re-centering, and calibration. | [BOM](dual-gauge-with-buttons/docs/BOM.md) |
| [Original Dual Gauge prototype](dual-gauge/README.md) | Two continuously updating displays for horizon and compass, without buttons or CAN; preserved development prototype. | [BOM](dual-gauge/docs/BOM.md) |
| [Compass & Horizon](compass-horizon/README.md) | One display switches between the compass and artificial horizon with a button. | [BOM](compass-horizon/docs/BOM.md) |
| [Standalone compass](compass/README.md) | One GC9A01 display and a QMC5883P magnetometer. | [BOM](compass/docs/BOM.md) |
| [Attitude indicator](attitude-indicator/README.md) | One GC9A01 display and an MPU-6050 accelerometer/gyroscope. | [BOM](attitude-indicator/docs/BOM.md) |

See [firmware releases](RELEASES.md) for the current versions and tags.

## Shared hardware

The [2.8-inch TFT with integrated ESP32](hardware/tft-esp32-28/README.md)
has a [verified v5 enclosure](hardware/tft-esp32-28/README.md#v5-enclosure-fit-check)
and an upright Fanatec mount with four arm options. Use the supplied USB-C
cable or a slim plug. Some bulky connectors do not fit.
The integrated board uses a different mounting pattern from the standalone CR-V touchscreen.

The [dual-gauge enclosure](hardware/dual-gauge-enclosure/README.md) fits the two-display
assembly for both Dual Gauge CAN and Dual Gauge with Buttons. Its guide covers
printable STLs, print orientation, fasteners, and fit checks.

The [CR-V touchscreen enclosure](hardware/crv-tft-enclosure/README.md) and
[AMPS clock replacement insert](hardware/crv-clock-insert/README.md) provide the
2.8-inch display housing, adjustable mounting, rear connector passage, and
print and assembly instructions.

The [Nilight five-switch wedge](hardware/nilight-switch-enclosure/README.md)
mounts below the CR-V display with the flat side up, a removable metal
faceplate and a 10 mm left-side wiring exit.

## Build and upload

1. Install [PlatformIO Core](https://docs.platformio.org/en/latest/core/installation/index.html)
   or open the PlatformIO terminal in VS Code.
2. Clone the full repository and enter the firmware directory for your hardware.
   Check its wiring and, for Dual Gauge CAN, its
   [instrument configuration](dual-gauge-can/docs/configuration.md).
3. Build the project, connect the ESP32 with a USB data cable, and find its port:

   ```sh
   pio run
   pio device list
   ```

4. Replace `YOUR_PORT` with the port shown for your board and upload:

   ```sh
   pio run -t upload --upload-port YOUR_PORT
   pio device monitor --port YOUR_PORT --baud 115200
   ```

Close serial monitors before uploading or using the project capture tools. The
Python serial helpers use `pyserial` and POSIX serial controls on macOS and Linux.
The PlatformIO Core installer supplies a Python environment with `pyserial`, or
you can install it in your own Python environment with
`python -m pip install pyserial`.

## Shared firmware libraries

The projects use local PlatformIO libraries in [shared](shared). The round and
touchscreen CAN firmwares use [GaugeCan](shared/GaugeCan) for the receiver,
decoder, engine readings, and demo data. Each firmware supplies its own CAN and
display settings. [IndexedFramebuffer](shared/IndexedFramebuffer) owns the
round gauges' indexed tiles and provides the RGB565 rectangle writer used by
both display types. The touchscreen buffers individual reading fields.

The [GitHub Actions workflow](.github/workflows/indexed-framebuffer.yml) builds
all eight firmware projects, the original dual-gauge debug build, and the two listen-only CAN configurations. The
project verification sections cover native tests and checks that require
physical hardware.

## Contributions

For a bug report or pull request, include the project and firmware version, your
board and modules, the steps to reproduce or verify the behavior, and any relevant
serial output. Identify which checks ran on hardware.

## License

Original code and technical documentation are licensed under the
[MIT License](LICENSE). Photographs, videos, and branding are excluded.
Dependencies retain their own licenses. See the [licensing scope](LICENSING.md).
