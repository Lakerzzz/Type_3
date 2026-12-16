import globals as gl
from adminGUI import DctBtnShowModSettingsN, LstBtnShowModSettingsN
from adminGUI import LstBtnModSettingsDTPTUSW1_ConnStatus
from adminGUI import DctBtnModSettingsDTPTUSW1, LstBtnModSettingsDTPTUSW1
from adminGUI import DctLblModSettingsDTPTUSW1_EDID, LstLblModSettingsDTPTUSW1_EDID
from adminGUI import LstBtnModSettingsDTPTUSW2_ConnStatus
from adminGUI import DctBtnModSettingsDTPTUSW2, LstBtnModSettingsDTPTUSW2
from adminGUI import DctLblModSettingsDTPTUSW2_EDID, LstLblModSettingsDTPTUSW2_EDID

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
        gl.portSwitcher1.Update('SignalStatus', {'Input': '1'})
        gl.deviceSettings('Switcher1')
    for i in LstBtnModSettingsDTPTUSW1_ConnStatus:
        i.SetState(1) if value == 'Connected' else i.SetState(0)
        i.SetText(value)
    for i in LstBtnShowModSettingsN:
        if DctBtnShowModSettingsN[i.ID]['Mod'] == 'ModSettingsDTPTUSW1':
            i.SetState(2) if value == 'Connected' else i.SetState(4)

def Status1(command, value, qualifier):
    gl.logEvent('portSwitcher1', command, value, qualifier)
    for i in LstBtnModSettingsDTPTUSW1:
        if DctBtnModSettingsDTPTUSW1[i.ID][0] == command:
            if DctBtnModSettingsDTPTUSW1[i.ID][2] == qualifier:
                i.SetState(1) if DctBtnModSettingsDTPTUSW1[i.ID][1] == value else i.SetState(0)
    if command == 'EDID':
        for i in LstLblModSettingsDTPTUSW1_EDID:
            if DctLblModSettingsDTPTUSW1_EDID[i.ID] == qualifier: i.SetText(value)

def SignalStatus1(command, value, qualifier):
    gl.logEvent('portSwitcher1', command, value, qualifier)
    for i in LstBtnModSettingsDTPTUSW1:
        if i.ID == {'0': None, '1':32201, '2':32202, '3':32203}[qualifier['Input']]:
            i.SetText('{}  {}'.format(qualifier['Input'], value))

def Log1(command, value, qualifier):
    if 'switcher1' in gl.dctLogLevel and gl.dctLogLevel['switcher1'] == 'on':
        gl.MessagingSystem.Send('portSwitcher1 {}: {}'.format(command, value))

gl.portSwitcher1.SubscribeStatus('ConnectionStatus', None, ConnectionStatus1)
gl.portSwitcher1.SubscribeStatus('HDCP', None, Status1)
gl.portSwitcher1.SubscribeStatus('Input', None, Status1)
gl.portSwitcher1.SubscribeStatus('AutoSwitchMode', None, Status1)
gl.portSwitcher1.SubscribeStatus('EDID', None, Status1)
gl.portSwitcher1.SubscribeStatus('SignalStatus', None, SignalStatus1)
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
            gl.portSwitcher2.Update('SignalStatus', {'Input': '1'})
            gl.deviceSettings('Switcher2')
        for i in LstBtnModSettingsDTPTUSW2_ConnStatus:
            i.SetState(1) if value == 'Connected' else i.SetState(0)
            i.SetText(value)
        for i in LstBtnShowModSettingsN:
            if DctBtnShowModSettingsN[i.ID]['Mod'] == 'ModSettingsDTPTUSW2':
                i.SetState(2) if value == 'Connected' else i.SetState(4)
    
    def Status2(command, value, qualifier):
        gl.logEvent('portSwitcher2', command, value, qualifier)
        for i in LstBtnModSettingsDTPTUSW2:
            if DctBtnModSettingsDTPTUSW2[i.ID][0] == command:
                if DctBtnModSettingsDTPTUSW2[i.ID][2] == qualifier:
                    i.SetState(1) if DctBtnModSettingsDTPTUSW2[i.ID][1] == value else i.SetState(0)
        if command == 'EDID':
            for i in LstLblModSettingsDTPTUSW2_EDID:
                if DctLblModSettingsDTPTUSW2_EDID[i.ID] == qualifier: i.SetText(value)
    
    def SignalStatus2(command, value, qualifier):
        gl.logEvent('portSwitcher2', command, value, qualifier)
        for i in LstBtnModSettingsDTPTUSW2:
            if i.ID == {'0': None, '1':32251, '2':32252, '3':32253}[qualifier['Input']]:
                i.SetText('{}  {}'.format(qualifier['Input'], value))
    
    def Log2(command, value, qualifier):
        if 'switcher2' in gl.dctLogLevel and gl.dctLogLevel['switcher2'] == 'on':
            gl.MessagingSystem.Send('portSwitcher2 {}: {}'.format(command, value))
    
    gl.portSwitcher2.SubscribeStatus('ConnectionStatus', None, ConnectionStatus2)
    gl.portSwitcher2.SubscribeStatus('HDCP', None, Status2)
    gl.portSwitcher2.SubscribeStatus('Input', None, Status2)
    gl.portSwitcher2.SubscribeStatus('AutoSwitchMode', None, Status2)
    gl.portSwitcher2.SubscribeStatus('EDID', None, Status2)
    gl.portSwitcher2.SubscribeStatus('SignalStatus', None, SignalStatus2)
    gl.portSwitcher2.SubscribeStatus('Log', None, Log2)

Initialize()

gl.logEvent('*** deviceSwitcher ***')
