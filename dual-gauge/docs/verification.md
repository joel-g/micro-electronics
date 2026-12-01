# Dual Gauge verification — 2026-10-30

Development version `0.1.0-dev`, derived from the working `compass-horizon`
implementation at repository commit `e84bb2b`. Existing project files are unchanged.

## Host checks

- Default and debug PlatformIO builds passed without compiler warnings.
- Static RAM: 255,368 / 327,680 bytes. Default application: 425,286 / 1,310,720
  bytes; debug application: 426,122 / 1,310,720 bytes. PSRAM remains disabled.
- Dual-display host test passed: one shared startup reset, correct CS pins,
  separate pixel buffers and shadows, serialized transactions, four-tile budget
  per display per service call, unchanged-frame suppression, and changed pixels
  at opposite ends of the two screens.
- Reused compass math checks passed for heading, wraparound, smoothing,
  hard-iron calibration, and insufficient-calibration rejection.
- Reused horizon geometry test passed 285,753,600 pixel classifications.
- Sensor drivers, calibration storage, filters, and gauge graphics are copied
  unchanged from `compass-horizon`; integration, SPI initialization, and display
  scheduling are adapted for two independent displays.

## Hardware checks

- Default firmware uploaded successfully; esptool verified the written flash.
- Initial reports show both sensors fresh with zero read errors and one
  initialization each. The previously saved compass offsets loaded unchanged:
  `1654.5,-21.5,1050.5`, with `cal=1 saved=1`. Both display transfer counters advance.
- Initially the user saw the horizon on one panel and a backlit black second
  panel. Display 2's CS and DC wires were swapped. After correcting them and
  reconnecting power, the user confirmed that both faces respond smoothly to
  MPU tilt and magnetometer rotation, with the correct face on each display.
  The firmware was unchanged between the wiring-fault and successful tests.
- The initial capture is `diagnostics/dual-soak.log`. Reports before the wiring
  correction showed 110,520 bytes free heap, but this partial run is not a
  completed soak test and cannot establish that the second screen was rendering.

- The corrected capture starts with a power-on reset (`reset=1`) and the same
  saved compass calibration. One magnetic overflow was recorded during startup;
  valid measurements resumed. Its recurrence is checked during the soak.
- The GPIO13 button is not connected in this setup. Its input is neither
  configured nor read by the firmware; physical button testing is inapplicable.

## Completed stability capture

The corrected-wiring capture completed successfully over a **599.300-second
continuous interval** (600 periodic reports). Three queued startup reports and
a 32.019-second gap before host attachment were excluded explicitly. The user
confirmed both screens respond smoothly, and accepted the working setup again
near the end of the run.

| Measurement | Result |
| --- | --- |
| MPU sampling | 95.535 samples/s average |
| Magnetometer sampling | 49.052 samples/s average |
| Horizon completed submitted frames | 14.882/s average |
| Horizon / compass frames with changed pixels | 5.166 / 2.119 per second average |
| Peak interval changed-frame rates, horizon / compass | 16 / 12 per second |
| Free heap | 110,612 bytes throughout the continuous interval |
| Lifetime minimum heap / largest free block | 105,336 / 57,332 bytes |
| Maximum observed loop work / MPU sample gap | 9.905 ms / 18.196 ms |
| Sensor read errors | Zero on both sensors |
| Sensor initialization counts | One each; no additional retries |
| Magnetic overflow count | One at startup, unchanged throughout the interval |
| Watchdog / resets | Watchdog active; no unexpected reset in the capture |
| Saved calibration | Loaded and unchanged; `cal=1 saved=1` |
| Dropped periodic reports during continuous interval | Zero; pre-attachment total remained 31 |

The average changed-frame counts reflect motion interspersed with stationary
periods; unchanged compass graphics intentionally generate no frame transfer.
These counters do not establish maximum sustained frame rate under continuous
full-screen motion. The visual checks above provide separate physical evidence.

Local ignored artifacts: `diagnostics/dual-corrected-soak.log` and
`diagnostics/dual-corrected-summary.json`. The analyzer passed with
`--min-seconds 590`. No firmware adjustment was needed after the CS/DC wiring fix.

Application binary SHA-256:

```text
Default (flashed):
23900a1149f58a83b3cb2bf299b0c0d72380247b43f52cef7e8ca6ae4022fc7d
Debug (build only):
b23498e03e43785a71021e2d9ec46d3319b21b3c15089b1cfcc83e7fc5269d9d
```

## Limits

The host transport fake does not emulate physical SPI signal quality or panel
initialization command timing. Serial frame counters cannot prove that both
panels show distinct correct images. This wiring has no display readback.
One corrected power-on and saved-calibration load are observed above. Repeated
cold power cycles, dual-screen sensor fault recovery, a longer-duration soak,
and deliberate watchdog injection have not been performed on this build.
Results from previous single-display projects are not proof of dual-display behavior.


## Source preservation check — November 30, 2026

The original button-free, CAN-free prototype is now tracked as `0.1.0-dev`.
The current source uses the repository's shared IndexedFramebuffer, GaugeMath,
GaugeSensors and GaugeDiagnostics libraries. The October hardware evidence
above describes the earlier tested firmware and is retained without relabeling
it as a new test of the current shared-library build.

Local checks passed: `sh tools/run_native.sh` runs the existing display transfer,
compass math and horizon geometry tests. Both default and debug PlatformIO builds
passed without compiler warnings. Startup version text is now supplied by the
shared `pio_version.py` script from VERSION, with the same 0.1.0-dev value.
No firmware was uploaded and no new hardware test was performed.

The GitHub Actions matrix now includes this prototype's default/debug builds
and runs its native tests on the default job. These are newly configured CI
checks; no CI success is claimed by this local record. The BOM was reviewed;
no hardware, pin assignment or quantity changed. Enclosure assembly parts and
fasteners are linked to the shared hardware guide. Repository links were checked.
This source-preservation commit is not a new firmware release or tag.
