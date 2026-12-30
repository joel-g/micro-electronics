# SimHub setup for iRacing Dash

The PC reads iRacing telemetry through SimHub. Its built-in **Custom serial
devices** plugin sends gear, RPM and shift target over the same USB cable
that powers the ESP32. The [dash firmware](../README.md#setup) draws the
display. No separate bridge, Wi-Fi connection or Dash Studio template is needed.

Install [SimHub for Windows](https://www.simhubdash.com/download-2/) and
flash the board before testing. Menu names below follow SimHub 9.6.8.
See the [official plugin guide](https://github.com/SHWotever/SimHub/wiki/Custom-serial-devices)
for screenshots and alternate menu names.

## Find the display port

1. Open Windows **Device Manager → Ports (COM & LPT)**.
2. Unplug only the display, then reconnect it. Note which entry disappears
   and returns. It may appear as **USB Serial Device** or **USB JTAG/serial
   debug unit**. The COM number varies between PCs and USB sockets.
3. Leave the wheelbase update port alone. Close serial monitors and make
   sure SimHub's Arduino scanner is not using the display port.

## Configure the serial device

1. In SimHub, select **Dashboard → iRacing**. You can leave the game closed.
2. Open **Add/remove features** and enable **Custom serial devices**.
   Leave **Show in left main menu** on and click **OK**. Some versions
   list the plugin under **Settings → Plugins**.
3. Open **Custom serial devices** in the sidebar. Expand the unused default
   device or click **Add new serial device**. Keep the device disabled
   until the message is ready. Leave any other devices unchanged.

| Setting | Value |
| --- | --- |
| Serial port | The display port you just identified |
| Baudrate | `115200` |
| Automatic reconnect | On |
| After connect wait delay | Start with the default of 0 ms |
| RTS and DTR | Start with the defaults. If the board resets on connection, turn both off and reconnect. |
| Message after device connect and message before device disconnect | Leave both empty |
| Update messages | One enabled, periodic JavaScript message at **10 Hz** |

The free edition supports 10 Hz. Higher periodic rates work with a license.
Avoid **Changes only**. The firmware clears readings after 1.5 seconds
without a valid message, even if the gear and RPM have stayed constant.

## Test without iRacing

1. Under **Update messages**, click **Edit** on the existing row. If the list
   is empty, click **Add new message** first.
2. Choose **Use Javascript**. Leave **Run once javascript code** empty.
   Paste this temporary line into the lower **Javascript** box.

```js
return 'D,3,4800,8000\n';
```

3. Click **OK**. Enable the message row and the device switch at the top
   right. Expect a large **3** and eight green lamps. The final `\n`
   terminates the message. Keep it inside the quotes.
4. Disable the device. After about 1.5 seconds the lamps should go dark
   and the gear should return to a dash. **Replace the test line before
   driving** or the display will keep showing simulated third gear.

## Switch to live telemetry

1. Open **Edit** on that same update row. Replace the entire temporary line
   in the lower **Javascript** box with the contents of [simhub.js](../simhub.js).
   On GitHub, open the file and use **Copy raw file**. Paste only the code.
2. With the game closed, **Raw result** should show `OFF`. Click **OK**
   and enable both the update row and the device. A dash is normal while idle.
3. Start an iRacing practice session and enter the car. Check that SimHub
   receives data. Compare neutral, a forward gear and the rev bar with the
   in-car instruments. The bar begins above 20% of the shift target and turns
   solid red at the target. The formula prefers the current gear's redline,
   then the car redline, then maximum RPM.
4. Exit the session and check that the display returns to idle when the
   game stops sending data.

## Measure the update rate

Enable **Log incoming data** and reconnect while the game is sending data.
After the first 50 intervals, the board prints a timing summary once.
For example, `USB 50 intervals in 5000 ms` means 10 updates per second.
Divide 50,000 by the reported milliseconds to estimate the rate.
This measures the stream received by the dash, not the LCD refresh rate.
The animation adjusts automatically when the incoming rate changes.
With SimHub 9.6.8 Free, a 60 Hz setting still delivered 10 Hz in testing.
The dash smooths the bar between samples and displays the full-red warning
immediately on receipt of a reading at or above the target.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| No COM port | Try a known USB data cable and a direct PC port. Recheck Device Manager after flashing. |
| Port busy or upload fails | Disable the custom device and close other serial tools before uploading or running the [bench test](../README.md#verification). Re-enable it afterward. |
| Test shows only a dash | Verify the COM number, both enable switches, JavaScript mode, the lower editor box and the final `\n`. Turn on **Log incoming data** and reconnect. The firmware reports `LIVE 3 8 lamps` when it first accepts the test frame. |
| Gear disappears while steady | Select a periodic rate instead of **Changes only**. Check for repeated `IDLE` messages in the incoming log. |
| Always shows third gear | Replace the test line with [simhub.js](../simhub.js) and check for a duplicate test row. |
| Test works but live data does not | Confirm iRacing is active in SimHub. Inspect **Available properties** for `DataCorePlugin.GameRunning` and `DataCorePlugin.GameData.NewData.Gear`. Check **Raw result** for a line such as `D,3,4800,8000`. |
| Gear works but lamps stay dark | Check `Rpms`, `CarSettings_CurrentGearRedLineRPM`, `CarSettings_RedLineRPM` and `MaxRpm` under `DataCorePlugin.GameData.NewData`. A zero shift target disables the lamps. |

[Return to firmware setup and verification](../README.md)
