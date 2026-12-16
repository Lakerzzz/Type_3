from extronlib import event

import globals as gl

@event(gl.GVEServer, 'ReceiveGVECommand')
def Event_GVECommand(server, data):
    dev, cmd, value = data[0], data[1], data[2]
    gl.logEvent(dev, cmd, value)

@event(gl.GVEServer, ['GVEServerConnected', 'GVEServerDisconnected'])
def fn_GVEServerStatus(interface, state):
    gl.logEvent('GVE', state)

@event(gl.GVEServer, 'DiagnosticReceiveText')
def GVEReceiveText(server, data):
    if 'gve' in gl.dctLogLevel and gl.dctLogLevel['gve'] == 'on':
        gl.MessagingSystem.Send('GVE From: {}'.format(data))

@event(gl.GVEServer, 'DiagnosticSendText')
def GVESendText(server, data):
    if 'gve' in gl.dctLogLevel and gl.dctLogLevel['gve'] == 'on':
        gl.MessagingSystem.Send('GVE To: {}'.format(data))

gl.logEvent('*** clientGVE ***')
