# Touch Screen CAN v1.1.1

[Release notes for v1.1.1](../RELEASES.md#touch-screen-can)

Single-screen Link Generic Dash instrument for an ESP32-S3 SuperMini
(ESP32-S3FH4R2, 4 MB flash), an ILI9341 240×320 SPI display with XPT2046 resistive
touch, and a 3.3 V CAN transceiver. It uses [GaugeCan](../shared/GaugeCan)
for the same CAN reception, decoding, and engine-reading logic as
[Dual Gauge CAN](../dual-gauge-can/README.md). This project supplies its
[instrument settings](include/instrument_config.h). Build from the full repository.

[Bill of materials](docs/BOM.md) · [Wiring diagram](#wiring-diagram) ·
[CR-V enclosure](../hardware/crv-tft-enclosure/README.md) ·
[v1.1.0 release notes](docs/release-v1.1.0.md) ·
[v1.0.0 release notes](docs/release-v1.0.0.md)

<img src="docs/demo_mode.jpg" width="480" alt="Touch Screen CAN on the bench showing simulated intake air and coolant temperatures in demo mode">

## Wiring

| Module pin | ESP32 or vehicle connection |
| --- | --- |
| TFT VCC | ESP32 board 5V rail, with TFT J1 open, for either power option below. Verify the board's 5V rail first. |
| TFT GND | GND |
| TFT CS | GPIO10 |
| TFT RESET | GPIO12 |
| TFT DC | GPIO11 |
| TFT SDI (MOSI), T_DIN | GPIO9, shared |
| TFT SCK, T_CLK | GPIO8, shared |
| TFT LED | 3V3 for always-on backlight on the V1.2 breakout |
| TFT T_CS | GPIO7 |
| TFT T_DO | GPIO13 |
| TFT SDO (MISO), T_IRQ, SD_* | Open |
| CAN transceiver TXD / CTX | GPIO5 (ESP32 output) |
| CAN transceiver RXD / CRX | GPIO6 (ESP32 input) |
| CAN transceiver VCC | 3V3, for a 3.3 V transceiver |
| CAN transceiver GND | ESP32 GND and ECU CAN ground reference |
| CANH / CANL | ECU CAN-H / CAN-L via twisted pair |

See the [vehicle connection notes](../dual-gauge-can/docs/vehicle-connection.md)
for termination and vehicle power. This pinout assumes a transceiver with TXD
and RXD logic pins.

### Power options

Power the ESP32 through its **USB-C connector** using either a suitable regulated
5 V USB supply or the optional [Pololu D36V28F5, item 3782](https://www.pololu.com/product/3782).
The display and CAN connections above remain the same for either option.
The external regulator is optional; users choosing USB-C power from an existing
supply can omit it and its vehicle-input wiring.

For the optional vehicle-powered arrangement:

| From | To |
| --- | --- |
| Fused, ignition-switched vehicle +12 V | D36V28F5 VIN |
| Vehicle ground | D36V28F5 input GND |
| D36V28F5 VOUT (regulated 5 V) | ESP32 USB-C VBUS through a suitable USB-C power lead |
| D36V28F5 output GND | ESP32 USB-C ground through the same lead |
| D36V28F5 EN | Leave unconnected; regulator is enabled by default |
| D36V28F5 PG | Leave unconnected; optional power-good output is unused |

Use the regulator's printed pin labels, and verify its output is 5 V before
connecting the ESP32. Retain the common ESP32/transceiver/ECU ground reference.
Do not connect vehicle 12 V to the ESP32, TFT, or CAN transceiver, or connect the
regulator's 5 V output to a 3V3 pin. Use one power source at a time; disconnect
the regulator's USB-C lead before connecting a computer for upload or diagnostics.

Pololu specifies a 5.3–50 V input range and a typical maximum output current of
3.2 A, dependent on input voltage and cooling. This rating alone does not qualify
the complete assembly for vehicle transients. The owner identified this regulator
as the model used with the 2.8-inch screen; the original hookup, fuse/wire
specifications, enclosed thermal performance, and vehicle transient protection
have not been recorded or independently verified. The table documents the
USB-C-fed arrangement for reproduction.

### Wiring diagram

```mermaid
flowchart LR
    usb["Regulated 5V USB supply"] --> choice["Choose one power source"]
    vehicle["Fused switched vehicle +12V"] -->|"VIN"| regulator["Optional Pololu D36V28F5"]
    regulator -->|"VOUT: 5V USB power lead"| choice
    choice -->|"USB-C power input"| esp["ESP32-S3 SuperMini"]
    esp -->|"5V → VCC, J1 open"| screen["ILI9341 TFT"]
    esp -->|"3V3 → LED"| screen
    esp -->|"GPIO10 → CS, GPIO11 → DC, GPIO12 → RESET"| screen
    esp -->|"GPIO8 → SCK, GPIO9 → SDI"| screen
    esp -->|"GPIO8 → T_CLK, GPIO9 → T_DIN, GPIO7 → T_CS"| touch["XPT2046 touch on TFT board"]
    touch -->|"T_DO → GPIO13"| esp
    esp -->|"GPIO5 → TXD, 3V3 → VCC"| can["3.3 V CAN transceiver"]
    can -->|"RXD → GPIO6"| esp
    can ---|"CANH and CANL, twisted pair"| ecu["Link MonsoonX"]
    esp --- ground["Common ground"]
    screen --- ground
    can --- ground
    ecu --- ground
    vehicle --- ground
    regulator --- ground
```

## Build and use

From this directory, run `pio run`, then
`pio run -t upload --upload-port YOUR_PORT`. Open a 115200-baud serial monitor
for CAN status and touch diagnostics. Use `j` to list observed CAN IDs and
Link mux snapshots. Send `c` to restart touch calibration.

At power-up, a Honda H splash fades out before the gauges appear. Set
`instrumentConfig::showHondaSplash` to `false` in
[`include/instrument_config.h`](include/instrument_config.h), then rebuild and
upload to start directly on the gauges or first-run calibration.

At first boot, tap and release the three crosshairs. Tap anywhere on the gauge
screen to open the menu, then tap the **LEFT** or **RIGHT** cell next to a gauge
to assign it to that side. Tap **DONE** to return to the two gauges. Either side
can show the same gauge.

Flash storage remembers both assignments and calibration.
The default pair is coolant on the left and RPM on the right. Updating from
the single-gauge firmware keeps the old gauge on the left and defaults the right
to RPM (coolant if the saved gauge was RPM). To repeat calibration, choose
**CALIBRATE** from the menu.

The five options are coolant temperature, RPM, boost (MAP minus barometric
pressure), ECU supply voltage, and intake air temperature.
The gauge distinguishes waiting, stale, and invalid readings.
The RPM bar changes from blue at zero to green at 900 RPM, then through
yellow to red at 6,500 RPM. The red **LIMIT** label appears at or above
6,500 RPM. Set `instrumentConfig::rpmIdle` and `instrumentConfig::rpmLimit`
in [`include/instrument_config.h`](include/instrument_config.h) to change
the idle and redline points, then rebuild and upload.

### Demo mode

On the bench, tap anywhere on the gauge screen, tap **DEMO OFF** to turn it on,
then tap **DONE**.
The gauges use the same changing sample readings as Dual Gauge CAN and show
**DEMO / SIMULATED** in orange. Tap **DEMO ON** in the menu to return to live
readings, or send `d` over USB serial to toggle the source directly. The
`GAUGE` serial lines identify each side, source, and displayed value.

Demo mode starts off after every reboot. CAN reception continues in the
configured mode, with simulated values kept separate. When you exit demo mode,
the display waits for fresh ECU readings.

The default CAN settings match the working CR-V and Link MonsoonX setup.
The receiver uses Classic CAN at 500 kbit/s with standard ID 1000. It
acknowledges valid CAN traffic and sends no application messages. Use
`pio run -e listen-only -t upload --upload-port YOUR_PORT` for passive monitoring
when another node already acknowledges the ECU.

## Bench verification

Both PlatformIO environments compile. The normal build was flashed and verified
over USB on the 4 MB / 2 MB SuperMini. It initialized SPI and settings storage,
entered touch calibration, and reported zero receive errors with the CAN bus
disconnected. The owner then confirmed that all five gauges received and
displayed live data in the CR-V with the Link MonsoonX. The owner noticed visible
flashing on fast-changing readings such as voltage. The display now composes
the digits in RAM before sending them and redraws only the changing portion of
the bar. The redraw change still needs an in-car check.
