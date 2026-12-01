# Round Touch CAN — 1.85-inch all-in-one gauge plan

Planned compact engine-data gauge built around the Waveshare
**ESP32-S3-Touch-LCD-1.85**. The processor, round display, and touch controller
are integrated on one board. Add a CAN transceiver and, for direct vehicle
power, a 12 V-to-5 V regulator. The aim is a small enclosure with minimal
internal wiring and one external harness for power, ground, CAN-H, and CAN-L.

**Status: planning only.** No firmware, PlatformIO target, enclosure, or release
exists for this project yet. The wiring below is proposed and has not been
bench-tested on the round board.

[Bill of materials](docs/BOM.md) · [Proposed wiring](#proposed-wiring) ·
[Planned configuration](#planned-configuration-and-firmware) ·
[Verification plan](#verification-plan) · [Release status](#release-status)

## Intended behavior

Display engine readings from the same Link Generic Dash CAN stream used by
[Touch Screen CAN](../touch-screen-can/README.md) and
[Dual Gauge CAN](../dual-gauge-can/README.md). Initial gauge choices are RPM,
coolant temperature, boost (absolute MAP minus barometric pressure), ECU supply
voltage, and intake air temperature.

Use touch to select readings and settings, with saved gauge selection, clear
waiting/stale/invalid indications, and a visibly marked simulated bench demo.
The round face layout, number of simultaneous readings, gestures, and settings
storage format remain to be designed. ECU supply voltage comes from CAN; it is
not a measurement of the display's 5 V power rail.

The onboard IMU, audio, RTC, and microSD are not required for the initial engine
gauge. No separate ESP32, display module, motion sensor, or control buttons are
required for the intended touchscreen assembly.

## Hardware basis

The manufacturer's documentation specifies an ESP32-S3 with 16 MB flash and
8 MB PSRAM, a 360 × 360 ST77916 round TFT, and CST816 touch control. The board
is listed as 55 × 55 mm; this is not the finished enclosure dimension.
Confirm the actual purchased touch variant and PCB revision before assembly.
The 1.85B and 1.85C are separate products and are not assumed interchangeable.

The ESP32-S3 provides the CAN controller; the external **3.3 V CAN transceiver**
provides the electrical connection to CAN-H/CAN-L. Engine decoding runs in
firmware. Reuse the existing Waveshare transceiver type where its actual chip,
pin labels, and termination have been confirmed.

## Proposed wiring

Use the round board's UART expansion header as GPIO for CAN. These are new
project pins, not the GPIO5/6 mapping used by the separate SuperMini projects.
Follow connector labels rather than assuming wire colors or physical pin order.

| Round board connection | CAN transceiver connection |
| --- | --- |
| UART header 3V3 | VCC / 3V3, for a 3.3 V module |
| UART header GND | GND |
| UART header TXD, GPIO43 | TXD / CTX input |
| UART header RXD, GPIO44 | RXD / CRX output |
| Common ground | ECU CAN ground reference / agreed vehicle ground |

| CAN transceiver connection | ECU bus connection |
| --- | --- |
| CANH | CAN-H |
| CANL | CAN-L |

TXD connects to TXD and RXD to RXD for this controller-to-transceiver interface.
Use a short twisted CAN pair. Verify module and bus termination before connection;
a branch on an already terminated bus must not automatically add a third 120 Ω
resistor. See the existing [vehicle connection notes](../dual-gauge-can/docs/vehicle-connection.md)
for termination and common-ground guidance; their SuperMini GPIO assignments do
not apply here.

Waveshare documents GPIO43/44 as usable general GPIO, but also warns that the
UART header is unavailable when the UART Type-C connection is in use. USB power
and programming coexistence must be checked on the actual revision. Disconnect
CAN signal wiring for initial flashing and verify power-only USB operation
before treating this pin assignment as accepted. Firmware must reserve these
pins for CAN and avoid UART0 logging on them. The shared I²C header's GPIO10/11
are not alternative CAN pins.

### Power options

Use regulated 5 V through the board's USB-C power input. An existing suitable
USB supply can power the gauge without a separate converter. For direct vehicle
power, plan to use the same **Pololu D36V28F5 (item 3782)** identified by the owner
for the 2.8-inch assembly.

| From | To |
| --- | --- |
| Fused, ignition-switched vehicle +12 V | D36V28F5 VIN |
| Vehicle ground | D36V28F5 input GND |
| D36V28F5 VOUT, regulated 5 V | Round board USB-C VBUS through a suitable power lead |
| D36V28F5 output GND | Round board USB-C ground through the same lead |
| D36V28F5 EN and PG | Leave unconnected; default enabled, power-good unused |

Use one power source at a time. Verify 5 V at the regulator output before
connecting the board. Never feed 12 V into the board or transceiver, or feed
5 V into the 3V3 or battery connectors. The system battery connector is for a
single 3.7 V lithium battery; no battery is required by this plan.

Pololu lists 5.3–50 V input and a typical maximum output of 3.2 A, dependent on
input voltage and cooling. This does not establish complete vehicle transient
protection or enclosed thermal performance. Fuse, wire sizes, protection, and
power-lead specifications remain to be selected.

## Planned configuration and firmware

Start with the existing Link MonsoonX setup: Classic CAN at 500 kbit/s,
standard identifier 1000, **Link Generic Dash**, not Generic Dash 2. This is an
initial target profile, not universal compatibility with every vehicle CAN bus
or an OBD-II polling implementation. Confirm the ECU's configured stream.

Reuse [GaugeCan](../shared/GaugeCan) for reception, decoding, engine readings,
and demo data through `symlink://../shared/GaugeCan` in the future PlatformIO
`lib_deps`. Preserve configurable acknowledging versus listen-only operation
and data freshness behavior. Keep board pins, screen layout, and controls in
this project. Assess [IndexedFramebuffer](../shared/IndexedFramebuffer) for
reusable display-transfer behavior rather than copying another firmware's source.

Add board-specific ST77916 display and CST816 touch support, including the
board's GPIO expander/reset sequencing. Framework versions, display library,
buffer strategy, touch handling, persisted settings, and supported build
environments remain to be selected and verified. No build/upload command is
available for this directory yet. Add CI coverage when firmware is introduced.

## Enclosure plan

Place the integrated round board, transceiver, and optional regulator in a small
housing with connector access and serviceable USB programming access. Determine
depth from measured component heights, connectors, cable bends, and cooling.
A rear carrier PCB could consolidate power and CAN wiring later; it is an option,
not an existing part.

Future CAD and STL files belong in a dedicated project under [hardware](../hardware).
No existing [2.8-inch enclosure](../hardware/crv-tft-enclosure/README.md) or
[dual-gauge enclosure](../hardware/dual-gauge-enclosure/README.md) is claimed to
fit this board. Mounting dimensions, fasteners, material, and print orientation
remain to be defined after measurement.

## Verification plan

All round-board checks are pending:

1. Record the actual board revision, touch variant, CAN module, connectors,
   pin order, and isolated module termination resistance.
2. Verify regulator output, USB power behavior, GPIO43/44 availability, and
   absence of UART/programming conflicts before connecting to the vehicle.
3. Bring up display and touch, then build and test normal and listen-only CAN
   configurations with the appropriate shared native tests.
4. Compare all five readings with ECU runtime values; test waiting, stale,
   invalid data, bus recovery, touch settings, persistence, and demo transitions.
5. Measure assembled current and enclosure temperatures, check vehicle power
   behavior and protection, and verify physical print and component fit.

Existing vehicle results in the other projects establish their own assemblies'
behavior; they do not verify this round-board design.

## Release status

No version or release tag has been assigned. Add `VERSION`, release notes,
documented build commands, and dated verification evidence when firmware is
ready for its first release. Existing firmware releases are listed in the
repository [release history](../RELEASES.md).

## Manufacturer references

- [Waveshare board specifications, pinout, and revision notes](https://docs.waveshare.com/ESP32-S3-Touch-LCD-1.85)
- [Waveshare schematics and hardware resources](https://docs.waveshare.com/ESP32-S3-Touch-LCD-1.85/Resources-And-Documents)
- [Pololu D36V28F5 specifications and connections](https://www.pololu.com/product/3782)
- [Espressif ESP32-S3 TWAI controller documentation](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/twai.html)
