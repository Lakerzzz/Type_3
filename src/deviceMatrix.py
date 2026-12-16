from extronlib.system import Wait
import globals as gl

from gui import switchPresSource
from gui import setBtnContent
from gui import setBtnVcsContent
from gui import LstSldMainVolume

from adminGUI import DctBtnShowModSettingsN, LstBtnShowModSettingsN
from adminGUI import LstBtnModSettingsIN1808_ConnStatus
from adminGUI import DctBtnModSettingsIN1808, LstBtnModSettingsIN1808
from adminGUI import LstLblModSettingsIN1808_Info
from adminGUI import LstBtnIN1808GainLabel
from adminGUI import LstLblIN1808Out
from adminGUI import DctIN1808OutRes, LstBtnIN1808Resolution, LstBtnIN1808RefrRate
from adminGUI import DctBtnModSettingsIN1808_LampIn, LstBtnModSettingsIN1808_LampIn

def Initialize():
    gl.logEvent('*** deviceMatrix ***')
    gl.portMatrix.Connect()

def updateGroupOutputVolume():
    Wait(2, lambda: gl.portMatrix.Update('GroupOutputVolume', None))
    Wait(2.3, lambda: gl.portMatrix.Update('InputSignalStatus', {'Input': '1'}))
    Wait(2.6, lambda: gl.portMatrix.Update('InputRemotePower', {'Input': '7'}))
    Wait(2.9, lambda: gl.portMatrix.Update('InputRemotePower', {'Input': '8'}))
    @Wait(5)
    def fillSlider():
        gl.logEvent('portMatrix GroupOutputVolume {}'.format(gl.portMatrix.ReadStatus('GroupOutputVolume')))
        vol = gl.portMatrix.ReadStatus('GroupOutputVolume') if gl.portMatrix.ReadStatus('GroupOutputVolume') else -50
        for i in LstSldMainVolume: i.SetFill(vol)

def sendGVEStatus(command, value):
    GveId = gl.dctConfig['Matrix']['GveId']
    gl.GVEServer.SendStatus(GveId, command, value)

def ConnectionStatus(command, value, qualifier):
    gl.logEvent('portMatrix', command, value, qualifier)
    sendGVEStatus('Connection', value)
    if value == 'Connected':
        updateGroupOutputVolume()
        Wait(6, lambda: gl.deviceSettings('Matrix'))
    for i in LstBtnModSettingsIN1808_ConnStatus:
        i.SetState(1) if value == 'Connected' else i.SetState(0)
        i.SetText(value)
    for i in LstBtnShowModSettingsN:
        if DctBtnShowModSettingsN[i.ID]['Mod'] == 'ModSettingsIN1808':
            i.SetState(2) if value == 'Connected' else i.SetState(4)

def DeviceStatus(command, value, qualifier):
    gl.logEvent('portMatrix', command, value, qualifier)
    for i in LstBtnModSettingsIN1808:
        if DctBtnModSettingsIN1808[i.ID][0] == command:
            if DctBtnModSettingsIN1808[i.ID][2] == qualifier:
                i.SetState(1) if DctBtnModSettingsIN1808[i.ID][1] == value else i.SetState(0)

def checkLocalPres():
    inp3 = gl.portMatrix.ReadStatus('InputSignalStatus', {'Input':'3'})
    inp7 = gl.portMatrix.ReadStatus('InputSignalStatus', {'Input':'7'})
    inp8 = gl.portMatrix.ReadStatus('InputSignalStatus', {'Input':'8'})
    
    if gl.portCodec.ReadStatus('Presentation') == 'Start':
        if (gl.vcsContentNumber == '3' and inp3 == 'Not Active') or\
           (gl.vcsContentNumber == '7' and inp7 == 'Not Active') or\
           (gl.vcsContentNumber == '8' and inp8 == 'Not Active'):
            gl.portCodec.Set('Presentation', 'Stop')
            setBtnVcsContent()

#    'Wi-Fi Gate': '3', 'Luk 1': '7', 'Luk 2': '8'
inputPriority = ('0', '3', '7', '8')
activeInputs = ['0']

def InputSignalStatus(command, value, qualifier):    # 'Active'|'Not Active'
    global activeInputs
    gl.logEvent('portMatrix', command, value, qualifier)
    for i in LstBtnModSettingsIN1808_LampIn:
        if DctBtnModSettingsIN1808_LampIn[i.ID] == qualifier['Input']:
            i.SetState({'Active':1, 'Not Active':0}[value])
    
    setBtnContent()
    checkLocalPres()
    
    if qualifier['Input'] in inputPriority:
        if qualifier['Input'] in activeInputs and value == 'Not Active':
            activeInputs.remove(qualifier['Input'])
        elif qualifier['Input'] not in activeInputs and value == 'Active':
            activeInputs.append(qualifier['Input'])
        for i in inputPriority:
            if i in activeInputs: gl.autoInput = i
        if gl.dctSettings['SwitchMode'] == 'Auto' and gl.presSourceNumber in inputPriority:
            gl.presSourceNumber = gl.autoInput
        if gl.systemState == 'Presentation':
            switchPresSource()
        if gl.dctSettings['SwitchMode'] == 'Auto' and gl.portCodec.ReadStatus('Presentation') != 'Start':
            gl.vcsContentNumber = gl.autoInput
            setBtnVcsContent()
            if gl.vcsContentNumber != '0':
                gl.portMatrix.Set('LoopOut', gl.vcsContentNumber)
        if gl.autoInput in ('7','8'):
            sendGVEStatus('InputSignalStatus', 'On')
        else:
            sendGVEStatus('InputSignalStatus', 'Off')

def TemperatureStatus(command, value, qualifier):
    differ = gl.temperatureMatrix - value
    if differ > 3 or differ < -3:
        gl.logEvent('portMatrix', command, value, qualifier)
    gl.temperatureMatrix = value
    for i in LstLblModSettingsIN1808_Info: i.SetText('Temperature: {}'.format(value))

def EmbeddedInputGainStatus(command, value, qualifier):
    gl.logEvent('portMatrix', command, value, qualifier)
    for i in LstBtnIN1808GainLabel:
        if i.ID == {'1': 31061, '2': 31062, '3': 31063, '4': 31064, '5': 31065,
                    '6': 31066, '7': 31067, '8': 31068}[qualifier['Input']]:
            i.SetText(str(value))

def HDCPOutputStatus(command, value, qualifier):
    gl.logEvent('portMatrix', command, value, qualifier)
    for i in LstLblIN1808Out:
        if i.ID == {'1A':31401, '1B':31402, 'Loop Out':31403}[qualifier['Output']]:
            i.SetText('{}\r\n{}'.format(qualifier['Output'], value))

def OutputResolutionStatus(command, value, qualifier):
    gl.logEvent('portMatrix', command, value, qualifier)
    availableFrameRates = []
    for i in DctIN1808OutRes.items():
        if i[1][0] == DctIN1808OutRes[value][0]:
            availableFrameRates.append(i[1][1])
    for i in LstBtnIN1808Resolution:
        if i.ID == DctIN1808OutRes[value][0]: i.SetState(1)
        else: i.SetState(0)
    for i in LstBtnIN1808RefrRate:
        if i.ID == DctIN1808OutRes[value][1]: i.SetState(1)
        else: i.SetState(0)
        if i.ID in availableFrameRates: i.SetVisible(True)
        else: i.SetVisible(False)

def Log(command, value, qualifier):
    if 'matrix' in gl.dctLogLevel and gl.dctLogLevel['matrix'] == 'on':
        gl.MessagingSystem.Send('portMatrix {}: {}'.format(command, value))


gl.portMatrix.SubscribeStatus('ConnectionStatus', None, ConnectionStatus)
gl.portMatrix.SubscribeStatus('HDCPInputAuthorization', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('Input', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('InputSignalStatus', None, InputSignalStatus)
gl.portMatrix.SubscribeStatus('LoopOut', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('TestPattern', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('Temperature', None, TemperatureStatus)
gl.portMatrix.SubscribeStatus('EmbeddedInputGain', None, EmbeddedInputGainStatus)
gl.portMatrix.SubscribeStatus('HDCPOutputStatus', None, HDCPOutputStatus)
gl.portMatrix.SubscribeStatus('OutputResolution', None, OutputResolutionStatus)
gl.portMatrix.SubscribeStatus('OutputFormat', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('GroupMicMute', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('GroupProgramMute', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('SwitchTransition', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('HDCPOutputMode', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('InputRemotePower', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('OutputRemotePower', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('Log', None, Log)

Initialize()