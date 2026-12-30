#include <Arduino.h>
#include <Adafruit_ILI9341.h>
#include "gear_font.h"
#include <string.h>
#include <rgb565_transfer.h>
#include "telemetry.h"

namespace {
constexpr int cs = 10, dc = 46, backlight = 45;
constexpr int clockPin = 12, miso = 13, mosi = 11;
constexpr int top = 60;
constexpr uint16_t dim = 0x18E4;
Adafruit_ILI9341 panel(&SPI, dc, cs, -1);
GFXcanvas16 tile(GearFont::width, GearFont::height);
Receiver receiver;
Reading current;
uint32_t lastPacket;
bool online;

Sweep sweep;

uint16_t blendEdge(uint16_t color, int fraction) {
    const int inv = 16 - fraction;
    const int r = ((dim >> 11) * inv + (color >> 11) * fraction) / 16;
    const int g = (((dim >> 5) & 63) * inv + ((color >> 5) & 63) * fraction) / 16;
    const int b = ((dim & 31) * inv + (color & 31) * fraction) / 16;
    return (r << 11) | (g << 5) | b;
}

void drawBar(int level) {
    static int previous = -1;
    static uint16_t shown[256] = {};
    if (level == previous) return;
    previous = level;
    for (int i = 0; i < 16; ++i) {
        const uint16_t color = level == Reading::full ? 0xF800 :
                               i < 8 ? 0x07EA : i < 12 ? 0xFE20 : 0xF904;
        // Batch adjacent changed columns, leaving unchanged pixels untouched.
        const int x = 2 + i * 20;
        int first = 0;
        uint16_t pending = 0;
        for (int j = 0; j < 16; ++j) {
            const int col = i * 16 + j;
            const int coverage = level - col * 16;
            const uint16_t pixel = coverage <= 0 ? dim :
                                   coverage >= 16 ? color : blendEdge(color, coverage);
            const uint16_t dirty = pixel == shown[col] ? 0 : pixel;
            if (pending != dirty) {
                if (pending) panel.fillRect(x + first, 4, j - first, 52, pending);
                first = j;
                pending = dirty;
            }
            shown[col] = pixel;
        }
        if (pending) panel.fillRect(x + first, 4, 16 - first, 52, pending);
    }
}

void drawGear(char value) {
    static char gear = 0;
    if (gear != value) {
        gear = value;
        const char *glyph = strchr(GearFont::chars, gear);
        const size_t index = glyph ? glyph - GearFont::chars : 0;
        const uint8_t *run = GearFont::runs + GearFont::offsets[index];
        uint16_t *pixel = tile.getBuffer();
        const uint16_t *end = pixel + GearFont::width * GearFont::height;
        while (pixel < end) {
            int count = *run++;
            const uint8_t gray = *run++ * 17;
            const uint16_t color = panel.color565(gray, gray, gray);
            while (count--) *pixel++ = color;
        }
        writeRgb565Rect(panel, (panel.width() - tile.width()) / 2,
                        top + (panel.height() - top - tile.height()) / 2,
                        tile.width(), tile.height(), tile.getBuffer());
    }
}
}

void setup() {
    Serial.begin(115200);
    Serial.println("iRacing Dash " GAUGE_FIRMWARE_VERSION);
    SPI.begin(clockPin, miso, mosi, cs);
    panel.begin(40000000);
    panel.setRotation(1);
    panel.invertDisplay(true);
    panel.fillScreen(0);
    drawBar(0);
    drawGear(current.gear);
    pinMode(backlight, OUTPUT);
    digitalWrite(backlight, HIGH);
}

void loop() {
    const char previousGear = current.gear;
    bool fresh = false;
    for (int i = 0; i < 512 && Serial.available(); ++i)
        if (receiver.feed(Serial.read(), current)) fresh = true;
    const uint32_t now = millis();
    static uint32_t sampleStart = 0;
    static unsigned samples = 0;
    const bool timeout = online && now - lastPacket >= 1500;
    const bool immediate = !online || !current.shift || current.gear != previousGear ||
                           current.level() == Reading::full || sweep.at(now) == Reading::full;
    if (fresh) {
        if (!online) {
            sampleStart = now;
            samples = 0;
        } else if (samples < 50 && ++samples == 50) {
            Serial.printf("USB 50 intervals in %lu ms\n", (unsigned long)(now - sampleStart));
        }
        lastPacket = now;
        sweep.update(current.level(), now, immediate);
        if (!online) Serial.printf("LIVE %c %d lamps\n", current.gear, current.lights());
        online = true;
    } else if (timeout) {
        Serial.println("IDLE");
        online = false;
        current = Reading{};
        sweep.update(0, now, true);
    }
    static uint32_t lastFrame = 0;
    if (timeout || (fresh && immediate) || (online && now - lastFrame >= 8)) {
        lastFrame = now;
        drawBar(sweep.at(now));
        drawGear(current.gear);
    }
    delay(1);
}
