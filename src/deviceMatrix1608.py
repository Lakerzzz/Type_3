from extronlib.system import Wait
import globals as gl

from gui import switchPresSource
from gui import setBtnContent
from gui import setBtnVcsContent
from gui import LstSldMainVolume

from adminGUI import DctBtnShowModSettingsN, LstBtnShowModSettingsN
from adminGUI import LstBtnModSettingsIN1608_ConnStatus
from adminGUI import DctBtnModSettingsIN1608, LstBtnModSettingsIN1608
from adminGUI import LstLblModSettingsIN1608_Info
from adminGUI import DctBtnIN1608GainLabel, LstBtnIN1608GainLabel
from adminGUI import LstLblIN1608Out
from adminGUI import DctIN1608OutRes, LstBtnIN1608Resolution, LstBtnIN1608RefrRate
from adminGUI import DctBtnModSettingsIN1608_LampIn, LstBtnModSettingsIN1608_LampIn

def Initialize():
    gl.logEvent('*** deviceMatrix ***')
    gl.portMatrix.Connect()

def updateGroupOutputVolume():
    Wait(2, lambda: gl.portMatrix.Update('GroupOutputVolume', None))
    Wait(2.3, lambda: gl.portMatrix.Update('InputSignalStatus', {'Input': '1'}))
#    Wait(2.6, lambda: gl.portMatrix.Update('InputRemotePower', {'Input': '7'}))
#    Wait(2.9, lambda: gl.portMatrix.Update('InputRemotePower', {'Input': '8'}))
    @Wait(5)
    def fillSlider():
        gl.logEvent('portMatrix GroupOutputVolume {}'.format(gl.portMatrix.ReadStatus('GroupOutputVolume')))
        vol = gl.portMatrix.ReadStatus('GroupOutputVolume') if gl.portMatrix.ReadStatus('GroupOutputVolume') else -50
        for i in LstSldMainVolume: i.SetFill(vol)

def ConnectionStatus(command, value, qualifier):
    gl.logEvent('portMatrix', command, value, qualifier)
    GveId = gl.dctConfig['Matrix']['GveId']
    gl.GVEServer.SendStatus(GveId, 'Connection', value)
    if value == 'Connected':
        updateGroupOutputVolume()
        Wait(6, lambda: gl.deviceSettings('Matrix'))
    for i in LstBtnModSettingsIN1608_ConnStatus:
        i.SetState(1) if value == 'Connected' else i.SetState(0)
        i.SetText(value)
    for i in LstBtnShowModSettingsN:
        if DctBtnShowModSettingsN[i.ID]['Mod'] == 'ModSettingsIN1608':
            i.SetState(2) if value == 'Connected' else i.SetState(4)

def DeviceStatus(command, value, qualifier):
    gl.logEvent('portMatrix', command, value, qualifier)
    for i in LstBtnModSettingsIN1608:
        if DctBtnModSettingsIN1608[i.ID][0] == command:
            if DctBtnModSettingsIN1608[i.ID][2] == qualifier:
                i.SetState(1) if DctBtnModSettingsIN1608[i.ID][1] == value else i.SetState(0)

def sources():
    inp3 = gl.portMatrix.ReadStatus('InputSignalStatus', {'Input':'3'})
    inp7 = gl.portMatrix.ReadStatus('InputSignalStatus', {'Input':'7'})
    inp8 = gl.portMatrix.ReadStatus('InputSignalStatus', {'Input':'8'})
    
    if gl.systemState == 'Vcs':
        if (gl.vcsContentNumber == '3' and inp3 == 'Not Active') or\
           (gl.vcsContentNumber == '7' and inp7 == 'Not Active') or\
           (gl.vcsContentNumber == '8' and inp8 == 'Not Active'):
            gl.portCodec.Set('Presentation', 'Stop')
    
    setBtnContent()
    setBtnVcsContent()

#    'Wi-Fi Gate': '3', 'Luk 1': '7', 'Luk 2': '8'
inputPriority = ('0', '3', '7', '8')
activeInputs = ['0']

def InputSignalStatus(command, value, qualifier):    # 'Active'|'Not Active'
    global activeInputs
    gl.logEvent('portMatrix', command, value, qualifier)
    for i in LstBtnModSettingsIN1608_LampIn:
        if DctBtnModSettingsIN1608_LampIn[i.ID] == qualifier['Input']:
            i.SetState({'Active':1, 'Not Active':0}[value])
    
    sources()
    
    if qualifier['Input'] in inputPriority:
        if qualifier['Input'] in activeInputs and value == 'Not Active':
            activeInputs.remove(qualifier['Input'])
        elif qualifier['Input'] not in activeInputs and value == 'Active':
            activeInputs.append(qualifier['Input'])
        for i in inputPriority:
            if i in activeInputs: gl.autoInput = i
        if gl.presSourceNumber in inputPriority: gl.presSourceNumber = gl.autoInput
        if gl.systemState == 'Presentation': switchPresSource()

def TemperatureStatus(command, value, qualifier):
    differ = gl.temperatureMatrix - value
    if differ > 3 or differ < -3:
        gl.logEvent('portMatrix', command, value, qualifier)
    gl.temperatureMatrix = value
    for i in LstLblModSettingsIN1608_Info: i.SetText('Temperature: {}'.format(value))

def LineInputGainStatus(command, value, qualifier):
    gl.logEvent('portMatrix', command, value, qualifier)
    for i in LstBtnIN1608GainLabel:
        if DctBtnIN1608GainLabel[i.ID][1] == qualifier:
            i.SetText(str(value))

def HDCPOutputStatus(command, value, qualifier):
    gl.logEvent('portMatrix', command, value, qualifier)
    for i in LstLblIN1608Out:
        if i.ID == {'A':34401, 'B':34402, 'C':34403}[qualifier['Output']]:
            i.SetText('{}\r\n{}'.format(qualifier['Output'], value))

def OutputResolutionStatus(command, value, qualifier):
    gl.logEvent('portMatrix', command, value, qualifier)
    availableFrameRates = []
    for i in DctIN1608OutRes.items():
        if i[1][0] == DctIN1608OutRes[value][0]:
            availableFrameRates.append(i[1][1])
    for i in LstBtnIN1608Resolution:
        if i.ID == DctIN1608OutRes[value][0]: i.SetState(1)
        else: i.SetState(0)
    for i in LstBtnIN1608RefrRate:
        if i.ID == DctIN1608OutRes[value][1]: i.SetState(1)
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
#gl.portMatrix.SubscribeStatus('LoopOut', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('TestPattern', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('Temperature', None, TemperatureStatus)
gl.portMatrix.SubscribeStatus('LineInputGain', None, LineInputGainStatus)
gl.portMatrix.SubscribeStatus('HDCPOutputStatus', None, HDCPOutputStatus)
gl.portMatrix.SubscribeStatus('OutputResolution', None, OutputResolutionStatus)
gl.portMatrix.SubscribeStatus('OutputFormat', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('GroupMicMute', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('GroupProgramMute', None, DeviceStatus)
gl.portMatrix.SubscribeStatus('SwitchTransition', None, DeviceStatus)
#gl.portMatrix.SubscribeStatus('HDCPOutputMode', None, DeviceStatus)
#gl.portMatrix.SubscribeStatus('Log', None, Log)

Initialize()