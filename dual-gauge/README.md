# Dual Gauge — dual-display prototype

Two continuously running instruments on one ESP32-S3 SuperMini:

- **Display 1, CS GPIO10:** artificial horizon using the MPU-6050.
- **Display 2, CS GPIO7:** magnetic compass using the QMC5883P.

This independent fourth project reuses the sensor modules and instrument graphics
from [Compass & Horizon v1.1.0](../compass-horizon/README.md). The existing
`attitude-indicator`, `compass`, and `compass-horizon` projects are unchanged.
There is no mode switching or button handling. GPIO13 may remain connected to its
button; this firmware neither configures nor reads it. There is no CAN, GPS, tilt
compensation, or additional instrument mode.

This development firmware is version `0.1.0-dev`. It is the original prototype,
not a new release; see [firmware releases](../RELEASES.md#verification).
The startup banner reads this project’s `VERSION` through the shared build script.

[Bill of materials](docs/BOM.md) · [Wiring diagram](#wiring-diagram) ·
[Verification record](docs/verification.md) · [Enclosure and print guide](../hardware/dual-gauge-enclosure/README.md)

## Wiring

Controller: ESP32-S3 SuperMini, 4 MB flash and 2 MB fitted PSRAM. PSRAM is disabled;
the firmware uses internal RAM. Both TFTs are 1.28-inch 240×240 GC9A01 SPI modules.

| ESP32-S3 GPIO / pin | Display 1: horizon | Display 2: compass | MPU-6050 | GY-271 QMC5883P |
| --- | --- | --- | --- | --- |
| GPIO8 | SCL / SCLK | SCL / SCLK | — | — |
| GPIO9 | SDA / MOSI | SDA / MOSI | — | — |
| GPIO10 | CS | — | — | — |
| **GPIO7** | — | **CS** | — | — |
| GPIO11 | DC | DC | — | — |
| GPIO12 | RST | RST | — | — |
| GPIO1 | — | — | SDA | SDA |
| GPIO2 | — | — | SCL | SCL |
| 3V3 | VCC | VCC | VCC | VCC |
| GND | GND | GND | GND | GND |

QMC5883P DRDY is unconnected. The magnetometer is at I²C `0x2C` (chip ID `0x80`),
and the MPU-6050 is at `0x68`. GY-271 identifies a module family; a QMC5883L or
HMC5883L is not interchangeable with this QMC5883P driver.

The TFT's SDA/SCL labels denote **SPI**, not I²C. Neither display uses MISO.
The chip-selects are separate: **GPIO10 and GPIO7**. GPIO4 and GPIO14 are unused.
GPIO numbers are not the physical order of module header pins.

### Wiring diagram

This Mermaid diagram shows logical connections. The table above remains usable
in Markdown viewers without Mermaid support.

```mermaid
flowchart LR
    esp["ESP32-S3 SuperMini<br/>4 MB flash / 2 MB PSRAM"]
    spi["Shared display signals<br/>GPIO8 → SCL / SCLK<br/>GPIO9 → SDA / MOSI<br/>GPIO11 → DC<br/>GPIO12 → RST"]
    tft1["Display 1: GC9A01<br/>Artificial horizon<br/>240 × 240"]
    tft2["Display 2: GC9A01<br/>Digital compass<br/>240 × 240"]
    i2c["Shared I²C bus<br/>GPIO1 ↔ SDA<br/>GPIO2 → SCL"]
    imu["MPU-6050<br/>I²C 0x68"]
    mag["GY-271 / QMC5883P<br/>I²C 0x2C<br/>DRDY unconnected"]
    power["Shared 3.3 V"]
    ground["Common ground"]

    esp --- spi
    spi --- tft1
    spi --- tft2
    esp -->|"GPIO10 → CS"| tft1
    esp -->|"GPIO7 → CS"| tft2
    esp --- i2c
    i2c ---|"SDA / SCL"| imu
    i2c ---|"SDA / SCL"| mag
    esp ---|"3V3"| power
    power ---|"VCC"| tft1
    power ---|"VCC"| tft2
    power ---|"VCC"| imu
    power ---|"VCC"| mag
    esp ---|"GND"| ground
    ground ---|"GND"| tft1
    ground ---|"GND"| tft2
    ground ---|"GND"| imu
    ground ---|"GND"| mag
```

## Operation

Power on with the MPU still at the desired level reference. The first valid
accelerometer reading establishes the relative zero; subsequent readings use the
existing gyro/accelerometer complementary filter. This is a display reference,
not physical sensor calibration. It is set again on each restart. Blue sky,
brown ground, pitch ladder, fixed aircraft symbol, bank scale, and moving bank
marker retain the working horizon presentation. Numeric pitch/roll, frame counter,
and heartbeat overlay are hidden unless the `debug` build is used.

Compass uses the existing rotating rose, N/E/S/W letters, fixed heading marker,
000–359° numeric heading, and wraparound-aware smoothing. Hold the magnetometer
approximately level. Heading is magnetic north, with no declination or MPU tilt
compensation. Its +X axis is forward and +Y is right. The compass uses its dark
theme; there is no theme button in this project.

Both sensors are sampled throughout operation. One missing sensor shows
`MPU FAULT` or `MAG FAULT` on its own display and retries without resetting the
other sensor. A device holding the shared I²C bus low can affect both sensors;
software retries cannot electrically isolate that condition.

## Compass calibration and saving

The existing `qmc5883p` NVS namespace and `hardiron` record are reused unchanged.
A normal upload with this project's partition layout preserves previously saved
calibration, including calibration saved by the other compass projects. Flash
erasure removes it. Saving or erasing calibration here also affects what those
projects will load later on the same board.

1. Open a 115200-baud serial monitor and send `c` to start a 60-second calibration.
2. Slowly rotate and tumble the magnetometer through multiple orientations:
   turn it flat, tip it onto each edge, and turn it upside down. Cover all three
   axes, away from nearby magnets and changing metal objects. Horizon continues
   running while the compass display shows calibration progress.
3. Wait for `CAL applied` and `CAL RAM`. This calibration is active in RAM only.
   `f` can finish early after adequate motion and at least 10 seconds; `x` cancels.
4. Return the sensor to level and check heading around a full circle, including
   359°/000° wraparound. Once satisfied, send `s` and check `SAVE ok=1` / `CAL SAVED`.
5. After restarting, check `CAL ... loaded=1`, the same offsets, and `CAL SAVED`.

An incomplete calibration is rejected and retains prior offsets. `l` reloads
saved calibration; `e` deliberately erases it. Hard-iron offsets do not correct
soft-iron distortion or an unsuitable sensor mounting location.

## Build and upload

See the [repository setup guide](../README.md#build-and-upload) for PlatformIO and
Python setup. From the repository root, run the commands below. Replace
`YOUR_PORT` with the ESP32 port shown by `pio device list`.

```sh
cd dual-gauge
pio run
pio run -e debug
pio run -e esp32-s3-devkitc-1 -t upload --upload-port YOUR_PORT
pio device monitor --port YOUR_PORT --baud 115200
```

`platformio.ini` retains the proven board, framework, library versions, 4 MB
flash partition layout, USB CDC configuration, and 20 MHz SPI setting. The generic
DevKitC target name does not identify the physical SuperMini board.

Debug enables only the horizon diagnostic overlay. Upload the default environment
to hide it again. Do not run multiple serial monitors during upload or capture.

```sh
python tools/serial_capture.py --port YOUR_PORT --seconds 600 --log diagnostics/soak.log
python tools/analyze_capture.py diagnostics/soak.log --min-seconds 590
```

The capture tool requires `pyserial` and preserves the USB control-line behavior
used successfully by the previous projects. Logs and `.pio/` are ignored by Git.
The analyzer reports gaps/queued startup records separately and evaluates the
latest continuous interval. It checks sensor freshness, sampling progress,
errors/retries, calibration, and memory measurements. Its result does not verify
physical display motion or prove long-term reliability.

## Display scheduling and memory

`Display::beginBus()` drives both CS pins HIGH before starting the shared SPI bus,
then pulses shared GPIO12 once. Both display drivers receive reset pin `-1`;
their initialization performs software reset only on the selected display.
Initializing Display 2 therefore does not pulse Display 1's reset line. The
installed Arduino SPI implementation leaves an already-started SPI bus intact
when the display library calls `begin()` again.

This follows the [Adafruit GC9A01A initialization implementation](https://github.com/adafruit/Adafruit_GC9A01A/blob/1.2.0/Adafruit_GC9A01A.cpp)
and the [ESP32-S3 SPI device model](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/spi_master.html):
separate CS signals select devices sharing one bus. Shared DC is changed only
inside serialized display operations. Startup contains the required reset and
controller initialization delays; the service loop does not reinitialize displays.

Each display owns an 8-bit 57,600-byte drawing buffer and a same-size shadow
of transmitted pixels. Total indexed image storage is **230,400 bytes**, plus
two 256-byte RGB565 transfer tiles. Independent buffers let each display finish
an immutable frame while the other renders; no full RGB565 framebuffer or PSRAM
is allocated. There is no repeated framebuffer allocation in the loop.

Only changed 16×8 tiles are transferred. Each display gets up to four changed
tiles per loop, for the same eight-tile combined budget used by the working
single-display project. Every synchronous SPI transaction ends before another
starts. The bus carries one display's data at a time while both panels retain
their own images.

Horizon targets 15 frames/s, Compass 20 frames/s, with independent deadlines and
no new drawing over an in-flight buffer. At most one face is drawn per loop;
priority alternates when both are due. Actual update rates depend on changed
pixels and SPI throughput. Sensor service runs every loop independently of these
deadlines, with 20 ms I²C timeouts and a five-second task watchdog.

## Diagnostics and testing

Startup logs identify `DISPLAY index=1 ... cs=10` and `index=2 ... cs=7`.
`initialized=1` means the initialization commands completed; this write-only
wiring cannot acknowledge that a physical display is attached or rendering.

Once per second, `DUAL` reports:

- `h_frame`, `c_frame`, `h_fps`, `c_fps`: completed frames that changed pixels and
  their interval rates. A stationary display can legitimately report zero FPS.
- `h_done`, `c_done`: completed submitted frames; `h_tiles`, `c_tiles`: transfers.
- Sensor freshness, sample/error/retry counts, raw magnetic XYZ, pitch, roll,
  heading, calibration status, and saved offsets.
- `heap`, `min`, `maxalloc`: available heap, lifetime minimum, largest block.
- `max_us`: lifetime maxima for MPU I²C, magnetometer reads, horizon draw,
  compass draw, horizon transfer batch, compass transfer batch, whole loop.
- `gap_us`: maximum MPU sample gap; `drop`: skipped periodic serial reports;
  `reset`: ESP reset reason; `prev`: retained processing stage; `wdt`: watchdog active.

Serial writes never wait for a connected host. `?` lists commands, `i` scans
I²C incrementally, and `r` restarts. There are no serial mode-switch commands.
Retained stages are 0 idle, 1 MPU, 2 magnetometer, 3/4 horizon/compass draw,
5/6 horizon/compass transfer, 7 logging, 8 storage, 9 scan, 10 display startup.

Native checks (from this project directory):

```sh
sh tools/run_native.sh
```

The display test exercises the real tile-transfer implementation against a fake
display transport. It verifies separate images/shadows, CS transaction boundaries,
startup reset ownership, transfer budgets, and skipping unchanged pixels. It
does not replace physical SPI/display verification.

Bench acceptance: tilt the MPU and rotate the level magnetometer while both
screens remain live. Press/hold the old button and confirm no effect. Check
repeated cold starts, continued frame/sample progress during a soak, stable heap,
and independent fault/recovery behavior where individual sensor wires are
accessible. Do not infer visible screen motion from serial frame counters alone.
