from extronlib import event
from extronlib.system import Wait, Timer

import re
import time

import globals as gl
from gui import shure

def ConnectionStatus(state):
    if gl.portMicGateState != state:
        gl.portMicGateState = state
        gl.logEvent('portMicGate', 'ConnectionStatus', state)

receiveBuffer = b''
@event(gl.portMicGate, 'ReceiveData')
def ReceiveFromGate(interface, rcvString):
    global receiveBuffer
    global connected
    if 'shure' in gl.dctLogLevel and gl.dctLogLevel['shure'] == 'on':
        gl.MessagingSystem.Send('receiveBuffer: {}'.format(receiveBuffer))
        gl.MessagingSystem.Send('ReceiveFromGate: {}'.format(rcvString))
    index = 0
    receiveBuffer += rcvString
    while True:
        match = re.search(b'\x01(.+?)\x02(.+?)\x03', receiveBuffer)
        if match:
            index = match.start()
            
            if b'DeviceMute^' in match.group(2):
                try:
                    value = {'On':'On', 'Off':'Off'}[match.group(2).decode()[11:]]
                    gl.shureMute = value
                    #gl.micMute = value
                    gl.MessagingSystem.Send('deviceMic: {}'.format(value))
                    shure(value)
                except Exception as e:
                    gl.logEvent('portMicGate ReceiveData DeviceMute Error: {}'.format(e))
            
            if b'pong' in match.group(2):
                connected = time.monotonic()
                ConnectionStatus('Connected')
                
            else:
                pass
            receiveBuffer = receiveBuffer[:match.start()] + receiveBuffer[match.end():]
        else:
            break
    if index:
        receiveBuffer = receiveBuffer[index:]
    else:
        receiveBuffer = receiveBuffer[-2048:]

connected = None

@Timer(5)
def pingMicGate(timer, count):
    global connected
    gl.portMicGate.Send('\x01' + 'ping' + '\x02' + 'pong' + '\x03')
    if connected and time.monotonic() - connected > 30:
        connected = None
        gl.portMicGate.Send('\x01' + 'controller reboot' + '\x02' + 'start' + '\x03')
        ConnectionStatus('Disconnected')

gl.logEvent('*** deviceMic ***')

