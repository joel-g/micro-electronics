const assert = require('node:assert/strict');
const fs = require('node:fs');
const formula = new Function('$prop', fs.readFileSync(__dirname + '/../simhub.js', 'utf8'));
const data = {Gear: 3, Rpms: 6000, MaxRpm: 8000};
function frame(running = true) {
    return formula(key => key === 'DataCorePlugin.GameRunning' ? running :
        data[key.replace(/^DataCorePlugin\.GameData\.NewData\./, '')]);
}
assert.equal(frame(false), 'OFF\n');
assert.equal(frame(), 'D,3,6000,8000\n');
Object.assign(data, {Gear: 0, CarSettings_RedLineRPM: 7800});
assert.equal(frame(), 'D,N,6000,7800\n');
Object.assign(data, {Gear: -1, CarSettings_CurrentGearRedLineRPM: 7500});
assert.equal(frame(), 'D,R,6000,7500\n');
Object.assign(data, {Gear: null});
assert.equal(frame(), 'D,-,6000,7500\n');
