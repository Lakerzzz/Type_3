from extronlib.system import Wait
import globals as gl
from adminGUI import DctBtnShowModSettingsN, LstBtnShowModSettingsN
from adminGUI import LstBtnModSettingsDMP64_ConnStatus
from adminGUI import LstLblModSettingsDMP64_Info
from adminGUI import LstBtnModSettingsDMP64_Label
from adminGUI import DctBtnModSettingsDMP64_Mixpoint, LstBtnModSettingsDMP64_Mixpoint

def Initialize():
    gl.logEvent('*** deviceDMP64 ***')
    gl.portDSP.Connect()

QUERY_DELAY = 0.3
QUERY_MODE = 'once'    #('once'|'loop')
QUERY_LIST = [('InputGain', {'Input': '{}'.format(i)}) for i in range(1,5)]
QUERY_LIST += [('ExpansionInputPremixerGain', {'Input': '{}'.format(i)}) for i in range(1,3)]
QUERY_LIST += [('OutputPostmixerTrim', {'Output': '{}'.format(i)}) for i in range(1,5)]
QUERY_LIST += [('OutputAttenuation', {'Output': '{}'.format(i)}) for i in range(1,5)]
QUERY_LIST += [('ExpansionOutputPostmixerTrim', {'Output': '{}'.format(i)}) for i in range(1,5)]
QUERY_LIST += [('ExpansionOutputAttenuation', {'Output': '{}'.format(i)})for i in range(1,5)]
QUERY_LIST += [('ExpansionOutputMute', {'Output': '{}'.format(i)}) for i in range(1,5)]
queryIndex = 0

def Query():
    global queryIndex
    command, qualifier = QUERY_LIST[queryIndex]
    gl.portDSP.Update(command, qualifier)
    queryIndex += 1
    if queryIndex >= len(QUERY_LIST):
        queryIndex = 0
        if QUERY_MODE == 'once':
            return
    pollingWait.Restart()

pollingWait = Wait(QUERY_DELAY, Query)
pollingWait.Cancel()

def ConnectionStatus(command, value, qualifier):
    gl.logEvent('portDSP', command, value, qualifier)
    GveId = gl.dctConfig['DSP']['GveId']
    gl.GVEServer.SendStatus(GveId, 'Connection', value)
    for i in LstBtnModSettingsDMP64_ConnStatus:
        i.SetState(1) if value == 'Connected' else i.SetState(0)
        i.SetText(value)
    for i in LstBtnShowModSettingsN:
        if DctBtnShowModSettingsN[i.ID]['Mod'] == 'ModSettingsDMP64':
            i.SetState(2) if value == 'Connected' else i.SetState(4)
    if value == 'Connected': 
        Wait(3, lambda: pollingWait.Restart())

def PartNumberStatus(command, value, qualifier):
    gl.logEvent('portDSP', command, value, qualifier)
    for i in LstLblModSettingsDMP64_Info:
        i.SetText('{}'.format(value))

def InputGainStatus(command, value, qualifier):
    gl.logEvent('portDSP', command, value, qualifier)
    for i in LstBtnModSettingsDMP64_Label:
        if i.ID == {'1': 39113, '2': 39123, '3': 39133, '4': 39143}[qualifier['Input']]:
            i.SetText(str(value))

def ExpansionInputPremixerGainStatus(command, value, qualifier):
    gl.logEvent('portDSP', command, value, qualifier)
    for i in LstBtnModSettingsDMP64_Label:
        if i.ID == {'1': 39153, '2': 39163}[qualifier['Input']]:
            i.SetText(str(value))

def OutputPostmixerTrimStatus(command, value, qualifier):
    gl.logEvent('portDSP', command, value, qualifier)
    for i in LstBtnModSettingsDMP64_Label:
        if i.ID == {'1': 39313, '2': 39323, '3': 39333, '4': 39343}[qualifier['Output']]:
            i.SetText(str(value))

def OutputAttenuationStatus(command, value, qualifier):
    gl.logEvent('portDSP', command, value, qualifier)
    for i in LstBtnModSettingsDMP64_Label:
        if i.ID == {'1': 39316, '2': 39326, '3': 39336, '4': 39346}[qualifier['Output']]:
            i.SetText(str(value))

def MixpointMuteStatus(command, value, qualifier):
    gl.logEvent('portDSP', command, value, qualifier)
    for i in LstBtnModSettingsDMP64_Mixpoint:
        if DctBtnModSettingsDMP64_Mixpoint[i.ID][0] == command:
            if DctBtnModSettingsDMP64_Mixpoint[i.ID][1]['Input'] == qualifier['Input'] and \
                DctBtnModSettingsDMP64_Mixpoint[i.ID][1]['Output'] == qualifier['Output']:
                    i.SetState(1) if value == 'Off' else i.SetState(0)

gl.portDSP.SubscribeStatus('ConnectionStatus', None, ConnectionStatus)
gl.portDSP.SubscribeStatus('PartNumber', None, PartNumberStatus)
gl.portDSP.SubscribeStatus('InputGain', None, InputGainStatus)
gl.portDSP.SubscribeStatus('ExpansionInputPremixerGain', None, ExpansionInputPremixerGainStatus)
gl.portDSP.SubscribeStatus('OutputPostmixerTrim', None, OutputPostmixerTrimStatus)
gl.portDSP.SubscribeStatus('OutputAttenuation', None, OutputAttenuationStatus)
gl.portDSP.SubscribeStatus('MixpointMute', None, MixpointMuteStatus)
gl.portDSP.SubscribeStatus('ExpansionBusMixpointMute', None, MixpointMuteStatus)

Initialize()