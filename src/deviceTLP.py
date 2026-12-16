from extronlib import event

import globals as gl
from adminGUI import DctBtnShowModSettingsN, LstBtnShowModSettingsN
from adminGUI import LstBtnModSettingsTLP1_ConnStatus
from adminGUI import LstBtnModSettingsTLP2_ConnStatus

@event(gl.TLP_1, ['Online', 'Offline'])
def TLP_1Status(device, state):
    gl.logEvent('TLP_1', device, state)
    GveId = gl.dctConfig['TLP_1']['GveId']
    gl.GVEServer.SendStatus(GveId, 'Connection', state)
    gl.tlp_1State = state
    for i in LstBtnModSettingsTLP1_ConnStatus:
        i.SetState(1) if state == 'Online' else i.SetState(0)
        i.SetText(state)
    for i in LstBtnShowModSettingsN:
        if DctBtnShowModSettingsN[i.ID]['Mod'] == 'ModSettingsTLP1':
            i.SetState(2) if state == 'Online' else i.SetState(4)

if gl.TLP_2:
    @event(gl.TLP_2, ['Online', 'Offline'])
    def TLP_2Status(device, state):
        gl.logEvent('TLP_2', device, state)
        GveId = gl.dctConfig['TLP_2']['GveId']
        gl.GVEServer.SendStatus(GveId, 'Connection', state)
        gl.tlp_2State = state
        for i in LstBtnModSettingsTLP2_ConnStatus:
            i.SetState(1) if state == 'Online' else i.SetState(0)
            i.SetText(state)
        for i in LstBtnShowModSettingsN:
            if DctBtnShowModSettingsN[i.ID]['Mod'] == 'ModSettingsTLP2':
                i.SetState(2) if state == 'Online' else i.SetState(4)

gl.logEvent('*** deviceTLP ***')
