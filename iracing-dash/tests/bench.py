import serial, time, sys

with serial.Serial(sys.argv[1], 115200, timeout=2.5) as port:
    time.sleep(0.5)
    port.reset_input_buffer()
    for gear, rpm, lamps in [('3',4800,8), ('N',0,0), ('R',8000,16)]:
        frame = f'D,{gear},{rpm},8000\n'.encode()
        port.write(frame)
        reply = port.readline().strip()
        print(reply, flush=True)
        assert reply == f'LIVE {gear} {lamps} lamps'.encode()
        for i in range(40):
            port.write(f'D,3,{1600+i*170},8000\n'.encode() if gear == '3' else frame)
            time.sleep(.1)
        assert port.readline().strip() == b'IDLE'
        print('Timeout OK', flush=True)
