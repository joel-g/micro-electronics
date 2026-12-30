// SimHub Custom Serial Devices, periodic JavaScript update
if (!$prop('DataCorePlugin.GameRunning')) return 'OFF\n';
function read(name) {
    return $prop('DataCorePlugin.GameData.NewData.' + name);
}
function positive(name) {
    var n = Math.round(Number(read(name)));
    return n > 0 && n <= 99999 ? n : 0;
}
var gear = String(read('Gear')).toUpperCase();
if (gear === '0') gear = 'N';
if (gear === '-1') gear = 'R';
if (!/^[NR1-9]$/.test(gear)) gear = '-';
var shift = positive('CarSettings_CurrentGearRedLineRPM') ||
            positive('CarSettings_RedLineRPM') || positive('MaxRpm');
return ['D', gear, positive('Rpms'), shift].join(',') + '\n';
