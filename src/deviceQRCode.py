from extronlib import event
from extronlib.system import Wait
from extronlib.ui import Button, Label

from json import loads, dumps
import random
import time
import base64

import globals as gl
from gui import callProcedure, hangupProcedure

connAttempt = 0
connDelay = 1

def connect():
    global connAttempt, connDelay
    if connAttempt == 0:
        random.seed(gl.Processor.MACAddress) # for random time distribution of connections of the entire park of controllers
        connDelay = round(random.random()*10, 1)
        connAttempt += 1
        Wait(connDelay, connect)
    else:
        connDelay = 1
        connAttempt += 1
        if connAttempt > 10: connDelay = 30
        if connAttempt > 20: connDelay = 900
        if 'Connected' not in gl.portQR.Connect(10):
            gl.logEvent('portQR unable to connect...')
            Wait(connDelay, connect)

QUERY_DELAY = 40
QUERY_LIST = [('Ping', None)]
queryIndex = 0

def Query():
    global queryIndex
    command, qualifier = QUERY_LIST[queryIndex]
    gl.portQR.Update(command, qualifier)
    queryIndex += 1
    if queryIndex >= len(QUERY_LIST):
        queryIndex = 0
    if gl.portQR.ReadStatus('ConnectionStatus') == 'Connected':
        pollingWait.Restart()

pollingWait = Wait(QUERY_DELAY, Query)
pollingWait.Cancel()

@event(gl.portQR, ['Connected', 'Disconnected'])
def PhysicalConnectionEvent(interface, state):
    gl.logEvent('portQR is Physical', state)
    if state == 'Connected':
        gl.portQR.SetLoginHandShake(None, None)
    else:
        pollingWait.Cancel()
        Wait(connDelay, connect)

def ConnectionStatus(command, value, qualifier):
    global connAttempt, connDelay
    gl.logEvent('portQR', command, value, qualifier)
    GveId = gl.dctConfig['QRCode']['GveId']
    gl.GVEServer.SendStatus(GveId, 'Connection', value)
    if value == 'Connected':
        connDelay = 1
        connAttempt = 0
        pollingWait.Restart()
        if gl.portCodec.ReadStatus('ConnectionStatus') != 'Connected':
            gl.portQR.Set('Notification', 'status', {'params': {'message': 'Device is offline'}})
    else:
        gl.portQR.Disconnect()

def RequestStatus(command, value, qualifier):
    gl.logEvent('portQR', command, value, qualifier)
    if gl.portCodec.ReadStatus('ConnectionStatus') != 'Connected':
        gl.portQR.Set('Error', -32001, {'id': qualifier['id']})
        return
    if value == 'call':
        if gl.portCodec.ReadStatus('ConferenceTypeStatus') != 'No call':
            gl.portQR.Set('Error', -32002, {'id': qualifier['id']})
        else:
            gl.phoneNumber = qualifier['params']['dest']
            callProcedure()
    elif value == 'callEnd':
        hangupProcedure()
    elif value == 'systemConfig':
        gl.portQR.Set('Responce', None, {'result': {'systemConfig': gl.ComposeConfig()}, 'id': qualifier['id']})
    elif value == 'showQrCode':
        gl.portQR.Set('Responce', None, {'result': {'showQrCode': qualifier['params']}, 'id': qualifier['id']})
    elif value == 'systemStatus':
        gl.portQR.Set('Responce', None, {'result': {'systemStatus': gl.ComposeStatus()}, 'id': qualifier['id']})
    else:
        pass

def ResponceStatus(command, value, qualifier):
    gl.logEvent('portQR', command, value, qualifier)

def NotificationStatus(command, value, qualifier):
    gl.logEvent('portQR', command, value, qualifier)
    if value == 'config':
        gl.deviceId = qualifier['params']['deviceId']
        showQRCode()

def ErrorStatus(command, value, qualifier):
    gl.logEvent('portQR', command, value, qualifier)

def LogStatus(command, value, qualifier):
    if qualifier['Name'] == 'send_text':
        gl.logEvent('portQR', command, value, qualifier)
    else:
        if 'qrcode' in gl.dctLogLevel and gl.dctLogLevel['qrcode'] == 'on':
            gl.MessagingSystem.Send('portQR {0} {2}:\r\n{1}'.format(command, value, qualifier['Name']))

gl.portQR.SubscribeStatus('ConnectionStatus', None, ConnectionStatus)
gl.portQR.SubscribeStatus('Request', None, RequestStatus)
gl.portQR.SubscribeStatus('Responce', None, ResponceStatus)
gl.portQR.SubscribeStatus('Notification', None, NotificationStatus)
gl.portQR.SubscribeStatus('Error', None, ErrorStatus)
gl.portQR.SubscribeStatus('Log', None, LogStatus)

connect()

## QRCode ----------------------------------------------------------------------
LstBtnQrCode = [Button(i, 3011) for i in gl.LstTLP]
LstLblQrCode = [Label(i, 3012) for i in gl.LstTLP]

deepLink = 'https://sberfriend.sbrf.ru/sberfriend/#/assistant/?data='
dataQR = {}
dataQR['systemName'] = 'ASSISTANT_B2E_MY_EFFICIENCY_'
dataQR['deeplink_guid'] = 'qrcode'
dataQR['parameters'] = {}
dataQR['parameters']['typeConnect'] = 'VKS'
dataQR['parameters']['deviceId'] = ''
dataQR['parameters']['timestamp'] = str(int(time.time()))

def showQRCode():
    if gl.portQR.ReadStatus('ConnectionStatus') == 'Connected' and gl.deviceId:
        dataQR['parameters']['deviceId'] = gl.deviceId
        gl.timestamp = str(int(time.time()))
        dataQR['parameters']['timestamp'] = gl.timestamp
        dataString = dumps(dataQR)
        qrText = deepLink + dataString
        qrTextEncoded = deepLink + base64.b64encode(dataString.encode()).decode()
        qr.clear()
        qr.add_data(qrTextEncoded)
        qrCode = qr.print_ascii(out='')
        for i in LstBtnQrCode:
            i.SetState(0)
            i.SetText(qrCode)
        for i in LstBtnQrCode + LstLblQrCode: i.SetVisible(True)
    else:
        for i in LstBtnQrCode + LstLblQrCode: i.SetVisible(False)
    qrWait.Restart()

qrWait = Wait(900, showQRCode)
qrWait.Cancel()

import qrcode
qr = qrcode.QRCode()
qrWait.Restart()

gl.logEvent('*** deviceQRcode ***')
