#pragma once
#include <stdint.h>
#include <stddef.h>

struct Reading {
    char gear = '-';
    int rpm = 0, shift = 0;

    // 16 lamps with 16 individually addressable columns each.
    // Keep four fractional bits to blend the leading edge at low speeds.
    static constexpr int full = 256 * 16;
    int level() const {
        if (!shift || rpm * 5 <= shift) return 0;
        if (rpm >= shift) return full;
        return (rpm * 5 - shift) * full / (4 * shift);
    }
    int columns() const { return level() / 16; }
    int lights() const { return columns() / 16; }
};

class Sweep {
    uint32_t start = 0, lastSample = 0;
    int from = 0, to = 0, duration = 100, period = 100;
    bool sampled = false;
public:
    int at(uint32_t now) const {
        const uint32_t elapsed = now - start;
        if (elapsed >= uint32_t(duration)) return to;
        return from + (to - from) * int(elapsed) / duration;
    }

    void update(int target, uint32_t now, bool snap = false) {
        // Measure all packets, including constant RPM. Ignore bursts and gaps.
        const uint32_t dt = now - lastSample;
        if (sampled && dt >= 8 && dt <= 150) {
            period = (3 * period + int(dt) + 2) / 4;
        }
        sampled = true;
        lastSample = now;
        if (target == to && !snap) return;
        // Fill the whole expected interval without predicting a shift.
        const bool warning = target == Reading::full || to == Reading::full;
        from = (snap || warning) ? target : at(now);
        to = target;
        duration = period;
        start = now;
    }
};

class Receiver {
    char line[40];
    size_t used = 0;
    static bool number(const char *&s, int &value, char delimiter) {
        if (*s < '0' || *s > '9') return false;
        do {
            value = value * 10 + *s++ - '0';
            if (value > 99999) return false;
        } while (*s >= '0' && *s <= '9');
        return *s++ == delimiter;
    }
    bool parse(Reading &out) {
        const char *s = line;
        Reading r;
        if (*s++ != 'D' || *s++ != ',') return false;
        r.gear = *s++;
        if (!(r.gear == 'N' || r.gear == 'R' || r.gear == '-' ||
              (r.gear >= '1' && r.gear <= '9')) || *s++ != ',') return false;
        if (!number(s, r.rpm, ',') || !number(s, r.shift, 0)) return false;
        out = r;
        return true;
    }
public:
    bool feed(char c, Reading &out) {
        if (c == '\n') {
            bool valid = false;
            if (used < sizeof line) {
                if (used && line[used-1] == '\r') --used;
                line[used] = 0;
                valid = parse(out);
            }
            used = 0;
            return valid;
        }
        if (!c || used >= sizeof line - 1) used = sizeof line;
        else line[used++] = c;
        return false;
    }
};
