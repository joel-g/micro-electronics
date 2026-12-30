#include "../src/telemetry.h"
#include <assert.h>

int main() {
    Receiver rx;
    Reading r;
    auto send = [&](const char *s) {
        int frames = 0;
        while (*s) frames += rx.feed(*s++, r);
        return frames;
    };
    assert(!send("D,3,"));
    assert(send("4800,8000\r\n") == 1);
    assert(r.gear == '3' && r.lights() == 8);
    assert(!send("D,4,10x,20\nD,X,3,4\nD,R,3,4,5\n"));
    assert(!send("D,4,123456,8000\nD,4,-1,8000\n"));
    assert(r.gear == '3');
    for (int i = 0; i < 80; ++i) rx.feed('x',r);
    assert(!send("D,R,3,4\n"));
    assert(send("D,N,0,0\nD,R,8000,8000\n") == 2);
    assert(r.gear == 'R' && r.lights() == 16);
    r.rpm = 7999;
    assert(r.lights() == 15);
    r.rpm = 1600;
    assert(r.columns() == 0);
    Sweep sweep;
    sweep.update(0, 0, true);
    sweep.update(1600, 100);
    // A 10 Hz stream should still be moving in the last 20 ms.
    assert(sweep.at(180) == 1280);
    assert(sweep.at(192) == 1472);
    sweep.update(3200, 200);
    assert(sweep.at(200) == 1600 && sweep.at(250) == 2400);
    sweep.update(Reading::full, 251);
    assert(sweep.at(251) == Reading::full);
    sweep.update(1200, 252);
    assert(sweep.at(252) == 1200);
    sweep.update(0, 253, true);
    assert(sweep.at(253) == 0);
    Sweep fast;
    for (int i = 0; i < 40; ++i) fast.update(0, i * 17);
    fast.update(1600, 680);
    assert(fast.at(688) > 500 && fast.at(700) == 1600);
    Sweep wrap;
    wrap.update(1600, UINT32_MAX - 19);
    assert(wrap.at(30) == 800);
    r.rpm = 7999;
    assert(r.level() < Reading::full && r.level() % 16 != 0);
    r.rpm = 0;
    assert(!r.lights());
    r.shift = 0;
    assert(!r.lights());
}
