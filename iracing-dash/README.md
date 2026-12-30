# iRacing Dash 0.1.0

[Version 0.1.0](../RELEASES.md#iracing-dash) displays the current gear and
a color-coded rev bar on a 2.8-inch ESP32-S3 screen. SimHub sends iRacing
telemetry over USB. The [Fanatec mount](../hardware/tft-esp32-28/README.md)
places the screen above the wheelbase.
See the [BOM and pin assignments](docs/BOM.md), [setup](#setup),
[verification](#verification) and [development notes](#development-notes).

## Setup

**Already flashed the dash?** Follow the [SimHub setup guide](docs/SIMHUB.md).
It includes a USB test you can run before launching iRacing.

For a new board, check the [supported hardware](docs/BOM.md) first. Uploading
replaces the existing firmware. Back it up first if you want to keep it.

1. Clone the whole repository. The build uses libraries and a version script
   from the adjacent `shared` folder.
2. Install [PlatformIO Core](https://docs.platformio.org/en/latest/core/installation/index.html)
   or use the PlatformIO terminal in VS Code. Connect the display with a USB
   data cable. The intended orientation has USB-C on the right.
3. [Identify the display port](docs/SIMHUB.md#find-the-display-port).
   Close any serial monitor and disable any SimHub device using that port.
4. From the repository root, run the following commands. Replace `COM4`
   throughout with your display's port.

```sh
cd iracing-dash
pio run
pio run -t upload --upload-port COM4
```

After reset, expect a white dash on black and an unlit rev bar.
[Configure SimHub and test the display](docs/SIMHUB.md).

## Verification

The USB protocol is ASCII with LF or CRLF termination. For example,
`D,3,4800,8000` means third gear, 4800 RPM and an 8000 RPM
shift target. N and R represent neutral and reverse. After 1.5 seconds without valid frames, the
display goes idle. The idle message OFF does not refresh the timer.

Run `node tests/formula.js` to check the SimHub mapping. Run `g++ -std=c++11 tests/parser.cpp -o parser && ./parser` on a native host.
For the hardware check, disable the serial device in SimHub and run
`python tests/bench.py COM4` with pyserial installed. Check the gear,
green to amber to red sweep, full red bar and idle state. Enable SimHub again.

### Checks for version 0.1.0

- The PlatformIO build, native parser and timing tests, and JavaScript
  formula tests passed locally.
- The USB bench test confirmed eight lamps in third gear at 4800 of
  8000 RPM, zero in neutral, all sixteen at the target in reverse and
  three returns to idle after telemetry stopped.
- In a live iRacing test with SimHub 9.6.8 Free, the ESP32 reported 50
  intervals in 5000 ms (10 Hz) with the message rate set to 60 Hz.
  Neutral, the font and the adaptive sweep were checked on the display.
  A full race and comparison of the shift cue with the in-car lights
  are still pending.

## Development notes

The top 60 pixels of the 320 × 240 screen contain
16 lamps. They start above 20% of the shift target and turn solid red at the
target. SimHub supplies the per-gear redline, car redline or maximum RPM in
that order. No target leaves all lamps dark. See [source](src/main.cpp)
for orientation and [parser](src/telemetry.h) for thresholds.

The ESP32 estimates the USB update interval, including packets at steady
RPM. It spreads each change over that interval, checks the bar every 8 ms
and shades the leading pixel in 16 steps. This adds roughly one sample
interval of visual lag during a steady ramp. Gear changes, lost telemetry
and full-red warnings bypass smoothing. Interpolation cannot recover RPM
peaks that occur between telemetry samples.

The 144-pixel gear glyphs use 16 shades of gray. The generated header
ships with the firmware source. To regenerate it, install Pillow 13 and run
`python tools/gear_font.py /path/to/Barlow-ExtraBold.ttf` with the
[Barlow ExtraBold font](https://github.com/google/fonts/tree/main/ofl/barlow).
The [font license](docs/Barlow-OFL.txt) covers the glyphs.
