from extronlib.system import Wait, Timer

import globals as gl

from gui import LstBtnVcsMicMute
from gui import setSystemState, hangupProcedure, spinner
from gui import setVcsPres
from gui import setLayoutsBtns
from gui import shure

from adminGUI import DctBtnShowModSettingsN, LstBtnShowModSettingsN
from adminGUI import LstBtnModSettings5ConnStatus, LstLblHuaweiInfo
from adminGUI import LstSldHuaweiVolume, LstLblHuaweiVolume
from adminGUI import LstSldHuaweiPromptTone, LstLblHuaweiPromptTone

def codecReconnect(timer, count):
    if 'codec' in gl.dctLogLevel and gl.dctLogLevel['codec'] not in ('off', '0'):
        gl.MessagingSystem.Send('portCodec try to reconnect {}'.format(count))
    #gl.portCodec.SessionUpdate(None, None)
    gl.portCodec.UpdateRequiredPolling(None, None)
    print('Try to reconnect codec')

reconnectTimer = Timer(10, codecReconnect)
reconnectTimer.Stop()

QUERY_DELAY = 2
QUERY_LIST = [('CallStatus', None)]
queryIndex = 0

def Query():
    global queryIndex
    command, qualifier = QUERY_LIST[queryIndex]
    try:
        gl.portCodec.Update(command, qualifier)
    except Exception as e:
        gl.logEvent('portCodec Query Error {0} {1}'.format(e.__class__, e))
    queryIndex += 1
    if queryIndex >= len(QUERY_LIST):
        queryIndex = 0
    if gl.portCodec.ReadStatus('ConnectionStatus') == 'Connected':
        pollingWait.Restart()

pollingWait = Wait(QUERY_DELAY, Query)
pollingWait.Cancel()

def VcsPresStatusQuery():
    gl.portCodec.Update('Presentation')
    Wait(0.5, lambda: gl.portCodec.Update('RemotePresentation'))
    if gl.portCodec.ReadStatus('ConferenceTypeStatus') != 'No call':
        VcsPresStatusPollingWait.Restart()

VcsPresStatusPollingWait = Wait(2, VcsPresStatusQuery)
VcsPresStatusPollingWait.Cancel()

def UpdateVcsLayouts():
    gl.portCodec.Update('InitCombination')
    if gl.isModVcsLayoutsShown:
        UpdateVcsLayoutsPollingWait.Restart()

gl.UpdateVcsLayouts = UpdateVcsLayouts

UpdateVcsLayoutsPollingWait = Wait(3, UpdateVcsLayouts)
UpdateVcsLayoutsPollingWait.Cancel()

def sendGVEStatus(command, value):
    GveId = gl.dctConfig['Codec']['GveId']
    gl.GVEServer.SendStatus(GveId, command, value)

def ConnectionStatus(command, value, qualifier):
    gl.logEvent('portCodec', command, value, qualifier)
    sendGVEStatus('Connection', value)
    for i in LstBtnModSettings5ConnStatus:
        i.SetState(1) if value == 'Connected' else i.SetState(0)
        i.SetText(value)
    for i in LstBtnShowModSettingsN:
        if DctBtnShowModSettingsN[i.ID]['Mod'] == 'ModSettingsHuaweiTE40':
            i.SetState(2) if value == 'Connected' else i.SetState(4)
    if value == 'Connected':
        pollingWait.Restart()
        reconnectTimer.Stop()
        gl.portCodec.Update('MicMute', None)
    else:
        reconnectTimer.Restart()

def ConferenceTypeStatus(command, value, qualifier):
    gl.logEvent('portCodec', command, value, qualifier)
    for i in LstLblHuaweiInfo: i.SetText(value)
    if value == 'No call':
        sendGVEStatus('Conf', 'Idle')
        if gl.systemState != 'PowerOff':
            hangupProcedure()
            spinner('Stop')
        if gl.portQR.ReadStatus('ConnectionStatus') == 'Connected':
            gl.portQR.Set('Notification', 'status',
                {'params': {'status': 'idle', 'reason': 'Disconnected by user'}})
    else:
        sendGVEStatus('Conf', 'InCall')
        setSystemState('Vcs')
        if gl.portQR.ReadStatus('ConnectionStatus') == 'Connected':
            gl.portQR.Set('Notification', 'status',
                {'params': {'status': 'inCall', 'dest': gl.phoneNumber}})
        VcsPresStatusQuery()

def SpeakerVolumeStatus(command, value, qualifier):
    gl.logEvent('portCodec', command, value, qualifier)
    for i in LstSldHuaweiVolume: i.SetFill(value)
    for i in LstLblHuaweiVolume: i.SetText(str(value))

def MicMuteStatus(command, value, qualifier):
    gl.logEvent('portCodec', command, value, qualifier)
    #gl.micMute = value
    shure(value)
    #for i in LstBtnVcsMicMute:
        #i.SetState(0) if value == 'On' else i.SetState(1)

def Codec_Status(command, value, qualifier):
    gl.logEvent('portCodec', command, value, qualifier)

def InitCombinationStatus(command, value, qualifier):
    gl.logEvent('portCodec', command, value, qualifier)
    try:
        modeList = sorted(value['modeList'])
        gl.vcsLayoutModeList = []
        for i in modeList:
            if i != 20: gl.vcsLayoutModeList.append(i)
        
        gl.vcsLayoutCurMode = value['curMode']
    except Exception as e:
        gl.logEvent('InitCombination ParseError')
        return
    setLayoutsBtns()

def sendPresState():
    if gl.portCodec.ReadStatus('Presentation') == 'Start':
        sendGVEStatus('Presentation', 'Local')
    elif gl.portCodec.ReadStatus('RemotePresentation') == 'Receiving':
        sendGVEStatus('Presentation', 'Remote')
    else:
        sendGVEStatus('Presentation', 'Off')

def PresentationStatus(command, value, qualifier):
    gl.logEvent('portCodec', command, value, qualifier)
    sendPresState()
    setVcsPres()

def RemotePresentationStatus(command, value, qualifier):
    gl.logEvent('portCodec', command, value, qualifier)
    sendPresState()

def sipReconnect():
    gl.logEvent('portCodec', 'SIP Reconnect')
    gl.portCodec.Set('SIPRegister', 'Disable')
    Wait(2, lambda: gl.portCodec.Set('SIPRegister', 'Enable'))
    @Wait(20)
    def checkSIP():
        if gl.portCodec.ReadStatus('SIPStatus') != 'Registered':
            sipReconnect()

def SipStatus(command, value, qualifier):    # 'Registered', 'Not Registered'
    gl.logEvent('portCodec', command, value, qualifier)
    sendGVEStatus('SIP', value)
    if value == 'Not Registered': sipReconnect()

def ResponseStatus(command, value, qualifier):
    if 'codec' in gl.dctLogLevel and gl.dctLogLevel['codec'] in ('2', '3', 'on'):
        command = qualifier['Command']
        headers = value['Headers']
        body = value['Body']
        txt = (
            '\r\nCodec Command: {}\r\n'
            '        Response    Headers:\r\n{}\r\n'
            '        Body:\r\n{}\r\n'
        )
        if (gl.dctLogLevel['codec'] == '2' and command != 'CallStatus') \
            or gl.dctLogLevel['codec'] in ('3', 'on'):
            gl.MessagingSystem.Send(txt.format(command, headers, body))

def ErrorStatus(command, value, qualifier):
    if 'codec' in gl.dctLogLevel and gl.dctLogLevel['codec'] not in ('off', '0'):
        gl.MessagingSystem.Send('\r\n{}\r\n'.format(value))

gl.portCodec.SubscribeStatus('ConnectionStatus', None, ConnectionStatus)
gl.portCodec.SubscribeStatus('CallStatus', None, Codec_Status)
#gl.portCodec.SubscribeStatus('CallTypeStatus', None, Codec_Status)
#gl.portCodec.SubscribeStatus('ConferenceStatus', None, Codec_Status)
#gl.portCodec.SubscribeStatus('ConferenceTypeStatus', None, ConferenceTypeStatus)
#gl.portCodec.SubscribeStatus('SpeakerVolume', None, SpeakerVolumeStatus)
#gl.portCodec.SubscribeStatus('MicMute', None, MicMuteStatus)
#gl.portCodec.SubscribeStatus('Response', None, ResponseStatus)
#gl.portCodec.SubscribeStatus('Error', None, ErrorStatus)
#gl.portCodec.SubscribeStatus('InitCombination', None, InitCombinationStatus)
#gl.portCodec.SubscribeStatus('Presentation', None, PresentationStatus)
#gl.portCodec.SubscribeStatus('RemotePresentation', None, RemotePresentationStatus)
#gl.portCodec.SubscribeStatus('SIPStatus', None, SipStatus)
#gl.portCodec.SubscribeStatus('SIPRegister', None, Codec_Status)


def Initialize():
    reconnectTimer.Restart()

Initialize()

gl.logEvent('*** deviceCodec ***')
