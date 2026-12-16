import globals as gl

from adminGUI import DctBtnShowModSettingsN, LstBtnShowModSettingsN

from adminGUI import LstBtnModSettingsDTPTSW_1_ConnStatus
from adminGUI import DctBtnModSettingsDTPTSW_1, LstBtnModSettingsDTPTSW_1
from adminGUI import DctBtnModSettingsDTPTSW_1_LampIn, LstBtnModSettingsDTPTSW_1_LampIn
from adminGUI import DctLblModSettingsDTPTSW_1_EDID, LstLblModSettingsDTPTSW_1_EDID

from adminGUI import LstBtnModSettingsDTPTSW_2_ConnStatus
from adminGUI import DctBtnModSettingsDTPTSW_2, LstBtnModSettingsDTPTSW_2
from adminGUI import DctBtnModSettingsDTPTSW_2_LampIn, LstBtnModSettingsDTPTSW_2_LampIn
from adminGUI import DctLblModSettingsDTPTSW_2_EDID, LstLblModSettingsDTPTSW_2_EDID

def Initialize():
    gl.portSwitcher1.Connect()
    if gl.portSwitcher2: gl.portSwitcher2.Connect()

#===============================================================================
#                   Switcher1
#===============================================================================
def ConnectionStatus1(command, value, qualifier):
    gl.logEvent('portSwitcher1', command, value, qualifier)
    GveId = gl.dctConfig['Switcher1']['GveId']
    gl.GVEServer.SendStatus(GveId, 'Connection', value)
    if value == 'Connected':
        gl.portSwitcher1.Update('InputSignalStatus', {'Input': '1'})
        gl.deviceSettings('Switcher1')
    for i in LstBtnModSettingsDTPTSW_1_ConnStatus:
        i.SetState(1) if value == 'Connected' else i.SetState(0)
        i.SetText(value)
    for i in LstBtnShowModSettingsN:
        if DctBtnShowModSettingsN[i.ID]['Mod'] == 'ModSettingsDTPTSW_1':
            i.SetState(2) if value == 'Connected' else i.SetState(4)

def Status1(command, value, qualifier):
    gl.logEvent('portSwitcher1', command, value, qualifier)
    for i in LstBtnModSettingsDTPTSW_1:
        if DctBtnModSettingsDTPTSW_1[i.ID][0] == command:
            if DctBtnModSettingsDTPTSW_1[i.ID][2] == qualifier:
                i.SetState(1) if DctBtnModSettingsDTPTSW_1[i.ID][1] == value else i.SetState(0)
    if command == 'EDID':
        for i in LstLblModSettingsDTPTSW_1_EDID:
            if DctLblModSettingsDTPTSW_1_EDID[i.ID] == qualifier: i.SetText(value)

def InputSignalStatus1(command, value, qualifier):
    gl.logEvent('portSwitcher1', command, value, qualifier)
    for i in LstBtnModSettingsDTPTSW_1_LampIn:
        if DctBtnModSettingsDTPTSW_1_LampIn[i.ID] == qualifier['Input']:
            i.SetState({'Active':1, 'Not Active':0}[value])

def Log1(command, value, qualifier):
    if 'switcher1' in gl.dctLogLevel and gl.dctLogLevel['switcher1'] == 'on':
        gl.MessagingSystem.Send('portSwitcher1 {}: {}'.format(command, value))

gl.portSwitcher1.SubscribeStatus('ConnectionStatus', None, ConnectionStatus1)
gl.portSwitcher1.SubscribeStatus('HDCPInputAuthorization', None, Status1)
gl.portSwitcher1.SubscribeStatus('Input', None, Status1)
gl.portSwitcher1.SubscribeStatus('AutoSwitchMode', None, Status1)
gl.portSwitcher1.SubscribeStatus('EDID', None, Status1)
gl.portSwitcher1.SubscribeStatus('InputSignalStatus', None, InputSignalStatus1)
gl.portSwitcher1.SubscribeStatus('Log', None, Log1)


#===============================================================================
#                   Switcher2
#===============================================================================
if gl.portSwitcher2:
    def ConnectionStatus2(command, value, qualifier):
        gl.logEvent('portSwitcher2', command, value, qualifier)
        GveId = gl.dctConfig['Switcher2']['GveId']
        gl.GVEServer.SendStatus(GveId, 'Connection', value)
        if value == 'Connected':
            gl.portSwitcher2.Update('InputSignalStatus', {'Input': '1'})
            gl.deviceSettings('Switcher2')
        for i in LstBtnModSettingsDTPTSW_2_ConnStatus:
            i.SetState(1) if value == 'Connected' else i.SetState(0)
            i.SetText(value)
        for i in LstBtnShowModSettingsN:
            if DctBtnShowModSettingsN[i.ID]['Mod'] == 'ModSettingsDTPTSW_2':
                i.SetState(2) if value == 'Connected' else i.SetState(4)
    
    def Status2(command, value, qualifier):
        gl.logEvent('portSwitcher2', command, value, qualifier)
        for i in LstBtnModSettingsDTPTSW_2:
            if DctBtnModSettingsDTPTSW_2[i.ID][0] == command:
                if DctBtnModSettingsDTPTSW_2[i.ID][2] == qualifier:
                    i.SetState(1) if DctBtnModSettingsDTPTSW_2[i.ID][1] == value else i.SetState(0)
        if command == 'EDID':
            for i in LstLblModSettingsDTPTSW_2_EDID:
                if DctLblModSettingsDTPTSW_2_EDID[i.ID] == qualifier: i.SetText(value)
    
    def InputSignalStatus2(command, value, qualifier):
        gl.logEvent('portSwitcher2', command, value, qualifier)
        for i in LstBtnModSettingsDTPTSW_2_LampIn:
            if DctBtnModSettingsDTPTSW_2_LampIn[i.ID] == qualifier['Input']:
                i.SetState({'Active':1, 'Not Active':0}[value])
    
    def Log2(command, value, qualifier):
        if 'switcher2' in gl.dctLogLevel and gl.dctLogLevel['switcher2'] == 'on':
            gl.MessagingSystem.Send('portSwitcher2 {}: {}'.format(command, value))
    
    gl.portSwitcher2.SubscribeStatus('ConnectionStatus', None, ConnectionStatus2)
    gl.portSwitcher2.SubscribeStatus('HDCPInputAuthorization', None, Status2)
    gl.portSwitcher2.SubscribeStatus('Input', None, Status2)
    gl.portSwitcher2.SubscribeStatus('AutoSwitchMode', None, Status2)
    gl.portSwitcher2.SubscribeStatus('EDID', None, Status2)
    gl.portSwitcher2.SubscribeStatus('InputSignalStatus', None, InputSignalStatus2)
    gl.portSwitcher2.SubscribeStatus('Log', None, Log2)

Initialize()

gl.logEvent('*** deviceSwitcher ***')
