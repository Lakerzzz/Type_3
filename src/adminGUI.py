from extronlib import event
from extronlib.ui import Button, Knob, Label, Level, Slider
from extronlib.system import Wait, Ping

import json

import globals as gl
from gui import nightlyShutdown
from gui import setSystemMenu
from gui import setBtnContent
from gui import LstBtnUserSetCamMute
from gui import LstLblUserSetCamMute
from gui import LstBtnUserSetMicMute
from gui import LstLblUserSetMicMute
from gui import LstBtnUserSetShowFastNumbers
from gui import LstLblUserSetShowFastNumbers
from gui import LstBtnUserSetShowRecentNumbers
from gui import LstLblUserSetShowRecentNumbers
from gui import LstBtnUserSetShowQrCode
from gui import LstLblUserSetShowQrCode
from gui import LstBtnContent
from gui import LstBtnFastDial
from gui import LstBtnVcsRecord, LstLblVcsRecord
from gui import LstBtnShowModParticipants, LstLblShowModParticipants
from gui import LstBtnShowModUserSettings, LstBtnSetTheme
from gui import LstLblOffline3
from gui import LstLblOfflineQRCode1, LstLblOfflineQRCode2, LstLblOfflineQRCode3, LstLblOfflineQRCode4
from gui import LstLblHelpQRCode0
from gui import LstLblHelpQRCode1, LstLblHelpQRCode2, LstLblHelpQRCode3, LstLblHelpQRCode4
from gui import LstLblHelpDialerNum3, LstLblHelpDialer3
#===============================================================================
#                   ModSettingsPin
#===============================================================================
LstBtnHideModSettingsPin = [Button(i, 50000) for i in gl.LstTLP]
DctBtnSettingsPin = {50001:'1', 50002:'2', 50003:'3', 50004:'4', 50005:'5',
                     50006:'6', 50007:'7', 50008:'8', 50009:'9', 50010:'0'}
LstBtnSettingsPin = [Button(i, k) for i in gl.LstTLP for k in DctBtnSettingsPin]
LstLblSettingsPin = [Label(i, 50014) for i in gl.LstTLP]

enteredPin = ''
pinAttempts = 3

def resetPin():
    global enteredPin, pinAttempts
    enteredPin = ''
    pinAttempts = 3
    for i in LstLblSettingsPin: i.SetText('Enter Pin')

@event(LstBtnHideModSettingsPin, ['Pressed', 'Released'])
def LstBtnHideModSettingsPinEvent(button, state):
    global enteredPin, pinAttempts
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsPin', 'Hide')
        resetPin()

@event(LstBtnSettingsPin, ['Pressed', 'Released'])
def LstBtnSettingsPinEvent(button, state):
    global enteredPin, pinAttempts
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        enteredPin += DctBtnSettingsPin[button.ID]
        for i in LstLblSettingsPin: i.SetText('* '*len(enteredPin))
        if len(enteredPin) == len(gl.dctConfig['SettingsPin']):
            if enteredPin == gl.dctConfig['SettingsPin']:
                setSystemMenu(button.Host, 'ModSettingsPin', 'Hide')
                setSystemMenu(button.Host, 'ModSettings', 'Show')
                resetPin()
            else:
                if pinAttempts > 1:
                    for i in LstLblSettingsPin: i.SetText('Wrong value, try again')
                    pinAttempts -= 1
                    enteredPin = ''
                else:
                    setSystemMenu(button.Host, 'ModSettingsPin', 'Hide')
                    resetPin()
    else:
        button.SetState(0)

#===============================================================================
#                   ModSettings
#===============================================================================
LstBtnHideModSettings = [Button(i, 30000, holdTime=2) for i in gl.LstTLP]
LstBtnModSettingsNightlyUpDown = [Button(i, k, holdTime=0.5, repeatTime=0.3) for i in gl.LstTLP for k in (30103,30104)]    # 'MotionDetectorTimer'
LstBtnModSettingsNightlyShutdownLabel = [Button(i, 30105) for i in gl.LstTLP]
LstBtnModSettingsNightlyShutdownOnOff = [Button(i, 30106) for i in gl.LstTLP]
LstBtnModSettingsMotionUpDown = [Button(i, k, holdTime=0.5, repeatTime=0.3) for i in gl.LstTLP for k in (30107,30108)]    # 'MotionDetectorTimer'
LstBtnModSettingsMotionLabel = [Button(i, 30109) for i in gl.LstTLP]
LstBtnControllerReboot = [Button(i, 30201, holdTime=2) for i in gl.LstTLP]
LstBtnAdmSetExtendMenu = [Button(i, 30301) for i in gl.LstTLP]
LstBtnAdmSetVipHelp = [Button(i, 30302) for i in gl.LstTLP]
LstBtnAdmSetShowCalendar = [Button(i, 30303) for i in gl.LstTLP]
LstBtnAdmSetShowInput2Button = [Button(i, 30304) for i in gl.LstTLP]
LstBtnAdmSetShowInput4Button = [Button(i, 30305) for i in gl.LstTLP]
LstBtnAdmSetShowInput5Button = [Button(i, 30306) for i in gl.LstTLP]
LstBtnAdmSetShowInput6Button = [Button(i, 30307) for i in gl.LstTLP]
LstBtnAdmSetShowAutoprot = [Button(i, 30308) for i in gl.LstTLP]
LstBtnAdmSetShowFastNumbers = [Button(i, 30309) for i in gl.LstTLP]
LstBtnAdmSetShowRecentNumbers = [Button(i, 30310) for i in gl.LstTLP]
LstBtnAdmSetShowQrCode = [Button(i, 30311) for i in gl.LstTLP]
LstBtnAdmSetCamMute = [Button(i, 30312) for i in gl.LstTLP]
LstBtnAdmSetMicMute = [Button(i, 30313) for i in gl.LstTLP]
LstBtnAdmSetShowRecButton = [Button(i, 30314) for i in gl.LstTLP]
LstBtnAdmSetShowPartButton = [Button(i, 30315) for i in gl.LstTLP]
DctBtnAdmSetSoundbarModel = {
    30331: 'YAS107',
    30332: 'YAS108',
    30333: 'YAS109',
    30334: 'BOSE300',
}
LstBtnAdmSetSoundbarModel = [Button(i, k) for i in gl.LstTLP for k in DctBtnAdmSetSoundbarModel]


DctBtnShowModSettingsN = {}
for i in range(30001,30013): DctBtnShowModSettingsN[i] = {}

DctBtnShowModSettingsN[30001]['BtnText'] = 'Коммутатор\r\nExtron IN1808\r\n{}'.format(gl.dctConfig['Matrix']['IPAddress'])
DctBtnShowModSettingsN[30001]['Mod'] = 'ModSettingsIN1808'

DctBtnShowModSettingsN[30002]['BtnText'] = 'ЖК панель 1\r\nLG 65UL3E\r\nCOM2'
DctBtnShowModSettingsN[30002]['Mod'] = 'ModSettingsLCD1'

DctBtnShowModSettingsN[30003]['BtnText'] = 'ЖК панель 2\r\nLG 65UL3E\r\nCOM3'
DctBtnShowModSettingsN[30003]['Mod'] = 'ModSettingsLCD2'

DctBtnShowModSettingsN[30004]['BtnText'] = 'Кодек\r\nHuawei TE50\r\n{}'.format(gl.dctConfig['Codec']['IPAddress'])
DctBtnShowModSettingsN[30004]['Mod'] = 'ModSettingsHuaweiTE40'

DctBtnShowModSettingsN[30005]['BtnText'] = 'Аудиопроцессор\r\nDMP 64 Plus C AT\r\n{}'.format(gl.dctConfig['DSP']['IPAddress'])
DctBtnShowModSettingsN[30005]['Mod'] = 'ModSettingsDMP64'

DctBtnShowModSettingsN[30006]['BtnText'] = 'Саундбар\r\nIR port 1'
DctBtnShowModSettingsN[30006]['Mod'] = 'ModSettingsSoundbar'

DctBtnShowModSettingsN[30007]['BtnText'] = 'Переключатель 1\r\nDTP T USW 233\r\n{}:2001'.format(gl.dctConfig['Matrix']['IPAddress'])
DctBtnShowModSettingsN[30007]['Mod'] = 'ModSettingsDTPTUSW1'

DctBtnShowModSettingsN[30008]['BtnText'] = ''
DctBtnShowModSettingsN[30008]['Mod'] = ''

DctBtnShowModSettingsN[30009]['BtnText'] = 'Панель управл. 1\r\nTLP Pro 725T'
DctBtnShowModSettingsN[30009]['Mod'] = 'ModSettingsTLP1'

DctBtnShowModSettingsN[30010]['BtnText'] = ''
DctBtnShowModSettingsN[30010]['Mod'] = ''

DctBtnShowModSettingsN[30011]['BtnText'] = ''
DctBtnShowModSettingsN[30011]['Mod'] = ''

DctBtnShowModSettingsN[30012]['BtnText'] = ''
DctBtnShowModSettingsN[30012]['Mod'] = ''

if gl.TLP_2:
    DctBtnShowModSettingsN[30010]['BtnText'] = 'Панель управл. 2\r\nTLP Pro 725T'
    DctBtnShowModSettingsN[30010]['Mod'] = 'ModSettingsTLP2'
if gl.portSwitcher2:
    DctBtnShowModSettingsN[30008]['BtnText'] = 'Переключатель 2\r\nDTP T USW 233\r\n{}:2002'.format(gl.dctConfig['Matrix']['IPAddress'])
    DctBtnShowModSettingsN[30008]['Mod'] = 'ModSettingsDTPTUSW2'

LstBtnShowModSettingsN = [Button(i, k) for i in gl.LstTLP for k in DctBtnShowModSettingsN]

for i in LstBtnShowModSettingsN:
    i.SetText(DctBtnShowModSettingsN[i.ID]['BtnText'])
    if DctBtnShowModSettingsN[i.ID]['BtnText'] == '': i.SetVisible(False)

LstLblModSettingsAll = [Label(i, 9999) for i in gl.LstTLP]

@event(LstBtnHideModSettings, ['Pressed', 'Tapped', 'Held'])
def LstBtnHideModSettingsEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettings', 'Hide')
        setSystemMenu(button.Host, 'ModSettingsPin', 'Hide')
        gl.saveSettings()
        Initialize()
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnShowModSettingsN, 'Pressed')
def LstBtnShowModSettingsNEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, DctBtnShowModSettingsN[button.ID]['Mod'], 'Show')

@event(LstBtnModSettingsNightlyShutdownOnOff, 'Pressed')
def LstBtnModSettingsNightlyShutdownOnOffEvent(button, state):
    gl.logEvent(button, state)
    if gl.dctSettings['NightlyShutdown'][0] == False:
        for i in LstBtnModSettingsNightlyShutdownOnOff: i.SetState(1)
        gl.dctSettings['NightlyShutdown'][0] = True
    else:
        for i in LstBtnModSettingsNightlyShutdownOnOff: i.SetState(0)
        gl.dctSettings['NightlyShutdown'][0] = False

@event(LstBtnModSettingsNightlyUpDown, ['Pressed', 'Released', 'Tapped', 'Repeated'])
def LstBtnModSettingsNightlyUpDown(button, state):
    gl.logEvent(button, state)
    timeOff = gl.dctSettings['NightlyShutdown'][1]
    if state == 'Pressed':
        button.SetState(1)
    if state in ('Tapped', 'Repeated'):
        step = {'Tapped':1, 'Repeated':30}[state]
        if button.ID == 30103: timeOff -= step
        elif button.ID == 30104: timeOff += step
        if timeOff < 0: timeOff = 1439
        if timeOff > 1439: timeOff = 0
        for i in LstBtnModSettingsNightlyShutdownLabel:
            i.SetText('в {}'.format(gl.minutesToString(timeOff)[:5]))
        gl.dctSettings['NightlyShutdown'][1] = timeOff
    if state in ('Released', 'Tapped'):
        button.SetState(0)

@event(LstBtnModSettingsMotionUpDown, ['Pressed', 'Released', 'Tapped', 'Repeated'])
def LstBtnModSettingsMotionUpDownEvent(button, state):
    gl.logEvent(button, state)
    mdtimer = gl.dctSettings['MotionDetectorTimer']
    if state == 'Pressed':
        button.SetState(1)
    if state in ('Pressed', 'Repeated'):
        step = {'Pressed':1, 'Repeated':10}[state]
        if button.ID == 30107: mdtimer -= step
        elif button.ID == 30108: mdtimer += step
        if mdtimer < 0: mdtimer = 0
        if mdtimer > 120: mdtimer = 120
        gl.dctSettings['MotionDetectorTimer'] = mdtimer
        for i in LstBtnModSettingsMotionLabel:
            i.SetText(str(mdtimer)) if mdtimer > 0 else i.SetText('---')
    if state in ('Released', 'Tapped'):
        button.SetState(0)

@event(LstBtnAdmSetExtendMenu, 'Pressed')
def LstBtnAdmSetExtendMenuEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface']['showExtendMenu'] = \
        {True:False, False:True}[gl.dctSettings['Interface']['showExtendMenu']]
    gl.saveSettings()
    Initialize()

@event(LstBtnAdmSetVipHelp, 'Pressed')
def LstBtnAdmSetVipHelpEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface']['vipHelp'] = \
        {True:False, False:True}[gl.dctSettings['Interface']['vipHelp']]
    gl.saveSettings()
    Initialize()

@event(LstBtnAdmSetShowCalendar, 'Pressed')
def LstBtnAdmSetShowCalendarEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface']['showCalendar'] = \
        {True:False, False:True}[gl.dctSettings['Interface']['showCalendar']]
    gl.saveSettings()
    Initialize()

@event(LstBtnAdmSetShowInput2Button, 'Pressed')
def LstBtnAdmSetShowInput2ButtonEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface']['Input2Button']['Show'] = \
        {True:False, False:True}[gl.dctSettings['Interface']['Input2Button']['Show']]
    gl.saveSettings()
    Initialize()

@event(LstBtnAdmSetShowInput4Button, 'Pressed')
def LstBtnAdmSetShowInput4ButtonEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface']['Input4Button']['Show'] = \
        {True:False, False:True}[gl.dctSettings['Interface']['Input4Button']['Show']]
    gl.saveSettings()
    Initialize()

@event(LstBtnAdmSetShowInput5Button, 'Pressed')
def LstBtnAdmSetShowInput5ButtonEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface']['Input5Button']['Show'] = \
        {True:False, False:True}[gl.dctSettings['Interface']['Input5Button']['Show']]
    gl.saveSettings()
    Initialize()

@event(LstBtnAdmSetShowInput6Button, 'Pressed')
def LstBtnAdmSetShowInput6ButtonEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface']['Input6Button']['Show'] = \
        {True:False, False:True}[gl.dctSettings['Interface']['Input6Button']['Show']]
    gl.saveSettings()
    Initialize()

@event(LstBtnAdmSetShowAutoprot, 'Pressed')
def LstBtnAdmSetShowAutoprotEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface']['showAutoprot'] = \
        {True:False, False:True}[gl.dctSettings['Interface']['showAutoprot']]
    gl.saveSettings()
    Initialize()

@event(LstBtnUserSetShowFastNumbers + LstBtnAdmSetShowFastNumbers, 'Pressed')
def LstBtnSetShowFastNumbersEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface']['showFastNumbers'] = \
        {True:False, False:True}[gl.dctSettings['Interface']['showFastNumbers']]
    gl.saveSettings()
    Initialize()

@event(LstBtnUserSetShowRecentNumbers + LstBtnAdmSetShowRecentNumbers, 'Pressed')
def LstBtnSetShowRecentNumbersEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface']['showRecentNumbers'] = \
        {True:False, False:True}[gl.dctSettings['Interface']['showRecentNumbers']]
    gl.saveSettings()
    Initialize()

@event(LstBtnUserSetShowQrCode + LstBtnAdmSetShowQrCode, 'Pressed')
def LstBtnSetShowQrCodeEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface']['showQrCode'] = \
        {True:False, False:True}[gl.dctSettings['Interface']['showQrCode']]
    gl.saveSettings()
    Initialize()

@event(LstBtnUserSetCamMute + LstBtnAdmSetCamMute, 'Pressed')
def LstBtnSetCamMuteEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['CamMuteOnConnect'] = \
        {'On':'Off', 'Off':'On'}[gl.dctSettings['CamMuteOnConnect']]
    gl.saveSettings()
    Initialize()

@event(LstBtnUserSetMicMute + LstBtnAdmSetMicMute, 'Pressed')
def LstBtnSetMicMuteEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['MicMuteOnConnect'] = \
        {'On':'Off', 'Off':'On'}[gl.dctSettings['MicMuteOnConnect']]
    gl.saveSettings()
    Initialize()

@event(LstBtnAdmSetShowRecButton, 'Pressed')
def LstBtnAdmSetShowRecButtonEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface']['showRecButton'] = \
        {True:False, False:True}[gl.dctSettings['Interface']['showRecButton']]
    if gl.dctSettings['Interface']['showRecButton'] == True:
        gl.dctSettings['Interface']['showPartButton'] = True 
        
    gl.saveSettings()
    Initialize()

@event(LstBtnAdmSetShowPartButton, 'Pressed')
def LstBtnAdmSetShowPartButtonEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface']['showPartButton'] = \
        {True:False, False:True}[gl.dctSettings['Interface']['showPartButton']]
    if gl.dctSettings['Interface']['showPartButton'] == False:
        gl.dctSettings['Interface']['showRecButton'] = False
    gl.saveSettings()
    Initialize()

@event(LstBtnAdmSetSoundbarModel, 'Pressed')
def LstBtnAdmSetSoundbarModelEvent(button, state):
    gl.logEvent(button, state)
    gl.dctConfig['BoseYamahaTv']['Model'] = DctBtnAdmSetSoundbarModel[button.ID]
    gl.saveConfig()
    Initialize()

@event(LstBtnControllerReboot, ['Pressed', 'Tapped', 'Held'])
def LstBtnControllerRebootEvent(button, state):
    global rebootCntdwn, rebootState
    gl.logEvent(button, state)
    if button.State in (0,1):
        if state == 'Pressed':
            button.SetState(1)
        elif state == 'Held':
            button.SetState(2)
            rebootCntdwn = 90
            rebootState = 'Run'
            rebootCountdown()
        else:
            button.SetState(0)
    else:
        if state == 'Pressed':
            button.SetState(3)
        elif state == 'Held':
            rebootCntdwn = 0
        else:
            button.SetState(0)
            rebootState = 'Stop'
            for i in LstBtnControllerReboot:
                i.SetText('Reboot controller !\n(hold 2 sec)')

rebootCntdwn = 90
rebootState = 'Stop'

def rebootCountdown():
    global rebootCntdwn, rebootState
    if rebootState == 'Run':
        for i in LstBtnControllerReboot:
            i.SetText('')
            i.SetText('Controller will reboot\nafter {} sec\nPress - to cancel\nHold - to reboot right now'.format(rebootCntdwn))
        if rebootCntdwn == 0:
            for i in LstBtnControllerReboot:
                i.SetState(0)
                i.SetText('Reboot controller !\n(hold 2 sec)')
            for i in gl.LstTLP: i.HideAllPopups()
            rebootState = 'Stop'
            gl.Processor.Reboot()
        rebootCntdwn -= 1
        Wait(1, rebootCountdown)


queryIndex = 0
updateState = 'Stop'
updateList = []
updateButton = None
updatePort = None

def settingsUpdate(button=None, state=None, port=None, queryList = None):
    global queryIndex, updateState, updateList, updateButton, updatePort
    if button == 'Stop':
        updateState = 'Stop'
        if updateButton: updateButton.SetText('Update\r\n(hold - loop)')
        pollingWait.Cancel()
        return
    queryIndex = 0
    updateList = queryList
    updateButton = button
    updatePort = port
    if state == 'Pressed':
        button.SetState(1)
    if state == 'Tapped':
        button.SetState(0)
        if updateState != 'Stop':
            updateState = 'Stop'
            button.SetText('Update\r\n(hold - loop)')
            pollingWait.Cancel()
        else:
            updateState = 'Once'
            button.SetText('Updating\r\n(press - stop)')
            pollingWait.Restart()
    if state == 'Held':
        button.SetState(0)
        updateState = 'Loop'
        button.SetText('Updating\r\n(press - stop)')
        pollingWait.Restart()

def updateRoutine():
    global queryIndex, updateState
    command, qualifier = updateList[queryIndex]
    updateButton.SetState(1)
    for i in LstLblModSettingsAll: i.SetText(command)
    updatePort.Update(command, qualifier)
    @Wait(0.2)
    def clearLabel():
        updateButton.SetState(0)
        for i in LstLblModSettingsAll: i.SetText('')
    queryIndex += 1
    if queryIndex >= len(updateList):
        queryIndex = 0
        if updateState == 'Once':
            updateState = 'Stop'
            updateButton.SetText('Update\r\n(hold - loop)')
            return
    if updateState != 'Stop':
        pollingWait.Restart()

pollingWait = Wait(0.3, updateRoutine)
pollingWait.Cancel()

#===============================================================================
#                   ModSettingsIN1808
#===============================================================================
# Switcher IN1808
LstBtnModSettingsIN1808_Hide = [Button(i, 31000, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsIN1808 = [Label(i, 31001) for i in gl.LstTLP]
LstBtnModSettingsIN1808_ConnStatus = [Button(i, 31002) for i in gl.LstTLP]
LstBtnModSettingsIN1808_Update = [Button(i, 31003, holdTime=1) for i in gl.LstTLP]
LstLblModSettingsIN1808_Info = [Label(i, 31901) for i in gl.LstTLP]

DctBtnModSettingsIN1808 = {
    31013: ('HDCPInputAuthorization', 'On',  {'Input': '2'}),
    31014: ('HDCPInputAuthorization', 'Off', {'Input': '2'}),
    31015: ('HDCPInputAuthorization', 'On',  {'Input': '3'}),
    31016: ('HDCPInputAuthorization', 'Off', {'Input': '3'}),
    31017: ('HDCPInputAuthorization', 'On',  {'Input': '4'}),
    31018: ('HDCPInputAuthorization', 'Off', {'Input': '4'}),
    31019: ('HDCPInputAuthorization', 'On',  {'Input': '5'}),
    31020: ('HDCPInputAuthorization', 'Off', {'Input': '5'}),
    31021: ('HDCPInputAuthorization', 'On',  {'Input': '6'}),
    31022: ('HDCPInputAuthorization', 'Off', {'Input': '6'}),
    31023: ('HDCPInputAuthorization', 'On',  {'Input': '7'}),
    31024: ('HDCPInputAuthorization', 'Off', {'Input': '7'}),
    31025: ('HDCPInputAuthorization', 'On',  {'Input': '8'}),
    31026: ('HDCPInputAuthorization', 'Off', {'Input': '8'}),
    
    31031: ('Input', '1', {'Type': 'Audio/Video'}),
    31032: ('Input', '2', {'Type': 'Audio/Video'}),
    31033: ('Input', '3', {'Type': 'Audio/Video'}),
    31034: ('Input', '4', {'Type': 'Audio/Video'}),
    31035: ('Input', '5', {'Type': 'Audio/Video'}),
    31036: ('Input', '6', {'Type': 'Audio/Video'}),
    31037: ('Input', '7', {'Type': 'Audio/Video'}),
    31038: ('Input', '8', {'Type': 'Audio/Video'}),
    
    31071: ('LoopOut', '1', None),
    31072: ('LoopOut', '2', None),
    31073: ('LoopOut', '3', None),
    31074: ('LoopOut', '4', None),
    31075: ('LoopOut', '5', None),
    31076: ('LoopOut', '6', None),
    31077: ('LoopOut', '7', None),
    31078: ('LoopOut', '8', None),
    
    31301: ('SwitchTransition', 'Cut Through Black',  None),
    31302: ('SwitchTransition', 'Fade Through Black', None),
    31303: ('SwitchTransition', 'Seamless Fade',      None),
    31304: ('SwitchTransition', 'Seamless Cut',       None),
    
    31501: ('OutputFormat', 'Auto',                 {'Output': '1A'}),
    31502: ('OutputFormat', 'DVI RGB 444',          {'Output': '1A'}),
    31503: ('OutputFormat', 'HDMI RGB 444 Full',    {'Output': '1A'}),
    31504: ('OutputFormat', 'HDMI RGB 444 Limited', {'Output': '1A'}),
    31505: ('OutputFormat', 'HDMI YUV 444 Limited', {'Output': '1A'}),
    31506: ('OutputFormat', 'HDMI YUV 422 Limited', {'Output': '1A'}),
    31511: ('OutputFormat', 'Auto',                 {'Output': '1B'}),
    31512: ('OutputFormat', 'DVI RGB 444',          {'Output': '1B'}),
    31513: ('OutputFormat', 'HDMI RGB 444 Full',    {'Output': '1B'}),
    31514: ('OutputFormat', 'HDMI RGB 444 Limited', {'Output': '1B'}),
    31515: ('OutputFormat', 'HDMI YUV 444 Limited', {'Output': '1B'}),
    31516: ('OutputFormat', 'HDMI YUV 422 Limited', {'Output': '1B'}),
    31521: ('OutputFormat', 'Auto',                 {'Output': 'Loop Out'}),
    31522: ('OutputFormat', 'DVI RGB 444',          {'Output': 'Loop Out'}),
    31523: ('OutputFormat', 'HDMI RGB 444 Full',    {'Output': 'Loop Out'}),
    31524: ('OutputFormat', 'HDMI RGB 444 Limited', {'Output': 'Loop Out'}),
    31525: ('OutputFormat', 'HDMI YUV 444 Limited', {'Output': 'Loop Out'}),
    31526: ('OutputFormat', 'HDMI YUV 422 Limited', {'Output': 'Loop Out'}),
    
    31531: ('HDCPOutputMode', 'Off',                                            {'Output': '1A'}),
    31532: ('HDCPOutputMode', 'Follow Input',                                   {'Output': '1A'}),
    31533: ('HDCPOutputMode', 'Always Encrypt Output',                          {'Output': '1A'}),
    31534: ('HDCPOutputMode', 'Follow Input (with continuous trials)',          {'Output': '1A'}),
    31535: ('HDCPOutputMode', 'Always Encrypt Output (with continuous trials)', {'Output': '1A'}),
    31541: ('HDCPOutputMode', 'Off',                                            {'Output': '1B'}),
    31542: ('HDCPOutputMode', 'Follow Input',                                   {'Output': '1B'}),
    31543: ('HDCPOutputMode', 'Always Encrypt Output',                          {'Output': '1B'}),
    31544: ('HDCPOutputMode', 'Follow Input (with continuous trials)',          {'Output': '1B'}),
    31545: ('HDCPOutputMode', 'Always Encrypt Output (with continuous trials)', {'Output': '1B'}),
    31551: ('HDCPOutputMode', 'Off',                                            {'Output': 'Loop Out'}),
    31552: ('HDCPOutputMode', 'Follow Input',                                   {'Output': 'Loop Out'}),
    31553: ('HDCPOutputMode', 'Always Encrypt Output',                          {'Output': 'Loop Out'}),
    31554: ('HDCPOutputMode', 'Follow Input (with continuous trials)',          {'Output': 'Loop Out'}),
    31555: ('HDCPOutputMode', 'Always Encrypt Output (with continuous trials)', {'Output': 'Loop Out'}),
    
    31321: ('TestPattern', 'Off', None),
    31322: ('TestPattern', 'Crop', None),
    31323: ('TestPattern', 'Alternating Pixels', None),
    31324: ('TestPattern', 'Crosshatch', None),
    31325: ('TestPattern', 'Color Bars', None),
    31326: ('TestPattern', 'Grayscale', None),
    31327: ('TestPattern', 'Audio Test', None),
    
    31211: ('InputRemotePower',  'No Remote Power', {'Input':'7'}),
    31212: ('InputRemotePower',  'DTP 12 VDC',      {'Input':'7'}),
    31213: ('InputRemotePower',  'DTP2 48 VDC',     {'Input':'7'}),
    31221: ('InputRemotePower',  'No Remote Power', {'Input':'8'}),
    31222: ('InputRemotePower',  'DTP 12 VDC',      {'Input':'8'}),
    31223: ('InputRemotePower',  'DTP2 48 VDC',     {'Input':'8'}),
    31231: ('OutputRemotePower', 'No Remote Power', None),
    31232: ('OutputRemotePower', 'DTP 12 VDC',      None),
    31233: ('OutputRemotePower', 'DTP2 48 VDC',     None),
    
    31311: ('GroupMicMute',      'On', None),
    31312: ('GroupMicMute',      'Off', None),
    31313: ('GroupProgramMute',  'On', None),
    31314: ('GroupProgramMute',  'Off', None),
}

LstBtnModSettingsIN1808 = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSettingsIN1808]

for i in LstBtnModSettingsIN1808:
    if i.ID in (31213, 31223, 31233): i.SetEnable(False) # to prevent equipment burnout

LstLblIN1808Out = [Label(i, k) for i in gl.LstTLP for k in range(31401,31404)]
LstBtnIN1808GainLabel = [Button(i, k) for i in gl.LstTLP for k in range(31061,31069)]
DctBtnIN1808InGainUpDown = {
    31041:('EmbeddedInputGain', {'Input':'1'}, 'Up',   -18, 24),
    31042:('EmbeddedInputGain', {'Input':'2'}, 'Up',   -18, 24),
    31043:('EmbeddedInputGain', {'Input':'3'}, 'Up',   -18, 24),
    31044:('EmbeddedInputGain', {'Input':'4'}, 'Up',   -18, 24),
    31045:('EmbeddedInputGain', {'Input':'5'}, 'Up',   -18, 24),
    31046:('EmbeddedInputGain', {'Input':'6'}, 'Up',   -18, 24),
    31047:('EmbeddedInputGain', {'Input':'7'}, 'Up',   -18, 24),
    31048:('EmbeddedInputGain', {'Input':'8'}, 'Up',   -18, 24),
    
    31051:('EmbeddedInputGain', {'Input':'1'}, 'Down', -18, 24),
    31052:('EmbeddedInputGain', {'Input':'2'}, 'Down', -18, 24),
    31053:('EmbeddedInputGain', {'Input':'3'}, 'Down', -18, 24),
    31054:('EmbeddedInputGain', {'Input':'4'}, 'Down', -18, 24),
    31055:('EmbeddedInputGain', {'Input':'5'}, 'Down', -18, 24),
    31056:('EmbeddedInputGain', {'Input':'6'}, 'Down', -18, 24),
    31057:('EmbeddedInputGain', {'Input':'7'}, 'Down', -18, 24),
    31058:('EmbeddedInputGain', {'Input':'8'}, 'Down', -18, 24),
}
LstBtnIN1808InGainUpDown = [Button(i, k, holdTime=0.5, repeatTime=0.3) for i in gl.LstTLP for k in DctBtnIN1808InGainUpDown]

DctBtnModSettingsIN1808_LampIn = {
    31081: '1',
    31082: '2',
    31083: '3',
    31084: '4',
    31085: '5',
    31086: '6',
    31087: '7',
    31088: '8',
}
LstBtnModSettingsIN1808_LampIn = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSettingsIN1808_LampIn]

DctBtnIN1808LabelIn = {
    31091: '1\nNot Used\n(DP)',
    31092: '2\nNot Used\n(HDMI)',
    31093: '3\nApple TV\n(HDMI)',
    31094: '4\nТВ\n(HDMI)',
    31095: '5\nBYOM\n(HDMI)',
    31096: '6\nNot Used\n(HDMI)',
    31097: '7\nЛюк 1\n(DTP)',
    31098: '8\nЛюк 2\n(DTP)',
}
LstBtnIN1808LabelIn = [Button(i, k, holdTime=0.5, repeatTime=0.3) for i in gl.LstTLP for k in DctBtnIN1808LabelIn]

for i in LstBtnIN1808LabelIn: i.SetText(DctBtnIN1808LabelIn[i.ID])

LstBtnShowModSettingsIN1808_2 = [Button(i, 31999) for i in gl.LstTLP]

@event(LstBtnModSettingsIN1808_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsIN1808_UpdateEvent(button, state):
    queryList = [('HDCPInputAuthorization', {'Input': '{}'.format(i)}) for i in range(2,9)]
    queryList += [('InputSignalStatus', {'Input': '1'})]
    queryList += [('Input', {'Type': 'Audio/Video'}), ('LoopOut', None)]
    queryList += [('EmbeddedInputGain', {'Input': '{}'.format(i)}) for i in range(1,9)]
    queryList += [('HDCPOutputStatus', {'Output': '{}'.format(i)}) for i in ('1A', '1B', 'Loop Out')]
    settingsUpdate(button, state, gl.portMatrix, queryList)

@event(LstBtnModSettingsIN1808, 'Pressed')
def LstBtnModSettingsIN1808Event(button, state):
    gl.logEvent(button, state)
    command, value, qualifier = DctBtnModSettingsIN1808[button.ID]
    gl.portMatrix.Set(command, value, qualifier)

@event(LstBtnIN1808InGainUpDown, ['Pressed', 'Released', 'Tapped', 'Held', 'Repeated'])
def LstBtnIN1808UpDownEvent(button, state):
    command =   DctBtnIN1808InGainUpDown[button.ID][0]
    qualifier = DctBtnIN1808InGainUpDown[button.ID][1]
    action =    DctBtnIN1808InGainUpDown[button.ID][2]
    minimum =   DctBtnIN1808InGainUpDown[button.ID][3]
    maximum =   DctBtnIN1808InGainUpDown[button.ID][4]
    value = gl.portMatrix.ReadStatus(command, qualifier)
    if state == 'Pressed':
        button.SetState(1)
    if state in ('Tapped', 'Repeated'):
        step = {'Tapped':1, 'Repeated':1}[state]
        if action == 'Down': value -= step
        elif action == 'Up': value += step
        if value < minimum: value = minimum
        if value > maximum: value = maximum
        gl.portMatrix.Set(command, value, qualifier)
    if state in ('Released', 'Tapped'):
        button.SetState(0)

@event(LstBtnModSettingsIN1808_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsIN1808_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsIN1808', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnShowModSettingsIN1808_2, 'Pressed')
def LstBtnShowModSettingsIN1808_2Event(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModSettingsIN1808_2', 'Show')

#===============================================================================
#                   ModSettingsIN1808_2
#===============================================================================
# Switcher IN1808    *2/3*
LstLblModSettingsIN1808_2 = [Label(i, 31902) for i in gl.LstTLP]
LstBtnModSettingsIN1808_2_Update = [Button(i, 31903, holdTime=1) for i in gl.LstTLP]
LstBtnIN1808Resolution = [Button(i, k) for i in gl.LstTLP for k in range(31101,31128)]
LstBtnIN1808RefrRate = [Button(i, k) for i in gl.LstTLP for k in range(31201,31209)]
LstBtnModSettingsIN1808_2_Hide = [Button(i, 31998, holdTime=2) for i in gl.LstTLP]
LstBtnShowModSettingsIN1808_3 = [Button(i, 31997) for i in gl.LstTLP]

@event(LstBtnModSettingsIN1808_2_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsIN1808_2_UpdateEvent(button, state):
    queryList = [('OutputResolution', None)]
    queryList += [('OutputFormat', {'Output': '{}'.format(i)}) for i in ('1A', '1B', 'Loop Out')]
    queryList += [('SwitchTransition', None)]
    queryList += [('HDCPOutputMode', {'Output': '{}'.format(i)}) for i in ('1A', '1B', 'Loop Out')]
    settingsUpdate(button, state, gl.portMatrix, queryList)

DctIN1808OutRes = {
    '640x480'                     : (31101,31208),
    '800x600'                     : (31102,31208),
    '1024x768'                    : (31103,31208),
    '1280x768'                    : (31104,31208),
    '1280x800'                    : (31105,31208),
    '1280x1024'                   : (31106,31208),
    '1360x768'                    : (31107,31208),
    '1366x768'                    : (31108,31208),
    '1440x900'                    : (31109,31208),
    '1400x1050'                   : (31110,31208),
    '1600x900'                    : (31111,31208),
    '1680x1050'                   : (31112,31208),
    '1600x1200'                   : (31113,31208),
    '1920x1200'                   : (31114,31208),
    '480p (59.94Hz)'              : (31123,31207),
    '480p (60Hz)'                 : (31123,31208),
    '576p'                        : (31124,31206),
    '720p (25Hz)'                 : (31125,31203),
    '720p (29.97Hz)'              : (31125,31204),
    '720p (30Hz)'                 : (31125,31205),
    '720p (50Hz)'                 : (31125,31206),
    '720p (59.94Hz)'              : (31125,31207),
    '720p (60Hz)'                 : (31125,31208),
    '1080i (50Hz)'                : (31126,31206),
    '1080i (59.94Hz)'             : (31126,31207),
    '1080i (60Hz)'                : (31126,31208),
    '1080p (23.98Hz)'             : (31127,31201),
    '1080p (24Hz)'                : (31127,31202),
    '1080p (25Hz)'                : (31127,31203),
    '1080p (29.97Hz)'             : (31127,31204),
    '1080p (30Hz)'                : (31127,31205),
    '1080p (50Hz)'                : (31127,31206),
    '1080p (59.94Hz)'             : (31127,31207),
    '1080p (60Hz)'                : (31127,31208),
    '2048x1080 (2K) (23.98Hz)'    : (31115,31201),
    '2048x1080 (2K) (24Hz)'       : (31115,31202),
    '2048x1080 (2K) (25Hz)'       : (31115,31203),
    '2048x1080 (2K) (29.97Hz)'    : (31115,31204),
    '2048x1080 (2K) (30Hz)'       : (31115,31205),
    '2048x1080 (2K) (50Hz)'       : (31115,31206),
    '2048x1080 (2K) (59.94Hz)'    : (31115,31207),
    '2048x1080 (2K) (60Hz)'       : (31115,31208),
    '2048x1200 (60Hz)'            : (31116,31208),
    '2048x1536 (60Hz)'            : (31117,31208),
    '2560x1080 (60Hz)'            : (31118,31208),
    '2560x1440 (60Hz)'            : (31119,31208),
    '2560x1600 (60Hz)'            : (31120,31208),
    '3840x2160 (23.98Hz)'         : (31121,31201),
    '3840x2160 (24Hz)'            : (31121,31202),
    '3840x2160 (25Hz)'            : (31121,31203),
    '3840x2160 (29.97Hz)'         : (31121,31204),
    '3840x2160 (30Hz)'            : (31121,31205),
    '3840x2160 (50Hz)'            : (31121,31206),
    '3840x2160 (59.94Hz)'         : (31121,31207),
    '3840x2160 (60Hz)'            : (31121,31208),
    '4096x2160 (23.98Hz)'         : (31122,31201),
    '4096x2160 (24Hz)'            : (31122,31202),
    '4096x2160 (25Hz)'            : (31122,31203),
    '4096x2160 (29.97Hz)'         : (31122,31204),
    '4096x2160 (30Hz)'            : (31122,31205),
    '4096x2160 (50Hz)'            : (31122,31206),
    '4096x2160 (59.94Hz)'         : (31122,31207),
    '4096x2160 (60Hz)'            : (31122,31208),
    }

@event(LstBtnIN1808Resolution, 'Pressed')
def LstBtnIN1808ResolutionEvent(button, state):
    command = '720p (60Hz)'
    frameRate = 1
    for i in DctIN1808OutRes.items():
        if i[1][0] == button.ID and i[1][1] > frameRate:
            frameRate = i[1][1]
            command = i[0]
    if button.State != 1:
        gl.portMatrix.Set('OutputResolution', command)

@event(LstBtnIN1808RefrRate, 'Pressed')
def LstBtnIN1808RefrRateEvent(button, state):
    command = '720p (60Hz)'
    currResBtnID = 1
    for i in LstBtnIN1808Resolution:
        if i.State == 1:
            currResBtnID = i.ID
    for i in DctIN1808OutRes.items():
        if i[1][0] == currResBtnID and i[1][1] == button.ID:
            command = i[0]
    if button.State != 1:
        gl.portMatrix.Set('OutputResolution', command)

@event(LstBtnModSettingsIN1808_2_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsIN1808_2_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsIN1808_2', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnShowModSettingsIN1808_3, 'Pressed')
def LstBtnShowModSettingsIN1808_3Event(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModSettingsIN1808_3', 'Show')

#===============================================================================
#                   ModSettingsIN1808_3
#===============================================================================
# Switcher IN1808    *3/3*
LstLblModSettingsIN1808_3 = [Label(i, 31904) for i in gl.LstTLP]
LstBtnModSettingsIN1808_3_Update = [Button(i, 31905, holdTime=1) for i in gl.LstTLP]
LstBtnModSettingsIN1808_3_Hide = [Button(i, 31996, holdTime=2) for i in gl.LstTLP]

@event(LstBtnModSettingsIN1808_3_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsIN1808_3_UpdateEvent(button, state):
    queryList = [('OutputRemotePower', None)]
    queryList += [('InputRemotePower', {'Input': '{}'.format(i)}) for i in ('7', '8')]
    queryList += [('TestPattern', None)]
    queryList += [('GroupMicMute', None), ('GroupProgramMute', None)]
    settingsUpdate(button, state, gl.portMatrix, queryList)

@event(LstBtnModSettingsIN1808_3_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsIN1808_3_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsIN1808_3', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()


#===============================================================================
#                   ModSettingsIN1608
#===============================================================================
# Switcher IN1608
LstBtnModSettingsIN1608_Hide = [Button(i, 34000, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsIN1608 = [Label(i, 34001) for i in gl.LstTLP]
LstBtnModSettingsIN1608_ConnStatus = [Button(i, 34002) for i in gl.LstTLP]
LstBtnModSettingsIN1608_Update = [Button(i, 34003, holdTime=1) for i in gl.LstTLP]
LstLblModSettingsIN1608_Info = [Label(i, 34901) for i in gl.LstTLP]

DctBtnModSettingsIN1608 = {
    34015: ('HDCPInputAuthorization', 'On',  {'Input': '3'}),
    34016: ('HDCPInputAuthorization', 'Off', {'Input': '3'}),
    34017: ('HDCPInputAuthorization', 'On',  {'Input': '4'}),
    34018: ('HDCPInputAuthorization', 'Off', {'Input': '4'}),
    34019: ('HDCPInputAuthorization', 'On',  {'Input': '5'}),
    34020: ('HDCPInputAuthorization', 'Off', {'Input': '5'}),
    34021: ('HDCPInputAuthorization', 'On',  {'Input': '6'}),
    34022: ('HDCPInputAuthorization', 'Off', {'Input': '6'}),
    34023: ('HDCPInputAuthorization', 'On',  {'Input': '7'}),
    34024: ('HDCPInputAuthorization', 'Off', {'Input': '7'}),
    34025: ('HDCPInputAuthorization', 'On',  {'Input': '8'}),
    34026: ('HDCPInputAuthorization', 'Off', {'Input': '8'}),
    
    34031: ('Input', '1', {'Type': 'Audio/Video'}),
    34032: ('Input', '2', {'Type': 'Audio/Video'}),
    34033: ('Input', '3', {'Type': 'Audio/Video'}),
    34034: ('Input', '4', {'Type': 'Audio/Video'}),
    34035: ('Input', '5', {'Type': 'Audio/Video'}),
    34036: ('Input', '6', {'Type': 'Audio/Video'}),
    34037: ('Input', '7', {'Type': 'Audio/Video'}),
    34038: ('Input', '8', {'Type': 'Audio/Video'}),
    
    34301: ('SwitchTransition', 'Cut',  None),
    34302: ('SwitchTransition', 'Fade Through Black', None),
    
    34501: ('OutputFormat', 'Auto',                 {'Output': 'A'}),
    34502: ('OutputFormat', 'DVI RGB 444',          {'Output': 'A'}),
    34503: ('OutputFormat', 'HDMI RGB Full',        {'Output': 'A'}),
    34504: ('OutputFormat', 'HDMI RGB Limited',     {'Output': 'A'}),
    34505: ('OutputFormat', 'HDMI YUV 444 Full',    {'Output': 'A'}),
    34506: ('OutputFormat', 'HDMI YUV 444 Limited', {'Output': 'A'}),
    34507: ('OutputFormat', 'HDMI YUV 422 Full',    {'Output': 'A'}),
    34508: ('OutputFormat', 'HDMI YUV 422 Limited', {'Output': 'A'}),
    34511: ('OutputFormat', 'Auto',                 {'Output': 'B'}),
    34512: ('OutputFormat', 'DVI RGB 444',          {'Output': 'B'}),
    34513: ('OutputFormat', 'HDMI RGB Full',        {'Output': 'B'}),
    34514: ('OutputFormat', 'HDMI RGB Limited',     {'Output': 'B'}),
    34515: ('OutputFormat', 'HDMI YUV 444 Full',    {'Output': 'B'}),
    34516: ('OutputFormat', 'HDMI YUV 444 Limited', {'Output': 'B'}),
    34517: ('OutputFormat', 'HDMI YUV 422 Full',    {'Output': 'B'}),
    34518: ('OutputFormat', 'HDMI YUV 422 Limited', {'Output': 'B'}),
    34521: ('OutputFormat', 'Auto',                 {'Output': 'C'}),
    34522: ('OutputFormat', 'DVI RGB 444',          {'Output': 'C'}),
    34523: ('OutputFormat', 'HDMI RGB Full',        {'Output': 'C'}),
    34524: ('OutputFormat', 'HDMI RGB Limited',     {'Output': 'C'}),
    34525: ('OutputFormat', 'HDMI YUV 444 Full',    {'Output': 'C'}),
    34526: ('OutputFormat', 'HDMI YUV 444 Limited', {'Output': 'C'}),
    34527: ('OutputFormat', 'HDMI YUV 422 Full',    {'Output': 'C'}),
    34528: ('OutputFormat', 'HDMI YUV 422 Limited', {'Output': 'C'}),
    
    34531: ('HDCPOutputMode', 'Off',                                            {'Output': 'A'}),
    34532: ('HDCPOutputMode', 'Follow Input',                                   {'Output': 'A'}),
    34533: ('HDCPOutputMode', 'Always Encrypt Output',                          {'Output': 'A'}),
    34534: ('HDCPOutputMode', 'Follow Input (with continuous trials)',          {'Output': 'A'}),
    34535: ('HDCPOutputMode', 'Always Encrypt Output (with continuous trials)', {'Output': 'A'}),
    34541: ('HDCPOutputMode', 'Off',                                            {'Output': 'B'}),
    34542: ('HDCPOutputMode', 'Follow Input',                                   {'Output': 'B'}),
    34543: ('HDCPOutputMode', 'Always Encrypt Output',                          {'Output': 'B'}),
    34544: ('HDCPOutputMode', 'Follow Input (with continuous trials)',          {'Output': 'B'}),
    34545: ('HDCPOutputMode', 'Always Encrypt Output (with continuous trials)', {'Output': 'B'}),
    34551: ('HDCPOutputMode', 'Off',                                            {'Output': 'C'}),
    34552: ('HDCPOutputMode', 'Follow Input',                                   {'Output': 'C'}),
    34553: ('HDCPOutputMode', 'Always Encrypt Output',                          {'Output': 'C'}),
    34554: ('HDCPOutputMode', 'Follow Input (with continuous trials)',          {'Output': 'C'}),
    34555: ('HDCPOutputMode', 'Always Encrypt Output (with continuous trials)', {'Output': 'C'}),
    
    34321: ('TestPattern', 'Off', None),
    34322: ('TestPattern', 'Crop', None),
    34323: ('TestPattern', 'Alternating Pixels', None),
    34324: ('TestPattern', 'Crosshatch', None),
    34325: ('TestPattern', 'Color Bars', None),
    34326: ('TestPattern', 'Grayscale', None),
    34327: ('TestPattern', 'Audio Test', None),
    
    34311: ('GroupMicMute',      'On', None),
    34312: ('GroupMicMute',      'Off', None),
    34313: ('GroupProgramMute',  'On', None),
    34314: ('GroupProgramMute',  'Off', None),
}

LstBtnModSettingsIN1608 = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSettingsIN1608]

LstLblIN1608Out = [Label(i, k) for i in gl.LstTLP for k in range(34401,34404)]

DctBtnIN1608GainLabel = {
    34061:('LineInputGain', {'Input':'1', 'Type':'Analog'}),
    34062:('LineInputGain', {'Input':'2', 'Type':'Analog'}),
    34063:('LineInputGain', {'Input':'3', 'Type':'LPCM-2Ch'}),
    34064:('LineInputGain', {'Input':'4', 'Type':'LPCM-2Ch'}),
    34065:('LineInputGain', {'Input':'5', 'Type':'LPCM-2Ch'}),
    34066:('LineInputGain', {'Input':'6', 'Type':'LPCM-2Ch'}),
    34067:('LineInputGain', {'Input':'7', 'Type':'LPCM-2Ch'}),
    34068:('LineInputGain', {'Input':'8', 'Type':'LPCM-2Ch'}),
}
LstBtnIN1608GainLabel = [Button(i, k) for i in gl.LstTLP for k in DctBtnIN1608GainLabel]

DctBtnIN1608InGainUpDown = {
    34041:('LineInputGain', {'Input':'1', 'Type':'Analog'},   'Up',   -18, 24),
    34042:('LineInputGain', {'Input':'2', 'Type':'Analog'},   'Up',   -18, 24),
    34043:('LineInputGain', {'Input':'3', 'Type':'LPCM-2Ch'}, 'Up',   -18, 24),
    34044:('LineInputGain', {'Input':'4', 'Type':'LPCM-2Ch'}, 'Up',   -18, 24),
    34045:('LineInputGain', {'Input':'5', 'Type':'LPCM-2Ch'}, 'Up',   -18, 24),
    34046:('LineInputGain', {'Input':'6', 'Type':'LPCM-2Ch'}, 'Up',   -18, 24),
    34047:('LineInputGain', {'Input':'7', 'Type':'LPCM-2Ch'}, 'Up',   -18, 24),
    34048:('LineInputGain', {'Input':'8', 'Type':'LPCM-2Ch'}, 'Up',   -18, 24),
    
    34051:('LineInputGain', {'Input':'1', 'Type':'Analog'},   'Down', -18, 24),
    34052:('LineInputGain', {'Input':'2', 'Type':'Analog'},   'Down', -18, 24),
    34053:('LineInputGain', {'Input':'3', 'Type':'LPCM-2Ch'}, 'Down', -18, 24),
    34054:('LineInputGain', {'Input':'4', 'Type':'LPCM-2Ch'}, 'Down', -18, 24),
    34055:('LineInputGain', {'Input':'5', 'Type':'LPCM-2Ch'}, 'Down', -18, 24),
    34056:('LineInputGain', {'Input':'6', 'Type':'LPCM-2Ch'}, 'Down', -18, 24),
    34057:('LineInputGain', {'Input':'7', 'Type':'LPCM-2Ch'}, 'Down', -18, 24),
    34058:('LineInputGain', {'Input':'8', 'Type':'LPCM-2Ch'}, 'Down', -18, 24),
}
LstBtnIN1608InGainUpDown = [Button(i, k, holdTime=0.5, repeatTime=0.3) for i in gl.LstTLP for k in DctBtnIN1608InGainUpDown]

DctBtnModSettingsIN1608_LampIn = {
    34081: '1',
    34082: '2',
    34083: '3',
    34084: '4',
    34085: '5',
    34086: '6',
    34087: '7',
    34088: '8',
}
LstBtnModSettingsIN1608_LampIn = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSettingsIN1608_LampIn]

DctBtnIN1608LabelIn = {
    34091: '1\nNot Used\n(VGA)',
    34092: '2\nNot Used\n(VGA)',
    34093: '3\nApple TV\n(HDMI)',
    34094: '4\nТВ\n(HDMI)',
    34095: '5\nNot Used\n(HDMI)',
    34096: '6\nNot Used\n(HDMI)',
    34097: '7\nЛюк 1\n(DTP)',
    34098: '8\nЛюк 2\n(DTP)',
}
LstBtnIN1608LabelIn = [Button(i, k, holdTime=0.5, repeatTime=0.3) for i in gl.LstTLP for k in DctBtnIN1608LabelIn]

for i in LstBtnIN1608LabelIn: i.SetText(DctBtnIN1608LabelIn[i.ID])

LstBtnShowModSettingsIN1608_2 = [Button(i, 34999) for i in gl.LstTLP]

@event(LstBtnModSettingsIN1608_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsIN1608_UpdateEvent(button, state):
    queryList = [('HDCPInputAuthorization', {'Input': '{}'.format(i)}) for i in range(3,9)]
    queryList += [('InputSignalStatus', {'Input': '1'})]
    queryList += [('Input', {'Type': 'Audio/Video'})]
    queryList += [('LineInputGain', {'Input': '{}'.format(i), 'Type': 'Analog'}) for i in (1,2)]
    queryList += [('LineInputGain', {'Input': '{}'.format(i), 'Type': 'LPCM-2Ch'}) for i in range(3,9)]
    queryList += [('HDCPOutputStatus', {'Output': '{}'.format(i)}) for i in ('A', 'B', 'C')]
    queryList += [('GroupMicMute', None), ('GroupProgramMute', None)]
    settingsUpdate(button, state, gl.portMatrix, queryList)

@event(LstBtnModSettingsIN1608, ['Pressed', 'Released'])
def LstBtnModSettingsIN1608Event(button, state):
    gl.logEvent(button, state)
    command, value, qualifier = DctBtnModSettingsIN1608[button.ID]
    gl.portMatrix.Set(command, value, qualifier)

@event(LstBtnIN1608InGainUpDown, ['Pressed', 'Released', 'Tapped', 'Held', 'Repeated'])
def LstBtnIN1608BtnUpDownEvent(button, state):
    command =   DctBtnIN1608InGainUpDown[button.ID][0]
    qualifier = DctBtnIN1608InGainUpDown[button.ID][1]
    action =    DctBtnIN1608InGainUpDown[button.ID][2]
    minimum =   DctBtnIN1608InGainUpDown[button.ID][3]
    maximum =   DctBtnIN1608InGainUpDown[button.ID][4]
    value = gl.portMatrix.ReadStatus(command, qualifier)
    if state == 'Pressed':
        button.SetState(1)
    if state in ('Tapped', 'Repeated'):
        step = {'Tapped':1, 'Repeated':1}[state]
        if action == 'Down': value -= step
        elif action == 'Up': value += step
        if value < minimum: value = minimum
        if value > maximum: value = maximum
        gl.portMatrix.Set(command, value, qualifier)
    if state in ('Released', 'Tapped'):
        button.SetState(0)

@event(LstBtnModSettingsIN1608_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsIN1608_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsIN1608', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnShowModSettingsIN1608_2, 'Pressed')
def LstBtnShowModSettingsIN1608_2Event(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModSettingsIN1608_2', 'Show')

#===============================================================================
#                   ModSettingsIN1608_2
#===============================================================================
# Switcher IN1608    *2/3*
LstLblModSettingsIN1608_2 = [Label(i, 34902) for i in gl.LstTLP]
LstBtnModSettingsIN1608_2_Update = [Button(i, 34903, holdTime=1) for i in gl.LstTLP]
LstBtnIN1608Resolution = [Button(i, k) for i in gl.LstTLP for k in range(34101,34128)]
LstBtnIN1608RefrRate = [Button(i, k) for i in gl.LstTLP for k in range(34201,34210)]
LstBtnModSettingsIN1608_2_Hide = [Button(i, 34998, holdTime=2) for i in gl.LstTLP]
LstBtnShowModSettingsIN1608_3 = [Button(i, 34997) for i in gl.LstTLP]

for i in LstBtnIN1608Resolution:
    if i.ID == 42122: i.SetVisible(False)

@event(LstBtnModSettingsIN1608_2_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsIN1608_2_UpdateEvent(button, state):
    queryList = [('OutputResolution', None)]
    queryList += [('OutputFormat', {'Output': '{}'.format(i)}) for i in ('A', 'B', 'C')]
    queryList += [('SwitchTransition', None)]
#    queryList += [('HDCPOutputMode', {'Output': '{}'.format(i)}) for i in ('A', 'B', 'C')]
    settingsUpdate(button, state, gl.portMatrix, queryList)

DctIN1608OutRes = {
    '640x480 (50Hz)'   : (34101,34206),
    '800x600 (50Hz)'   : (34102,34206),
    '852x480 (50Hz)'   : (34103,34206),
    '1024x768 (50Hz)'  : (34104,34206),
    '1024x852 (50Hz)'  : (34105,34206),
    '1024x1024 (50Hz)' : (34106,34206),
    '1280x768 (50Hz)'  : (34107,34206),
    '1280x800 (50Hz)'  : (34108,34206),
    '1280x1024 (50Hz)' : (34109,34206),
    '1360x765 (50Hz)'  : (34110,34206),
    '1360x768 (50Hz)'  : (34111,34206),
    '1365x768 (50Hz)'  : (34112,34206),
    '1366x768 (50Hz)'  : (34114,34206),
    '1365x1024 (50Hz)' : (34113,34206),
    '1440x900 (50Hz)'  : (34115,34206),
    '1400x1050 (50Hz)' : (34116,34206),
    '1600x900 (50Hz)'  : (34117,34206),
    '1680x1050 (50Hz)' : (34119,34206),
    '1600x1200 (50Hz)' : (34118,34206),
    '1920x1200 (50Hz)' : (34120,34206),
    '576p (50Hz)'      : (34124,34206),
    '720p (50Hz)'      : (34125,34206),
    '1080i (50Hz)'     : (34126,34206),
    '1080p (50Hz)'     : (34127,34206),
    '2048x1080 (50Hz)' : (34121,34206),
    '640x480 (60Hz)'   : (34101,34208),
    '800x600 (60Hz)'   : (34102,34208),
    '852x480 (60Hz)'   : (34103,34208),
    '1024x768 (60Hz)'  : (34104,34208),
    '1024x852 (60Hz)'  : (34105,34208),
    '1024x1024 (60Hz)' : (34106,34208),
    '1280x768 (60Hz)'  : (34107,34208),
    '1280x800 (60Hz)'  : (34108,34208),
    '1280x1024 (60Hz)' : (34109,34208),
    '1360x765 (60Hz)'  : (34110,34208),
    '1360x768 (60Hz)'  : (34111,34208),
    '1365x768 (60Hz)'  : (34112,34208),
    '1366x768 (60Hz)'  : (34114,34208),
    '1365x1024 (60Hz)' : (34113,34208),
    '1440x900 (60Hz)'  : (34115,34208),
    '1400x1050 (60Hz)' : (34116,34208),
    '1600x900 (60Hz)'  : (34117,34208),
    '1680x1050 (60Hz)' : (34119,34208),
    '1600x1200 (60Hz)' : (34118,34208),
    '1920x1200 (60Hz)' : (34120,34208),
    '480p (60Hz)'      : (34123,34208),
    '720p (60Hz)'      : (34125,34208),
    '1080i (60Hz)'     : (34126,34208),
    '1080p (60Hz)'     : (34127,34208),
    '2048x1080 (60Hz)' : (34121,34208),
    '640x480 (75Hz)'   : (34101,34209),
    '800x600 (75Hz)'   : (34102,34209),
    '852x480 (75Hz)'   : (34103,34209),
    '1024x768 (75Hz)'  : (34104,34209),
    '1024x852 (75Hz)'  : (34105,34209),
    '1024x1024 (75Hz)' : (34106,34209),
    '1280x768 (75Hz)'  : (34107,34209),
    '1280x800 (75Hz)'  : (34108,34209),
    '1280x1024 (75Hz)' : (34109,34209),
    '1360x765 (75Hz)'  : (34110,34209),
    '1360x768 (75Hz)'  : (34111,34209),
    '1365x768 (75Hz)'  : (34112,34209),
    '1366x768 (75Hz)'  : (34114,34209),
    '1365x1024 (75Hz)' : (34113,34209),
    '1440x900 (75Hz)'  : (34115,34209),
    '1080p (23.98Hz)'  : (34127,34201),
    '2048x1080 (23.98Hz)' : (34121,34201),
    '1080p (24Hz)'     : (34127,34202),
    '2048x1080 (24Hz)' : (34121,34202),
    '720p (25Hz)'      : (34125,34203),
    '1080p (25Hz)'     : (34127,34203),
    '2048x1080 (25Hz)' : (34121,34203),
    '720p (29.97Hz)'   : (34125,34204),
    '1080p (29.97Hz)'  : (34127,34204),
    '2048x1080 (29.97Hz)' : (34121,34204),
    '720p (30Hz)'      : (34125,34205),
    '1080p (30Hz)'     : (34127,34205),
    '2048x1080 (30Hz)' : (34121,34205),
    '720p (59.94Hz)'   : (34125,34207),
    '1080i (59.94Hz)'  : (34126,34207),
    '1080p (59.94Hz)'  : (34127,34207),
    '2048x1080 (59.94Hz)' : (34121,34207),
    '480p (59.94Hz)' : (34123,34207)
}

@event(LstBtnIN1608Resolution, 'Pressed')
def LstBtnIN1608ResolutionEvent(button, state):
    command = '720p (60Hz)'
    frameRate = 1
    for i in DctIN1608OutRes.items():
        if i[1][0] == button.ID and i[1][1] > frameRate:
            frameRate = i[1][1]
            command = i[0]
    if button.State != 1:
        gl.portMatrix.Set('OutputResolution', command)

@event(LstBtnIN1608RefrRate, 'Pressed')
def LstBtnIN1608RefrRateEvent(button, state):
    command = '720p (60Hz)'
    currResBtnID = 1
    for i in LstBtnIN1608Resolution:
        if i.State == 1:
            currResBtnID = i.ID
    for i in DctIN1608OutRes.items():
        if i[1][0] == currResBtnID and i[1][1] == button.ID:
            command = i[0]
    if button.State != 1:
        gl.portMatrix.Set('OutputResolution', command)

@event(LstBtnModSettingsIN1608_2_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsIN1608_2_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsIN1608_2', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnShowModSettingsIN1608_3, 'Pressed')
def LstBtnShowModSettingsIN1608_3Event(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModSettingsIN1608_3', 'Show')

#===============================================================================
#                   ModSettingsIN1608_3
#===============================================================================
# Switcher IN1608    *3/3*
LstLblModSettingsIN1608_3 = [Label(i, 34904) for i in gl.LstTLP]
LstBtnModSettingsIN1608_3_Update = [Button(i, 34905, holdTime=1) for i in gl.LstTLP]
LstBtnModSettingsIN1608_3_Hide = [Button(i, 34996, holdTime=2) for i in gl.LstTLP]

@event(LstBtnModSettingsIN1608_3_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsIN1608_3_UpdateEvent(button, state):
    queryList = [('TestPattern', None)]
    queryList += [('GroupMicMute', None), ('GroupProgramMute', None)]
    settingsUpdate(button, state, gl.portMatrix, queryList)

@event(LstBtnModSettingsIN1608_3_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsIN1608_3_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsIN1608_3', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()


#===============================================================================
#                   ModSettingsDTPTUSW1
#===============================================================================
# Switcher DTP T USW 233 (connected to input 7 of IN1808)
LstBtnModSettingsDTPTUSW1_Hide = [Button(i, 32000, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsDTPTUSW1 = [Label(i, 32001) for i in gl.LstTLP]
LstBtnModSettingsDTPTUSW1_ConnStatus = [Button(i, 32002) for i in gl.LstTLP]
LstBtnModSettingsDTPTUSW1_Update = [Button(i, 32003, holdTime=1) for i in gl.LstTLP]
DctBtnModSettingsDTPTUSW1 = {
    32121 : ('HDCP',              'On',                      {'Input': '2'}),
    32122 : ('HDCP',              'Off',                     {'Input': '2'}),
    32131 : ('HDCP',              'On',                      {'Input': '3'}),
    32132 : ('HDCP',              'Off',                     {'Input': '3'}),
    32201 : ('Input',             '1',                       None),
    32202 : ('Input',             '2',                       None),
    32203 : ('Input',             '3',                       None),
    32301 : ('AutoSwitchMode',    'Off',                     None),
    32302 : ('AutoSwitchMode',    'Highest Active Input',    None),
    32303 : ('AutoSwitchMode',    'Lowest Active Input',     None),
    32411 : ('EDID',              'VGA 1280x720 @ 60',       {'Input': '1'}),
    32412 : ('EDID',              'VGA 1920x1080 @ 60',      {'Input': '1'}),
    32421 : ('EDID',              'HDMI 2ch 720p @ 60',      {'Input': '2'}),
    32422 : ('EDID',              'HDMI 2ch 1080p @ 60',     {'Input': '2'}),
    32431 : ('EDID',              'HDMI 2ch 720p @ 60',      {'Input': '3'}),
    32432 : ('EDID',              'HDMI 2ch 1080p @ 60',     {'Input': '3'}),
    }
LstBtnModSettingsDTPTUSW1 = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSettingsDTPTUSW1]
DctLblModSettingsDTPTUSW1_EDID = {
    32401 : {'Input': '1'},
    32402 : {'Input': '2'},
    32403 : {'Input': '3'},
}
LstLblModSettingsDTPTUSW1_EDID = [Label(i, k) for i in gl.LstTLP for k in DctLblModSettingsDTPTUSW1_EDID]
LstBtnModSettingsDTPTUSW1_Reset = [Button(i, 32100, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsDTPTUSW1_Info = [Label(i, 32901) for i in gl.LstTLP]

@event(LstBtnModSettingsDTPTUSW1_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTUSW1_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsDTPTUSW1', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnModSettingsDTPTUSW1_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTUSW1_UpdateEvent(button, state):
    queryList = [('HDCP', None)]
    queryList += [('Input', None)]
    queryList += [('AutoSwitchMode', None)]
    queryList += [('SignalStatus', {'Input': '1'})]
    queryList += [('EDID', {'Input': '{}'.format(i)}) for i in (1,2,3)]
    settingsUpdate(button, state, gl.portSwitcher1, queryList)

@event(LstBtnModSettingsDTPTUSW1, ['Pressed', 'Released'])
def LstBtnModSettingsDTPTUSW1Event(button, state):
    gl.logEvent(button, state)
    command, value, qualifier = DctBtnModSettingsDTPTUSW1[button.ID]
    if state == 'Pressed':
        button.SetState(2)
    else:
        button.SetState(0)
        gl.portSwitcher1.Set(command, value, qualifier)

@event(LstBtnModSettingsDTPTUSW1_Reset, ['Pressed', 'Released', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTUSW1_ResetEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(2)
    elif state == 'Held':
        button.SetState(0)
        gl.portSwitcher1.Set('Reset', None)
    if state in ('Tapped', 'Released'):
        button.SetState(0)

#===============================================================================
#                   ModSettingsDTPTUSW2
#===============================================================================
# Switcher DTP T USW 233 (connected to input 8 of IN1808)
LstBtnModSettingsDTPTUSW2_Hide = [Button(i, 32050, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsDTPTUSW2 = [Label(i, 32051) for i in gl.LstTLP]
LstBtnModSettingsDTPTUSW2_ConnStatus = [Button(i, 32052) for i in gl.LstTLP]
LstBtnModSettingsDTPTUSW2_Update = [Button(i, 32053, holdTime=1) for i in gl.LstTLP]
DctBtnModSettingsDTPTUSW2 = {
    32171 : ('HDCP',              'On',                      {'Input': '2'}),
    32172 : ('HDCP',              'Off',                     {'Input': '2'}),
    32181 : ('HDCP',              'On',                      {'Input': '3'}),
    32182 : ('HDCP',              'Off',                     {'Input': '3'}),
    32251 : ('Input',             '1',                       None),
    32252 : ('Input',             '2',                       None),
    32253 : ('Input',             '3',                       None),
    32351 : ('AutoSwitchMode',    'Off',                     None),
    32352 : ('AutoSwitchMode',    'Highest Active Input',    None),
    32353 : ('AutoSwitchMode',    'Lowest Active Input',     None),
    32461 : ('EDID',              'VGA 1280x720 @ 60',       {'Input': '1'}),
    32462 : ('EDID',              'VGA 1920x1080 @ 60',      {'Input': '1'}),
    32471 : ('EDID',              'HDMI 2ch 720p @ 60',      {'Input': '2'}),
    32472 : ('EDID',              'HDMI 2ch 1080p @ 60',     {'Input': '2'}),
    32481 : ('EDID',              'HDMI 2ch 720p @ 60',      {'Input': '3'}),
    32482 : ('EDID',              'HDMI 2ch 1080p @ 60',     {'Input': '3'}),
    }
LstBtnModSettingsDTPTUSW2 = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSettingsDTPTUSW2]
DctLblModSettingsDTPTUSW2_EDID = {
    32451 : {'Input': '1'},
    32452 : {'Input': '2'},
    32453 : {'Input': '3'},
}
LstLblModSettingsDTPTUSW2_EDID = [Label(i, k) for i in gl.LstTLP for k in DctLblModSettingsDTPTUSW2_EDID]
LstBtnModSettingsDTPTUSW2_Reset = [Button(i, 32150, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsDTPTUSW2_Info = [Label(i, 32951) for i in gl.LstTLP]

@event(LstBtnModSettingsDTPTUSW2_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTUSW2_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsDTPTUSW2', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnModSettingsDTPTUSW2_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTUSW2_UpdateEvent(button, state):
    queryList = [('HDCP', None)]
    queryList += [('Input', None)]
    queryList += [('AutoSwitchMode', None)]
    queryList += [('SignalStatus', {'Input': '1'})]
    queryList += [('EDID', {'Input': '{}'.format(i)}) for i in (1,2,3)]
    settingsUpdate(button, state, gl.portSwitcher2, queryList)

@event(LstBtnModSettingsDTPTUSW2, ['Pressed', 'Released'])
def LstBtnModSettingsDTPTUSW2Event(button, state):
    gl.logEvent(button, state)
    command, value, qualifier = DctBtnModSettingsDTPTUSW2[button.ID]
    if state == 'Pressed':
        button.SetState(2)
    else:
        button.SetState(0)
        gl.portSwitcher2.Set(command, value, qualifier)

@event(LstBtnModSettingsDTPTUSW2_Reset, ['Pressed', 'Released', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTUSW2_ResetEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(2)
    elif state == 'Held':
        button.SetState(0)
        gl.portSwitcher2.Set('Reset', None)
    if state in ('Tapped', 'Released'):
        button.SetState(0)


#===============================================================================
#                   ModSettingsDTPTSW_1
#===============================================================================
# Switcher 1    DTP T SW4 HD 4K
LstBtnModSettingsDTPTSW_1_Hide = [Button(i, 42000, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsDTPTSW_1 = [Label(i, 42001) for i in gl.LstTLP]
LstBtnModSettingsDTPTSW_1_ConnStatus = [Button(i, 42002) for i in gl.LstTLP]
LstBtnModSettingsDTPTSW_1_Update = [Button(i, 42003, holdTime=1) for i in gl.LstTLP]
DctBtnModSettingsDTPTSW_1 = {
    42101 : ('HDCPInputAuthorization', 'On',                      {'Input': '1'}),
    42102 : ('HDCPInputAuthorization', 'Off',                     {'Input': '1'}),
    42103 : ('HDCPInputAuthorization', 'On',                      {'Input': '2'}),
    42104 : ('HDCPInputAuthorization', 'Off',                     {'Input': '2'}),
    42105 : ('HDCPInputAuthorization', 'On',                      {'Input': '3'}),
    42106 : ('HDCPInputAuthorization', 'Off',                     {'Input': '3'}),
    42107 : ('HDCPInputAuthorization', 'On',                      {'Input': '4'}),
    42108 : ('HDCPInputAuthorization', 'Off',                     {'Input': '4'}),
    42201 : ('Input',                  '1',                       None),
    42202 : ('Input',                  '2',                       None),
    42203 : ('Input',                  '3',                       None),
    42204 : ('Input',                  '4',                       None),
    42501 : ('VideoMute',              'Off',                     None),
    42502 : ('VideoMute',              'On',                      None),
    42503 : ('VideoMute',              'On with Sync',            None),
    42601 : ('AudioMute',              'Off',                     None),
    42602 : ('AudioMute',              'On',                      None),
}
LstBtnModSettingsDTPTSW_1 = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSettingsDTPTSW_1]

DctBtnModSettingsDTPTSW_1_LampIn = {
    42401: '1',
    42402: '2',
    42403: '3',
    42404: '4',
}
LstBtnModSettingsDTPTSW_1_LampIn = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSettingsDTPTSW_1_LampIn]

LstBtnModSettingsDTPTSW_1_Reset = [Button(i, 42100, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsDTPTSW_1_Info = [Label(i, 42901) for i in gl.LstTLP]
LstBtnShowModSettingsDTPTSW_1p2 = [Button(i, 42999) for i in gl.LstTLP]

@event(LstBtnModSettingsDTPTSW_1_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTSW_1_UpdateEvent(button, state):
    queryList = [('HDCPInputAuthorization', {'Input': '1'})]
    queryList += [('Input', None)]
    queryList += [('AutoSwitchMode', None)]
    queryList += [('InputSignalStatus', {'Input': '1'})]
    settingsUpdate(button, state, gl.portSwitcher1, queryList)

@event(LstBtnModSettingsDTPTSW_1, 'Pressed')
def LstBtnModSettingsDTPTSW_1Event(button, state):
    gl.logEvent(button, state)
    command, value, qualifier = DctBtnModSettingsDTPTSW_1[button.ID]
    gl.portSwitcher1.Set(command, value, qualifier)

@event(LstBtnModSettingsDTPTSW_1_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTSW_1_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsDTPTSW_1', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnShowModSettingsDTPTSW_1p2, 'Pressed')
def LstBtnShowModSettingsDTPTSW_1p2Event(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModSettingsDTPTSW_1p2', 'Show')

#===============================================================================
#                   ModSettingsDTPTSW_1p2
#===============================================================================
# Switcher 1    DTP T SW4 HD 4K
LstBtnModSettingsDTPTSW_1p2_Hide = [Button(i, 42998, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsDTPTSW_1p2 = [Label(i, 42902) for i in gl.LstTLP]
LstBtnModSettingsDTPTSW_1p2_Update = [Button(i, 42903, holdTime=1) for i in gl.LstTLP]
    
DctBtnModSetDTPTSW_1_EDIDInput = {
    42821 : {'Input':'1'},
    42822 : {'Input':'2'},
    42823 : {'Input':'3'},
    42824 : {'Input':'4'},
}
LstBtnModSetDTPTSW_1_EDIDInput = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSetDTPTSW_1_EDIDInput]

DctLblModSettingsDTPTSW_1_EDID = {
    42831 : {'Input':'1'},
    42832 : {'Input':'2'},
    42833 : {'Input':'3'},
    42834 : {'Input':'4'},
}
LstLblModSettingsDTPTSW_1_EDID = [Label(i, k) for i in gl.LstTLP for k in DctLblModSettingsDTPTSW_1_EDID]
for i in LstLblModSettingsDTPTSW_1_EDID: i.SetText('')
    
DctBtnModSetDTPTSW_1_EDIDType = {
    42801 : '1280x800 @ 60',
    42802 : '1440x900 @ 60',
    42803 : '1600x900 @ 60',
    42804 : '1680x1050 @ 60',
    42805 : '1920x1200 @ 60',
    42806 : '2560x1440 @ 60',
    42807 : '2560x1600 @ 60',
    42808 : '720p @ 50',
    42809 : '720p @ 60',
    42810 : '1080p @ 50',
    42811 : '1080p @ 60',
    42812 : '4K/UHD @ 30',
    42813 : 'Output1',
    42814 : 'User1',
    42815 : 'User2',
    }
LstBtnModSetDTPTSW_1_EDIDType = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSetDTPTSW_1_EDIDType]

@event(LstBtnModSettingsDTPTSW_1p2_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTSW_1p2_UpdateEvent(button, state):
    queryList = [('EDID', None)]
    settingsUpdate(button, state, gl.portSwitcher1, queryList)

@event(LstBtnModSetDTPTSW_1_EDIDInput, 'Pressed')
def LstBtnModSetDTPTSW_1_EDIDInputEvent(button, state):
    if button.State == 0: button.SetState(1)
    else: button.SetState(0)

@event(LstBtnModSetDTPTSW_1_EDIDType, ['Pressed', 'Released'])
def LstBtnModSetDTPTSW_1_EDIDTypeEvent(button, state):
    if state == 'Pressed':
        button.SetState(1)
        for i in LstBtnModSetDTPTSW_1_EDIDInput:
            if i.Host == button.Host and i.State == 1:
                qualifier = DctBtnModSetDTPTSW_1_EDIDInput[i.ID]
                command = DctBtnModSetDTPTSW_1_EDIDType[button.ID]
                gl.portSwitcher1.Set('EDID', command, qualifier)
    else:
        button.SetState(0)

@event(LstBtnModSettingsDTPTSW_1p2_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTSW_1p2_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsDTPTSW_1p2', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()


#===============================================================================
#                   ModSettingsDTPTSW_2
#===============================================================================
# Switcher 2    DTP T SW4 HD 4K
LstBtnModSettingsDTPTSW_2_Hide = [Button(i, 42050, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsDTPTSW_2 = [Label(i, 42051) for i in gl.LstTLP]
LstBtnModSettingsDTPTSW_2_ConnStatus = [Button(i, 42052) for i in gl.LstTLP]
LstBtnModSettingsDTPTSW_2_Update = [Button(i, 42053, holdTime=1) for i in gl.LstTLP]
DctBtnModSettingsDTPTSW_2 = {
    42151 : ('HDCPInputAuthorization', 'On',                      {'Input': '1'}),
    42152 : ('HDCPInputAuthorization', 'Off',                     {'Input': '1'}),
    42153 : ('HDCPInputAuthorization', 'On',                      {'Input': '2'}),
    42154 : ('HDCPInputAuthorization', 'Off',                     {'Input': '2'}),
    42155 : ('HDCPInputAuthorization', 'On',                      {'Input': '3'}),
    42156 : ('HDCPInputAuthorization', 'Off',                     {'Input': '3'}),
    42157 : ('HDCPInputAuthorization', 'On',                      {'Input': '4'}),
    42158 : ('HDCPInputAuthorization', 'Off',                     {'Input': '4'}),
    42251 : ('Input',                  '1',                       None),
    42252 : ('Input',                  '2',                       None),
    42253 : ('Input',                  '3',                       None),
    42254 : ('Input',                  '4',                       None),
    42551 : ('VideoMute',              'Off',                     None),
    42552 : ('VideoMute',              'On',                      None),
    42553 : ('VideoMute',              'On with Sync',            None),
    42651 : ('AudioMute',              'Off',                     None),
    42652 : ('AudioMute',              'On',                      None),
}
LstBtnModSettingsDTPTSW_2 = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSettingsDTPTSW_2]

DctBtnModSettingsDTPTSW_2_LampIn = {
    42451: '1',
    42452: '2',
    42453: '3',
    42454: '4',
}
LstBtnModSettingsDTPTSW_2_LampIn = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSettingsDTPTSW_2_LampIn]

LstBtnModSettingsDTPTSW_2_Reset = [Button(i, 42150, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsDTPTSW_2_Info = [Label(i, 42951) for i in gl.LstTLP]
LstBtnShowModSettingsDTPTSW_2p2 = [Button(i, 42949) for i in gl.LstTLP]

@event(LstBtnModSettingsDTPTSW_2_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTSW_2_UpdateEvent(button, state):
    queryList = [('HDCPInputAuthorization', {'Input': '1'})]
    queryList += [('Input', None)]
    queryList += [('AutoSwitchMode', None)]
    queryList += [('InputSignalStatus', {'Input': '1'})]
    settingsUpdate(button, state, gl.portSwitcher2, queryList)

@event(LstBtnModSettingsDTPTSW_2, 'Pressed')
def LstBtnModSettingsDTPTSW_2Event(button, state):
    gl.logEvent(button, state)
    command, value, qualifier = DctBtnModSettingsDTPTSW_2[button.ID]
    gl.portSwitcher2.Set(command, value, qualifier)

@event(LstBtnModSettingsDTPTSW_2_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTSW_2_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsDTPTSW_2', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnShowModSettingsDTPTSW_2p2, 'Pressed')
def LstBtnShowModSettingsDTPTSW_2p2Event(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModSettingsDTPTSW_2p2', 'Show')

#===============================================================================
#                   ModSettingsDTPTSW_2p2
#===============================================================================
# Switcher 2    DTP T SW4 HD 4K
LstBtnModSettingsDTPTSW_2p2_Hide = [Button(i, 42948, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsDTPTSW_2p2 = [Label(i, 42952) for i in gl.LstTLP]
LstBtnModSettingsDTPTSW_2p2_Update = [Button(i, 42953, holdTime=1) for i in gl.LstTLP]
    
DctBtnModSetDTPTSW_2_EDIDInput = {
    42871 : {'Input':'1'},
    42872 : {'Input':'2'},
    42873 : {'Input':'3'},
    42874 : {'Input':'4'},
}
LstBtnModSetDTPTSW_2_EDIDInput = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSetDTPTSW_2_EDIDInput]

DctLblModSettingsDTPTSW_2_EDID = {
    42881 : {'Input':'1'},
    42882 : {'Input':'2'},
    42883 : {'Input':'3'},
    42884 : {'Input':'4'},
}
LstLblModSettingsDTPTSW_2_EDID = [Label(i, k) for i in gl.LstTLP for k in DctLblModSettingsDTPTSW_2_EDID]
for i in LstLblModSettingsDTPTSW_2_EDID: i.SetText('')
    
DctBtnModSetDTPTSW_2_EDIDType = {
    42851 : '1280x800 @ 60',
    42852 : '1440x900 @ 60',
    42853 : '1600x900 @ 60',
    42854 : '1680x1050 @ 60',
    42855 : '1920x1200 @ 60',
    42856 : '2560x1440 @ 60',
    42857 : '2560x1600 @ 60',
    42858 : '720p @ 50',
    42859 : '720p @ 60',
    42860 : '1080p @ 50',
    42861 : '1080p @ 60',
    42862 : '4K/UHD @ 30',
    42863 : 'Output1',
    42864 : 'User1',
    42865 : 'User2',
    }
LstBtnModSetDTPTSW_2_EDIDType = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSetDTPTSW_2_EDIDType]

@event(LstBtnModSettingsDTPTSW_2p2_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTSW_2p2_UpdateEvent(button, state):
    queryList = [('EDID', None)]
    settingsUpdate(button, state, gl.portSwitcher2, queryList)

@event(LstBtnModSetDTPTSW_2_EDIDInput, 'Pressed')
def LstBtnModSetDTPTSW_2_EDIDInputEvent(button, state):
    if button.State == 0: button.SetState(1)
    else: button.SetState(0)

@event(LstBtnModSetDTPTSW_2_EDIDType, ['Pressed', 'Released'])
def LstBtnModSetDTPTSW_2_EDIDTypeEvent(button, state):
    if state == 'Pressed':
        button.SetState(1)
        for i in LstBtnModSetDTPTSW_2_EDIDInput:
            if i.Host == button.Host and i.State == 1:
                qualifier = DctBtnModSetDTPTSW_2_EDIDInput[i.ID]
                command = DctBtnModSetDTPTSW_2_EDIDType[button.ID]
                gl.portSwitcher2.Set('EDID', command, qualifier)
    else:
        button.SetState(0)

@event(LstBtnModSettingsDTPTSW_2p2_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDTPTSW_2p2_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsDTPTSW_2p2', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()


#===============================================================================
#                   ModSettingsLCD1
#===============================================================================
# LCD panel LG 65UL3E (left)
LstBtnModSettingsLCD1_Hide = [Button(i, 33000, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsLCD1 = [Label(i, 33001) for i in gl.LstTLP]
LstBtnModSettingsLCD1_ConnStatus = [Button(i, 33002) for i in gl.LstTLP]
LstBtnModSettingsLCD1_Update = [Button(i, 33003, holdTime=1) for i in gl.LstTLP]

DctBtnModSettingsLCD1 = {
    33101 : ('Power',           'On',            None),
    33102 : ('Power',           'Off',           None),
    33201 : ('Input',           'HDMI 1',        None),
    33202 : ('Input',           'HDMI 2',        None),
    33203 : ('Input',           'HDMI 3',        None),
    33204 : ('',                '',              None),
    33205 : ('',                '',              None),
    33206 : ('',                '',              None),
    33207 : ('',                '',              None),
    33208 : ('',                '',              None),
    33301 : ('AspectRatio',     '4:3',           None),
    33302 : ('AspectRatio',     '16:9',          None),
    33303 : ('AspectRatio',     'Original',      None),
    33304 : ('AspectRatio',     'Just Scan',     None),
    33305 : ('',                '',              None),
    33306 : ('',                '',              None),
    33307 : ('',                '',              None),
    33308 : ('',                '',              None),
    33401 : ('OnScreenDisplay', 'On',            None),
    33402 : ('OnScreenDisplay', 'Off',           None),
    33501 : ('AudioMute',       'On',            None),
    33502 : ('AudioMute',       'Off',           None),
    33601 : ('VideoMute',       'On',            None),
    33602 : ('VideoMute',       'Off',           None),
    33603 : ('VideoMute',       'On (With OSD)', None),
    33801 : ('ExecutiveMode',   'On',            None),
    33802 : ('ExecutiveMode',   'Off',           None),
    33901 : ('Keypad',          '1',             None),
    33902 : ('Keypad',          '2',             None),
    33903 : ('Keypad',          '3',             None),
    33904 : ('Keypad',          '4',             None),
    33905 : ('Keypad',          '5',             None),
    33906 : ('Keypad',          '6',             None),
    33907 : ('Keypad',          '7',             None),
    33908 : ('Keypad',          '8',             None),
    33909 : ('Keypad',          '9',             None),
    33910 : ('Keypad',          '0',             None),
    33921 : ('MenuNavigation',  'Up',            None),
    33922 : ('MenuNavigation',  'Down',          None),
    33923 : ('MenuNavigation',  'Left',          None),
    33924 : ('MenuNavigation',  'Right',         None),
    33925 : ('MenuNavigation',  'OK',            None),
    33926 : ('MenuNavigation',  'Menu',          None),
    33927 : ('MenuNavigation',  'Back',          None),
    33928 : ('MenuNavigation',  'Exit',          None),
    33929 : ('',                '',              None),
    33930 : ('',                '',              None),
    33931 : ('',                '',              None),
    }
LstBtnModSettingsLCD1 = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSettingsLCD1]
for i in LstBtnModSettingsLCD1:
    if DctBtnModSettingsLCD1[i.ID][1] == '':
        i.SetVisible(False)
    else:
        i.SetText(DctBtnModSettingsLCD1[i.ID][1])

LstSldModSettingsLCD1Volume = [Slider(i, 33701) for i in gl.LstTLP]
LstLblModSettingsLCD1Volume = [Label(i, 33702) for i in gl.LstTLP]

@event(LstBtnModSettingsLCD1_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsLCD1_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsLCD1', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnModSettingsLCD1_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsLCD1_UpdateEvent(button, state):
    queryList = [('Power', None), ('Input', None), ('AspectRatio', None),
                ('OnScreenDisplay', None), ('ExecutiveMode', None),
                ('AudioMute', None), ('VideoMute', None), ('Volume', None)]
    settingsUpdate(button, state, gl.portMonitor1, queryList)

@event(LstBtnModSettingsLCD1, ['Pressed', 'Released'])
def LstBtnModSettingsLCD1Event(button, state):
    gl.logEvent(button, state)
    command, value, qualifier = DctBtnModSettingsLCD1[button.ID]
    gl.portMonitor1.Set(command, value, qualifier)
    if command in ('Power', 'Input', 'AspectRatio', 'OnScreenDisplay', 'ExecutiveMode', 'AudioMute', 'VideoMute'):
        Wait(0.5, lambda: gl.portMonitor1.Update(command))
    else:
        if state == 'Pressed': button.SetState(1)
        else: button.SetState(0)

@event(LstSldModSettingsLCD1Volume, ['Pressed', 'Changed', 'Released'])
def LstSldModSettingsLCD1VolumeEvent(slider, state, value):
    if state == 'Changed': gl.portMonitor1.Set('Volume', value)
    if state == 'Released':
        Wait(0.5, lambda: gl.portMonitor1.Update('Volume'))


#===============================================================================
#                   ModSettingsLCD2
#===============================================================================
# LCD panel LG 65UL3E (right)
LstBtnModSettingsLCD2_Hide = [Button(i, 33050, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsLCD2 = [Label(i, 33051) for i in gl.LstTLP]
LstBtnModSettingsLCD2_ConnStatus = [Button(i, 33052) for i in gl.LstTLP]
LstBtnModSettingsLCD2_Update = [Button(i, 33053, holdTime=1) for i in gl.LstTLP]

DctBtnModSettingsLCD2 = {
    33151 : ('Power',           'On',            None),
    33152 : ('Power',           'Off',           None),
    33251 : ('Input',           'HDMI 1',        None),
    33252 : ('Input',           'HDMI 2',        None),
    33253 : ('Input',           'HDMI 3',        None),
    33254 : ('',                '',              None),
    33255 : ('',                '',              None),
    33256 : ('',                '',              None),
    33257 : ('',                '',              None),
    33258 : ('',                '',              None),
    33351 : ('AspectRatio',     '4:3',           None),
    33352 : ('AspectRatio',     '16:9',          None),
    33353 : ('AspectRatio',     'Original',      None),
    33354 : ('AspectRatio',     'Just Scan',     None),
    33355 : ('',                '',              None),
    33356 : ('',                '',              None),
    33357 : ('',                '',              None),
    33358 : ('',                '',              None),
    33451 : ('OnScreenDisplay', 'On',            None),
    33452 : ('OnScreenDisplay', 'Off',           None),
    33551 : ('AudioMute',       'On',            None),
    33552 : ('AudioMute',       'Off',           None),
    33651 : ('VideoMute',       'On',            None),
    33652 : ('VideoMute',       'Off',           None),
    33653 : ('VideoMute',       'On (With OSD)', None),
    33851 : ('ExecutiveMode',   'On',            None),
    33852 : ('ExecutiveMode',   'Off',           None),
    33951 : ('Keypad',          '1',             None),
    33952 : ('Keypad',          '2',             None),
    33953 : ('Keypad',          '3',             None),
    33954 : ('Keypad',          '4',             None),
    33955 : ('Keypad',          '5',             None),
    33956 : ('Keypad',          '6',             None),
    33957 : ('Keypad',          '7',             None),
    33958 : ('Keypad',          '8',             None),
    33959 : ('Keypad',          '9',             None),
    33960 : ('Keypad',          '0',             None),
    33971 : ('MenuNavigation',  'Up',            None),
    33972 : ('MenuNavigation',  'Down',          None),
    33973 : ('MenuNavigation',  'Left',          None),
    33974 : ('MenuNavigation',  'Right',         None),
    33975 : ('MenuNavigation',  'OK',            None),
    33976 : ('MenuNavigation',  'Menu',          None),
    33977 : ('MenuNavigation',  'Back',          None),
    33978 : ('MenuNavigation',  'Exit',          None),
    33979 : ('',                '',              None),
    33980 : ('',                '',              None),
    33981 : ('',                '',              None),
    }
LstBtnModSettingsLCD2 = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSettingsLCD2]
for i in LstBtnModSettingsLCD2:
    if DctBtnModSettingsLCD2[i.ID][1] == '':
        i.SetVisible(False)
    else:
        i.SetText(DctBtnModSettingsLCD2[i.ID][1])

LstSldModSettingsLCD2Volume = [Slider(i, 33751) for i in gl.LstTLP]
LstLblModSettingsLCD2Volume = [Label(i, 33752) for i in gl.LstTLP]

@event(LstBtnModSettingsLCD2_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsLCD2_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsLCD2', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnModSettingsLCD2_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsLCD2_UpdateEvent(button, state):
    queryList = [('Power', None), ('Input', None), ('AspectRatio', None),
                ('OnScreenDisplay', None), ('ExecutiveMode', None),
                ('AudioMute', None), ('VideoMute', None), ('Volume', None)]
    settingsUpdate(button, state, gl.portMonitor2, queryList)

@event(LstBtnModSettingsLCD2, ['Pressed', 'Released'])
def LstBtnModSettingsLCD2Event(button, state):
    gl.logEvent(button, state)
    command, value, qualifier = DctBtnModSettingsLCD2[button.ID]
    gl.portMonitor2.Set(command, value, qualifier)
    if command in ('Power', 'Input', 'AspectRatio', 'OnScreenDisplay', 'ExecutiveMode', 'AudioMute', 'VideoMute'):
        Wait(0.5, lambda: gl.portMonitor2.Update(command))
    else:
        if state == 'Pressed': button.SetState(1)
        else: button.SetState(0)

@event(LstSldModSettingsLCD2Volume, ['Pressed', 'Changed', 'Released'])
def LstSldModSettingsLCD2VolumeEvent(slider, state, value):
    if state == 'Changed': gl.portMonitor2.Set('Volume', value)
    if state == 'Released':
        Wait(0.5, lambda: gl.portMonitor2.Update('Volume'))


#===============================================================================
#                   ModSettingsHuaweiTE40
#===============================================================================
# Codec Huawei TE50
LstBtnModSettingsHuaweiTE40_Hide = [Button(i, 35000, holdTime=2) for i in gl.LstTLP]
LstBtnModSettings5ConnStatus = [Button(i, 35002) for i in gl.LstTLP]
LstLblModSettings5 = [Label(i, 35001) for i in gl.LstTLP]
LstBtnModSettings5Update = [Button(i, 35003, holdTime=1) for i in gl.LstTLP]
LstBtnHuaweiPower = [Button(i, k) for i in gl.LstTLP for k in (35101,35102)]
LstBtnHuaweiMicMute = [Button(i, k) for i in gl.LstTLP for k in (35111,35112)]
LstBtnHuaweiCameraMute = [Button(i, k) for i in gl.LstTLP for k in (35121,35122)]
LstBtnHuaweiPresentation = [Button(i, k) for i in gl.LstTLP for k in (35131,35132)]
DctBtnHuaweiDialer = {35501:'1', 35502:'2', 35503:'3', 35504:'4', 35505:'5', 35506:'6',
                      35507:'7', 35508:'8', 35509:'9', 35510:'0', 35511:'.', 35512:'#'}
LstBtnHuaweiDialer = [Button(i, k) for i in gl.LstTLP for k in DctBtnHuaweiDialer]
LstBtnHuaweiDialerDelChar = [Button(i, 35513, holdTime=1) for i in gl.LstTLP]
LstBtnHuaweiDialerCall = [Button(i, 35515) for i in gl.LstTLP]
LstBtnHuaweiHangup = [Button(i, 35516) for i in gl.LstTLP]
LstLblHuaweiDialer = [Label(i, 35514) for i in gl.LstTLP]
LstSldHuaweiVolume = [Slider(i, 35401) for i in gl.LstTLP]
LstLblHuaweiVolume = [Label(i, 35402) for i in gl.LstTLP]
LstSldHuaweiPromptTone = [Slider(i, 35403) for i in gl.LstTLP]
LstLblHuaweiPromptTone = [Label(i, 35404) for i in gl.LstTLP]
LstLblHuaweiInfo = [Label(i, 35901) for i in gl.LstTLP]

for i in LstSldHuaweiVolume: i.SetRange(0,21)
for i in LstSldHuaweiPromptTone: i.SetRange(0,3)

@event(LstBtnModSettingsHuaweiTE40_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsHuaweiTE40_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsHuaweiTE40', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnHuaweiPower, ['Pressed', 'Released'])
def LstBtnHuaweiPowerEvent(button, state):
    if state == 'Pressed':
        button.SetState(1)
        if button.ID == 35101: gl.portCodec.Set('IREmulation', 'Return', {'Action': 'Press & Release'})
        elif button.ID == 35102: gl.portCodec.Send('mnt standby')
    elif state == 'Released':
        button.SetState(0)

@event(LstBtnHuaweiMicMute, ['Pressed', 'Released'])
def LstBtnHuaweiMicMuteEvent(button, state):
    if state == 'Pressed':
        button.SetState(1)
        gl.portCodec.Set('MicMute', {35111:'On', 35112:'Off'}[button.ID])
    elif state == 'Released':
        button.SetState(0)

@event(LstBtnHuaweiCameraMute, ['Pressed', 'Released'])
def LstBtnHuaweiCameraMuteEvent(button, state):
    if state == 'Pressed':
        button.SetState(1)
        gl.portCodec.Set('CameraMute', {35121:'On', 35122:'Off'}[button.ID])
    elif state == 'Released':
        button.SetState(0)

@event(LstBtnHuaweiPresentation, ['Pressed', 'Released'])
def LstBtnHuaweiPresentationEvent(button, state):
    if state == 'Pressed':
        button.SetState(1)
        gl.portCodec.Set('Presentation', {35131:'Start', 35132:'Stop'}[button.ID])
    elif state == 'Released':
        button.SetState(0)

@event(LstBtnHuaweiDialer, ['Pressed', 'Released'])
def LstBtnHuaweiDialerEvent(button, state):
    if state == 'Pressed':
        button.SetState(1)
        gl.phoneNumber = gl.phoneNumber + DctBtnHuaweiDialer[button.ID]
        for i in LstLblHuaweiDialer:
            i.SetText(gl.phoneNumber)
    else:
        button.SetState(0)

@event(LstBtnHuaweiDialerDelChar, ['Pressed', 'Released', 'Held', 'Tapped'])
def LstBtnHuaweiDialerDelCharEvent(button, state):
    if state == 'Pressed':
            button.SetState(1)
    elif state == 'Held':
        button.SetState(0)
        gl.phoneNumber = ''
    elif state == 'Tapped':
        button.SetState(0)
        if gl.phoneNumber != '':
            gl.phoneNumber = gl.phoneNumber[:-1]
    else:
        button.SetState(0)
    for i in LstLblHuaweiDialer:
        i.SetText(gl.phoneNumber)

@event(LstBtnHuaweiDialerCall, ['Pressed', 'Released'])
def LstBtnHuaweiDialerCallEvent(button, state):
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Released':
        button.SetState(0)
        gl.portCodec.Set('Call', gl.phoneNumber)

@event(LstBtnHuaweiHangup, ['Pressed', 'Released'])
def LstBtnHuaweiHangupEvent(button, state):
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Released':
        button.SetState(0)
        gl.portCodec.Set('CallEnd', None)

@event(LstSldHuaweiVolume, ['Pressed', 'Changed', 'Released'])
def LstSldHuaweiVolumeEvent(slider, state, value):
    if state == 'Changed':
        gl.portCodec.Set('SpeakerVolume', value)
        for i in LstSldHuaweiVolume: i.SetFill(value)
        for i in LstLblHuaweiVolume: i.SetText(str(value))
    if state == 'Released':
        gl.dctSettings['Codec']['Volume'] = value
        gl.saveSettings()

@event(LstSldHuaweiPromptTone, ['Pressed', 'Changed', 'Released'])
def LstSldHuaweiPromptToneEvent(slider, state, value):
    if state == 'Changed':
        gl.portCodec.Set('PromptTone', value)
        for i in LstSldHuaweiPromptTone: i.SetFill(value)
        for i in LstLblHuaweiPromptTone: i.SetText(str(value))
    if state == 'Released':
        gl.dctSettings['Codec']['PromptTone'] = value
        gl.saveSettings()


#===============================================================================
#                   ModSettingsTLP1
#===============================================================================
# Control panel 1 TLP Pro 725
LstBtnModSettingsTLP1_Hide = [Button(i, 38000, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsTLP1 = [Label(i, 38001) for i in gl.LstTLP]
LstBtnModSettingsTLP1_ConnStatus = [Button(i, 38002) for i in gl.LstTLP]
LstBtnModSettingsTLP1_Update = [Button(i, 38003) for i in gl.LstTLP]
LstBtnModSettingsTLP1_SleepTimerEnabled = [Button(i, k) for i in gl.LstTLP for k in (38101,38102)]
LstBtnModSettingsTLP1_SleepTimerUpDown = [Button(i, k, holdTime=0.5, repeatTime=0.5) for i in gl.LstTLP for k in (38103,38104)]
LstBtnModSettingsTLP1_SleepTimerLabel = [Button(i, 38105) for i in gl.LstTLP]
LstBtnModSettingsTLP1_WakeOnMotion = [Button(i, k) for i in gl.LstTLP for k in (38111,38112)]
LstBtnModSettingsTLP1_AutoBrightness = [Button(i, k) for i in gl.LstTLP for k in (38121,38122)]
LstLblModSettingsTLP1_Brightness = [Label(i, 38132) for i in gl.LstTLP]
LstSldModSettingsTLP1_Brightness = [Slider(i, 38131) for i in gl.LstTLP]
LstBtnModSettingsTLP1_Reboot = [Button(i, 38141, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsTLP1_Info = [Label(i, 38901) for i in gl.LstTLP]

def tlp1Update(value):
    if value == 'SleepTimer':
        for i in LstBtnModSettingsTLP1_SleepTimerLabel: i.SetText('{}'.format(gl.TLP_1.SleepTimer//60))
    if value == 'SleepTimerEnabled':
        for i in LstBtnModSettingsTLP1_SleepTimerEnabled:
            if i.ID == {True:38101, False:38102}[gl.TLP_1.SleepTimerEnabled]:
                i.SetState(1)
            else: i.SetState(0)
    if value == 'WakeOnMotion':
        for i in LstBtnModSettingsTLP1_WakeOnMotion:
            if i.ID == {True:38111, False:38112}[gl.TLP_1.WakeOnMotion]:
                i.SetState(1)
            else: i.SetState(0)
    if value == 'AutoBrightness':
        for i in LstBtnModSettingsTLP1_AutoBrightness:
            if i.ID == {True:38121, False:38122}[gl.TLP_1.AutoBrightness]:
                i.SetState(1)
            else: i.SetState(0)
    if value == 'Brightness':
        for i in LstLblModSettingsTLP1_Brightness: i.SetText('{}'.format(gl.TLP_1.Brightness))
        for i in LstSldModSettingsTLP1_Brightness: i.SetFill(gl.TLP_1.Brightness)
    if value == 'SystemSettings':
        for i in LstLblModSettingsTLP1_Info: i.SetText(json.dumps(gl.TLP_1.SystemSettings, sort_keys=True, indent=2))
    for i in LstBtnModSettingsTLP1_Update: i.SetState(1)
    for i in LstLblModSettingsAll: i.SetText(value)
    @Wait(0.3)
    def clearLabel():
        for i in LstBtnModSettingsTLP1_Update: i.SetState(0)
        for i in LstLblModSettingsAll: i.SetText('')

@event(LstBtnModSettingsTLP1_Update, ['Pressed', 'Released'])
def LstBtnModSettingsTLP1_UpdateEvent(button, state):
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        Wait(0.3, lambda: tlp1Update('SleepTimer'))
        Wait(0.8, lambda: tlp1Update('SleepTimerEnabled'))
        Wait(1.3, lambda: tlp1Update('WakeOnMotion'))
        Wait(1.8, lambda: tlp1Update('AutoBrightness'))
        Wait(2.3, lambda: tlp1Update('Brightness'))
        Wait(2.8, lambda: tlp1Update('SystemSettings'))

@event(LstBtnModSettingsTLP1_SleepTimerUpDown, ['Pressed', 'Released', 'Tapped', 'Held', 'Repeated'])
def LstBtnModSettingsTLP1_SleepTimerUpDownEvent(button, state):
    timerVal = gl.TLP_1.SleepTimer//60
    if state == 'Pressed':
        button.SetState(1)
    if state in ('Tapped', 'Repeated'):
        step = {'Tapped':1, 'Repeated':10}[state]
        if button.ID == 38103: timerVal -= step
        elif button.ID == 38104: timerVal += step
        if timerVal < 1: timerVal = 1
        if timerVal > 120: timerVal = 120
        for i in LstBtnModSettingsTLP1_SleepTimerLabel:
            i.SetText('{}'.format(timerVal))
        gl.TLP_1.SetSleepTimer(gl.TLP_1.SleepTimerEnabled, timerVal*60)
    if state in ('Released', 'Tapped'):
        button.SetState(0)
        tlp1Update('SleepTimer')

@event(LstBtnModSettingsTLP1_SleepTimerEnabled, 'Pressed')
def LstBtnModSettingsTLP1_SleepTimerEnabledEvent(button, state):
    gl.TLP_1.SetSleepTimer({38101:'On', 38102:'Off'}[button.ID], gl.TLP_1.SleepTimer)
    tlp1Update('SleepTimerEnabled')

@event(LstBtnModSettingsTLP1_WakeOnMotion, 'Pressed')
def LstBtnModSettingsTLP1_WakeOnMotionEvent(button, state):
    gl.TLP_1.SetWakeOnMotion({38111:'On', 38112:'Off'}[button.ID])
    tlp1Update('WakeOnMotion')

@event(LstBtnModSettingsTLP1_AutoBrightness, 'Pressed')
def LstBtnModSettingsTLP1_AutoBrightnessEvent(button, state):
    gl.TLP_1.SetAutoBrightness({38121:'On', 38122:'Off'}[button.ID])
    tlp1Update('AutoBrightness')

@event(LstSldModSettingsTLP1_Brightness, ['Pressed', 'Changed', 'Released'])
def LstSldModSettingsTLP1_BrightnessEvent(slider, state, value):
    if state == 'Changed':
        gl.TLP_1.SetBrightness(value)
    if state == 'Released':
        tlp1Update('Brightness')

@event(LstBtnModSettingsTLP1_Reboot, 'Held')
def LstBtnModSettingsTLP1_RebootEvent(button, state):
    if state == 'Held':
        button.SetBlinking('Fast', [0,1])
        gl.TLP_1.Reboot()
        Wait(2, lambda: button.SetState(0))

@event(LstBtnModSettingsTLP1_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsTLP1_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsTLP1', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()


#===============================================================================
#                   ModSettingsTLP2
#===============================================================================
# Control panel 2 TLP Pro 725
LstBtnModSettingsTLP2_Hide = [Button(i, 38050, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsTLP2 = [Label(i, 38051) for i in gl.LstTLP]
LstBtnModSettingsTLP2_ConnStatus = [Button(i, 38052) for i in gl.LstTLP]
LstBtnModSettingsTLP2_Update = [Button(i, 38053) for i in gl.LstTLP]
LstBtnModSettingsTLP2_SleepTimerEnabled = [Button(i, k) for i in gl.LstTLP for k in (38151,38152)]
LstBtnModSettingsTLP2_SleepTimerUpDown = [Button(i, k, holdTime=0.5, repeatTime=0.5) for i in gl.LstTLP for k in (38153,38154)]
LstBtnModSettingsTLP2_SleepTimerLabel = [Button(i, 38155) for i in gl.LstTLP]
LstBtnModSettingsTLP2_WakeOnMotion = [Button(i, k) for i in gl.LstTLP for k in (38161,38162)]
LstBtnModSettingsTLP2_AutoBrightness = [Button(i, k) for i in gl.LstTLP for k in (38171,38172)]
LstLblModSettingsTLP2_Brightness = [Label(i, 38182) for i in gl.LstTLP]
LstSldModSettingsTLP2_Brightness = [Slider(i, 38181) for i in gl.LstTLP]
LstBtnModSettingsTLP2_Reboot = [Button(i, 38191, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsTLP2_Info = [Label(i, 38951) for i in gl.LstTLP]

def tlp2Update(value):
    if value == 'SleepTimer':
        for i in LstBtnModSettingsTLP2_SleepTimerLabel: i.SetText('{}'.format(gl.TLP_2.SleepTimer//60))
    if value == 'SleepTimerEnabled':
        for i in LstBtnModSettingsTLP2_SleepTimerEnabled:
            if i.ID == {True:38151, False:38152}[gl.TLP_2.SleepTimerEnabled]:
                i.SetState(1)
            else: i.SetState(0)
    if value == 'WakeOnMotion':
        for i in LstBtnModSettingsTLP2_WakeOnMotion:
            if i.ID == {True:38161, False:38162}[gl.TLP_2.WakeOnMotion]:
                i.SetState(1)
            else: i.SetState(0)
    if value == 'AutoBrightness':
        for i in LstBtnModSettingsTLP2_AutoBrightness:
            if i.ID == {True:38171, False:38172}[gl.TLP_2.AutoBrightness]:
                i.SetState(1)
            else: i.SetState(0)
    if value == 'Brightness':
        for i in LstLblModSettingsTLP2_Brightness: i.SetText('{}'.format(gl.TLP_2.Brightness))
        for i in LstSldModSettingsTLP2_Brightness: i.SetFill(gl.TLP_2.Brightness)
    if value == 'SystemSettings':
        for i in LstLblModSettingsTLP2_Info: i.SetText(json.dumps(gl.TLP_2.SystemSettings, sort_keys=True, indent=2))
    for i in LstBtnModSettingsTLP2_Update: i.SetState(1)
    for i in LstLblModSettingsAll: i.SetText(value)
    @Wait(0.3)
    def clearLabel():
        for i in LstBtnModSettingsTLP2_Update: i.SetState(0)
        for i in LstLblModSettingsAll: i.SetText('')

@event(LstBtnModSettingsTLP2_Update, ['Pressed', 'Released'])
def LstBtnModSettingsTLP2_UpdateEvent(button, state):
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        Wait(0.3, lambda: tlp2Update('SleepTimer'))
        Wait(0.8, lambda: tlp2Update('SleepTimerEnabled'))
        Wait(1.3, lambda: tlp2Update('WakeOnMotion'))
        Wait(1.8, lambda: tlp2Update('AutoBrightness'))
        Wait(2.3, lambda: tlp2Update('Brightness'))
        Wait(2.8, lambda: tlp2Update('SystemSettings'))

@event(LstBtnModSettingsTLP2_SleepTimerUpDown, ['Pressed', 'Released', 'Tapped', 'Held', 'Repeated'])
def LstBtnModSettingsTLP2_SleepTimerUpDownEvent(button, state):
    timerVal = gl.TLP_2.SleepTimer//60
    if state == 'Pressed':
        button.SetState(1)
    if state in ('Tapped', 'Repeated'):
        step = {'Tapped':1, 'Repeated':10}[state]
        if button.ID == 38153: timerVal -= step
        elif button.ID == 38154: timerVal += step
        if timerVal < 1: timerVal = 1
        if timerVal > 120: timerVal = 120
        for i in LstBtnModSettingsTLP2_SleepTimerLabel:
            i.SetText('{}'.format(timerVal))
        gl.TLP_2.SetSleepTimer(gl.TLP_2.SleepTimerEnabled, timerVal*60)
    if state in ('Released', 'Tapped'):
        button.SetState(0)
        tlp2Update('SleepTimer')

@event(LstBtnModSettingsTLP2_SleepTimerEnabled, 'Pressed')
def LstBtnModSettingsTLP2_SleepTimerEnabledEvent(button, state):
    gl.TLP_2.SetSleepTimer({38151:'On', 38152:'Off'}[button.ID], gl.TLP_2.SleepTimer)
    tlp2Update('SleepTimerEnabled')

@event(LstBtnModSettingsTLP2_WakeOnMotion, 'Pressed')
def LstBtnModSettingsTLP2_WakeOnMotionEvent(button, state):
    gl.TLP_2.SetWakeOnMotion({38161:'On', 38162:'Off'}[button.ID])
    tlp2Update('WakeOnMotion')

@event(LstBtnModSettingsTLP2_AutoBrightness, 'Pressed')
def LstBtnModSettingsTLP2_AutoBrightnessEvent(button, state):
    gl.TLP_2.SetAutoBrightness({38171:'On', 38172:'Off'}[button.ID])
    tlp2Update('AutoBrightness')

@event(LstSldModSettingsTLP2_Brightness, ['Pressed', 'Changed', 'Released'])
def LstSldModSettingsTLP2_BrightnessEvent(slider, state, value):
    if state == 'Changed':
        gl.TLP_2.SetBrightness(value)
    if state == 'Released':
        tlp2Update('Brightness')

@event(LstBtnModSettingsTLP2_Reboot, 'Held')
def LstBtnModSettingsTLP2_RebootEvent(button, state):
    if state == 'Held':
        button.SetBlinking('Fast', [0,1])
        gl.TLP_2.Reboot()
        Wait(2, lambda: button.SetState(0))

@event(LstBtnModSettingsTLP2_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsTLP2_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsTLP2', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()


#===============================================================================
#                   ModSettingsDMP64
#===============================================================================
# Audioprocessor DMP 64 Plus C AT
LstBtnModSettingsDMP64_Hide = [Button(i, 39000, holdTime=2) for i in gl.LstTLP]
LstLblModSettingsDMP64 = [Label(i, 39001) for i in gl.LstTLP]
LstBtnModSettingsDMP64_ConnStatus = [Button(i, 39002) for i in gl.LstTLP]
LstBtnModSettingsDMP64_Update = [Button(i, 39003, holdTime=1) for i in gl.LstTLP]
LstLblModSettingsDMP64_Info = [Label(i, 39901) for i in gl.LstTLP]
LstBtnModSettingsDMP64_Label = [Button(i, k) for i in gl.LstTLP for k in (
    39113, 39123, 39133, 39143, 39153, 39163,
    39313, 39316, 39323, 39326, 39333, 39336, 39343, 39346)]

DctBtnModSettingsDMP64_Mixpoint = {
    39211:('MixpointMute', {'Input': '1', 'Output': '1'}),
    39212:('MixpointMute', {'Input': '1', 'Output': '2'}),
    39213:('MixpointMute', {'Input': '1', 'Output': '3'}),
    39214:('MixpointMute', {'Input': '1', 'Output': '4'}),
    39221:('MixpointMute', {'Input': '2', 'Output': '1'}),
    39222:('MixpointMute', {'Input': '2', 'Output': '2'}),
    39223:('MixpointMute', {'Input': '2', 'Output': '3'}),
    39224:('MixpointMute', {'Input': '2', 'Output': '4'}),
    39231:('MixpointMute', {'Input': '3', 'Output': '1'}),
    39232:('MixpointMute', {'Input': '3', 'Output': '2'}),
    39233:('MixpointMute', {'Input': '3', 'Output': '3'}),
    39234:('MixpointMute', {'Input': '3', 'Output': '4'}),
    39241:('MixpointMute', {'Input': '4', 'Output': '1'}),
    39242:('MixpointMute', {'Input': '4', 'Output': '2'}),
    39243:('MixpointMute', {'Input': '4', 'Output': '3'}),
    39244:('MixpointMute', {'Input': '4', 'Output': '4'}),
    39251:('ExpansionBusMixpointMute', {'Input': '1', 'Output': '1'}),
    39252:('ExpansionBusMixpointMute', {'Input': '1', 'Output': '2'}),
    39253:('ExpansionBusMixpointMute', {'Input': '1', 'Output': '3'}),
    39254:('ExpansionBusMixpointMute', {'Input': '1', 'Output': '4'}),
    39261:('ExpansionBusMixpointMute', {'Input': '2', 'Output': '1'}),
    39262:('ExpansionBusMixpointMute', {'Input': '2', 'Output': '2'}),
    39263:('ExpansionBusMixpointMute', {'Input': '2', 'Output': '3'}),
    39264:('ExpansionBusMixpointMute', {'Input': '2', 'Output': '4'}),
}
LstBtnModSettingsDMP64_Mixpoint = [Button(i, k) for i in gl.LstTLP for k in DctBtnModSettingsDMP64_Mixpoint]

DctBtnModSettingsDMP64_UpDown = {
    39111:('InputGain', {'Input':'1'}, 'Down', -18, 80),
    39121:('InputGain', {'Input':'2'}, 'Down', -18, 80),
    39131:('InputGain', {'Input':'3'}, 'Down', -18, 80),
    39141:('InputGain', {'Input':'4'}, 'Down', -18, 80),
    39151:('ExpansionInputPremixerGain', {'Input':'1'}, 'Down', -100, 12),
    39161:('ExpansionInputPremixerGain', {'Input':'2'}, 'Down', -100, 12),
    39311:('OutputPostmixerTrim', {'Output':'1'}, 'Down', -12, 12),
    39321:('OutputPostmixerTrim', {'Output':'2'}, 'Down', -12, 12),
    39331:('OutputPostmixerTrim', {'Output':'3'}, 'Down', -12, 12),
    39341:('OutputPostmixerTrim', {'Output':'4'}, 'Down', -12, 12),
    39314:('OutputAttenuation', {'Output':'1'}, 'Down', -100, 0),
    39324:('OutputAttenuation', {'Output':'2'}, 'Down', -100, 0),
    39334:('OutputAttenuation', {'Output':'3'}, 'Down', -100, 0),
    39344:('OutputAttenuation', {'Output':'4'}, 'Down', -100, 0),
    
    39112:('InputGain', {'Input':'1'}, 'Up', -18, 80),
    39122:('InputGain', {'Input':'2'}, 'Up', -18, 80),
    39132:('InputGain', {'Input':'3'}, 'Up', -18, 80),
    39142:('InputGain', {'Input':'4'}, 'Up', -18, 80),
    39152:('ExpansionInputPremixerGain', {'Input':'1'}, 'Up', -100, 12),
    39162:('ExpansionInputPremixerGain', {'Input':'2'}, 'Up', -100, 12),
    39312:('OutputPostmixerTrim', {'Output':'1'}, 'Up', -12, 12),
    39322:('OutputPostmixerTrim', {'Output':'2'}, 'Up', -12, 12),
    39332:('OutputPostmixerTrim', {'Output':'3'}, 'Up', -12, 12),
    39342:('OutputPostmixerTrim', {'Output':'4'}, 'Up', -12, 12),
    39315:('OutputAttenuation', {'Output':'1'}, 'Up', -100, 0),
    39325:('OutputAttenuation', {'Output':'2'}, 'Up', -100, 0),
    39335:('OutputAttenuation', {'Output':'3'}, 'Up', -100, 0),
    39345:('OutputAttenuation', {'Output':'4'}, 'Up', -100, 0),
}
LstBtnModSettingsDMP64_UpDown = [Button(i, k, holdTime=0.5, repeatTime=0.3)
    for i in gl.LstTLP for k in DctBtnModSettingsDMP64_UpDown]

@event(LstBtnModSettingsDMP64_Update, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDMP64_UpdateEvent(button, state):
    queryList = [('InputGain', {'Input': '{}'.format(i)}) for i in range(1,5)]
    queryList += [('ExpansionInputPremixerGain', {'Input': '{}'.format(i)}) for i in range(1,3)]
    queryList += [('OutputPostmixerTrim', {'Output': '{}'.format(i)}) for i in range(1,5)]
    queryList += [('OutputAttenuation', {'Output': '{}'.format(i)}) for i in range(1,5)]
    queryList += [DctBtnModSettingsDMP64_Mixpoint[i] for i in DctBtnModSettingsDMP64_Mixpoint]
    settingsUpdate(button, state, gl.portDSP, queryList)

@event(LstBtnModSettingsDMP64_UpDown, ['Pressed', 'Released', 'Tapped', 'Held', 'Repeated'])
def LstBtnModSettingsDMP64_UpDownEvent(button, state):
    gl.logEvent(button, state)
    value = gl.portDSP.ReadStatus(DctBtnModSettingsDMP64_UpDown[button.ID][0], DctBtnModSettingsDMP64_UpDown[button.ID][1])
    gl.logEvent('value: {}'.format(value))
    if state == 'Pressed':
        button.SetState(1)
    if state in ('Tapped', 'Repeated'):
        step = {'Tapped':1, 'Repeated':3}[state]
        if DctBtnModSettingsDMP64_UpDown[button.ID][2] == 'Down': value -= step
        elif DctBtnModSettingsDMP64_UpDown[button.ID][2] == 'Up': value += step
        if value < DctBtnModSettingsDMP64_UpDown[button.ID][3]: value = DctBtnModSettingsDMP64_UpDown[button.ID][3]
        if value > DctBtnModSettingsDMP64_UpDown[button.ID][4]: value = DctBtnModSettingsDMP64_UpDown[button.ID][4]
        gl.portDSP.Set(DctBtnModSettingsDMP64_UpDown[button.ID][0], value, DctBtnModSettingsDMP64_UpDown[button.ID][1])
    if state in ('Released', 'Tapped'):
        button.SetState(0)

@event(LstBtnModSettingsDMP64_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsDMP64_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsDMP64', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()


#===============================================================================
#                   ModSettingsSoundbar
#===============================================================================
# Soundbar Bose 300    &    Yamaha YAS-107(108,109)
LstBtnModSettingsSoundbar_Hide = [Button(i, 40000, holdTime=2) for i in gl.LstTLP]

DctBtnModSettingsSoundbar = {
    40111:'Y1_POWER',    # YAS-107
    40112:'Y1_HDMI',
    40113:'Y1_TV',
    40114:'Y1_ANALOG',
    40115:'Y1_BLUETOOTH',
    40116:'Y1_SURROUND',
    40117:'Y1_STEREO',
    40118:'Y1_CLEARVOICE',
    40119:'Y1_BASSEXTENSION',
    40120:'Y1_BLUETOOTHSTANDBY',
    40121:'Y1_DIMMER',
    40122:'Y1_SUBWOOFER+',
    40123:'Y1_SUBWOOFER-',
    40124:'Y1_VOLUME+',
    40125:'Y1_VOLUME-',
    40126:'Y1_MUTE',
    
    40131:'Y3_POWER',    # YAS-108
    40132:'Y3_HDMI',
    40133:'Y3_TV',
    40134:'Y3_ANALOG',
    40135:'Y3_BLUETOOTH',
    40136:'Y3_SURROUND',
    40137:'Y3_STEREO',
    40138:'Y3_3DSURROUND',
    40139:'Y3_INFO',
    40140:'Y3_CLEARVOICE',
    40141:'Y3_BLUETOOTHSTANDBY',
    40142:'Y3_DIMMER',
    40143:'Y3_BASSEXTENSION',
    40144:'Y3_SUBWOOFER+',
    40145:'Y3_SUBWOOFER-',
    40146:'Y3_MUTE',
    40147:'Y3_VOLUME+',
    40148:'Y3_VOLUME-',
    
    40151:'Y2_ALEXA',    # YAS-109
    40152:'Y2_POWER',
    40153:'Y2_HDMI',
    40154:'Y2_TV',
    40155:'Y2_BLUETOOTH',
    40156:'Y2_NET',
    40157:'Y2_CLEARVOICE',
    40158:'Y2_3DSURROUND',
    40159:'Y2_MOVIE',
    40160:'Y2_TV2',
    40161:'Y2_MUSIC',
    40162:'Y2_SPORTS',
    40163:'Y2_GAME',
    40164:'Y2_STEREO',
    40165:'Y2_SUBWOOFER+',
    40166:'Y2_SUBWOOFER-',
    40167:'Y2_BASSEXT',
    40168:'Y2_INFO',
    40169:'Y2_MUTE',
    40170:'Y2_VOLUME+',
    40171:'Y2_VOLUME-',
    
    40181:'YamahaPowerOn',
    40182:'YamahaPowerOff',
    
    40211:'B_POWER',    # Bose 300
    40212:'B_TV',
    40213:'B_BLUETOOTH',
    40214:'B_MUSIC',
    40215:'B_PLAYPAUSE',
    40216:'B_VOLUME+',
    40217:'B_VOLUME-',
    40218:'B_MUTE',
    
    40281:'BosePowerOn',
    40282:'BosePowerOff',
}
LstBtnModSettingsSoundbar = [Button(i, k, holdTime=1) for i in gl.LstTLP for k in DctBtnModSettingsSoundbar]

LstBtnModSettingsSoundbar_2_Hide = [Button(i, 40998, holdTime=2) for i in gl.LstTLP]
LstBtnShowModSettingsSoundbar_2 = [Button(i, 40999) for i in gl.LstTLP]

@event(LstBtnModSettingsSoundbar, ['Pressed', 'Released', 'Tapped', 'Held'])
def LstBtnModSettingsSoundbarEvent(button, state):
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Tapped':
        gl.portBoseYamahaTv.PlayCount(DctBtnModSettingsSoundbar[button.ID])
        button.SetState(0)
    elif state == 'Held':
        gl.portBoseYamahaTv.PlayContinuous(DctBtnModSettingsSoundbar[button.ID])
    elif state == 'Released':
        gl.portBoseYamahaTv.Stop()
        button.SetState(0)

@event(LstBtnModSettingsSoundbar_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsSoundbar_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsSoundbar', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnModSettingsSoundbar_2_Hide, ['Pressed', 'Tapped', 'Held'])
def LstBtnModSettingsSoundbar_2_HideEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSettingsSoundbar_2', 'Hide')
        settingsUpdate('Stop')
    if state == 'Held':
        button.Host.HideAllPopups()

@event(LstBtnShowModSettingsSoundbar_2, 'Pressed')
def LstBtnShowModSettingsSoundbar_2Event(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModSettingsSoundbar_2', 'Show')


#===============================================================================
#                   Initialize
#===============================================================================
def Initialize():
    nightlyShutdown.SetTimes([gl.minutesToString(gl.dctSettings['NightlyShutdown'][1])])
    nightlyShutdown.Enable() if gl.dctSettings['NightlyShutdown'][0] else nightlyShutdown.Disable()
    for i in LstBtnModSettingsNightlyShutdownOnOff:
        i.SetState(1) if gl.dctSettings['NightlyShutdown'][0] else i.SetState(0)
    for i in LstBtnModSettingsNightlyShutdownLabel:
        i.SetText('в {}'.format(gl.minutesToString(gl.dctSettings['NightlyShutdown'][1])[:5]))
    for i in LstBtnModSettingsMotionLabel:
        i.SetText(str(gl.dctSettings['MotionDetectorTimer'])) if gl.dctSettings['MotionDetectorTimer'] > 0 else i.SetText('---')
    
    for i in LstBtnAdmSetExtendMenu:
        i.SetState(1) if gl.dctSettings['Interface']['showExtendMenu'] else i.SetState(0)
    
    for i in LstBtnAdmSetVipHelp:
        i.SetState(1) if gl.dctSettings['Interface']['vipHelp'] else i.SetState(0)
    
    if gl.dctSettings['Interface']['vipHelp']:
        for i in LstLblOffline3: i.SetVisible(True)
        for i in LstLblOfflineQRCode1: i.SetVisible(True)
        for i in LstLblOfflineQRCode2: i.SetVisible(False)
        for i in LstLblOfflineQRCode3: i.SetVisible(False)
        for i in LstLblOfflineQRCode4: i.SetVisible(False)
        for i in LstLblHelpQRCode1: i.SetVisible(True)
        for i in LstLblHelpQRCode2: i.SetVisible(False)
        for i in LstLblHelpQRCode3: i.SetVisible(False)
        for i in LstLblHelpQRCode4: i.SetVisible(False)
        for i in LstLblHelpDialerNum3: i.SetVisible(True)
        for i in LstLblHelpDialer3: i.SetVisible(True)
        for i in LstLblHelpQRCode0: i.SetText('Нужна помощь?\rПозвоните 8-557-42590\rили +7 (499) 673-11-98')
    else:
        for i in LstLblOffline3: i.SetVisible(False)
        for i in LstLblOfflineQRCode1: i.SetVisible(False)
        for i in LstLblOfflineQRCode2: i.SetVisible(False)
        for i in LstLblOfflineQRCode3: i.SetVisible(True)
        for i in LstLblOfflineQRCode4: i.SetVisible(False)
        for i in LstLblHelpQRCode1: i.SetVisible(False)
        for i in LstLblHelpQRCode2: i.SetVisible(False)
        for i in LstLblHelpQRCode3: i.SetVisible(True)
        for i in LstLblHelpQRCode4: i.SetVisible(False)
        for i in LstLblHelpDialerNum3: i.SetVisible(False)
        for i in LstLblHelpDialer3: i.SetVisible(False)
        for i in LstLblHelpQRCode0: i.SetText('Инструкция в Друге\r \r ')
    
    for i in LstBtnAdmSetShowCalendar:
        i.SetState(1) if gl.dctSettings['Interface']['showCalendar'] else i.SetState(0)
    for i in gl.LstTLP:
        if gl.dctSettings['Interface']['showCalendar']:
            i.ShowPopup('PopHome01Light') 
            i.ShowPopup('PopHome01Dark')
        else:
            i.ShowPopup('PopHome00Light') 
            i.ShowPopup('PopHome00Dark')
    
    for i in LstBtnAdmSetShowInput2Button:
        i.SetState(1) if gl.dctSettings['Interface']['Input2Button']['Show'] else i.SetState(0)
    for i in LstBtnAdmSetShowInput4Button:
        i.SetState(1) if gl.dctSettings['Interface']['Input4Button']['Show'] else i.SetState(0)
    for i in LstBtnAdmSetShowInput5Button:
        i.SetState(1) if gl.dctSettings['Interface']['Input5Button']['Show'] else i.SetState(0)
    for i in LstBtnAdmSetShowInput6Button:
        i.SetState(1) if gl.dctSettings['Interface']['Input6Button']['Show'] else i.SetState(0)
    
    for i in LstBtnAdmSetShowAutoprot:
        i.SetState(1) if gl.dctSettings['Interface']['showAutoprot'] else i.SetState(0)
    for i in LstBtnFastDial:
        if i.ID == 3004:
            i.SetVisible(True) if gl.dctSettings['Interface']['showAutoprot'] else i.SetVisible(False)
    
    for i in LstBtnUserSetShowFastNumbers + LstBtnAdmSetShowFastNumbers:
        i.SetState(1) if gl.dctSettings['Interface']['showFastNumbers'] else i.SetState(0)
    for i in LstBtnUserSetShowRecentNumbers + LstBtnAdmSetShowRecentNumbers:
        i.SetState(1) if gl.dctSettings['Interface']['showRecentNumbers'] else i.SetState(0)
    for i in LstBtnUserSetShowQrCode + LstBtnAdmSetShowQrCode:
        i.SetState(1) if gl.dctSettings['Interface']['showQrCode'] else i.SetState(0)
    
    for i in LstBtnUserSetCamMute + LstBtnAdmSetCamMute:
        i.SetState({'On':1, 'Off':0}[gl.dctSettings['CamMuteOnConnect']])
    for i in LstBtnUserSetMicMute + LstBtnAdmSetMicMute:
        i.SetState({'On':1, 'Off':0}[gl.dctSettings['MicMuteOnConnect']])
    
    for i in LstBtnAdmSetShowRecButton:
        i.SetState(1) if gl.dctSettings['Interface']['showRecButton'] else i.SetState(0)
    for i in LstBtnAdmSetShowPartButton:
        i.SetState(1) if gl.dctSettings['Interface']['showPartButton'] else i.SetState(0)
    
    for i in LstBtnAdmSetSoundbarModel:
        i.SetState(1) if DctBtnAdmSetSoundbarModel[i.ID] == gl.dctConfig['BoseYamahaTv']['Model'] else i.SetState(0)
    
    ComposeHeader()
    ComposeVcsBar()
    ComposeContentMenu()
    ShowFaReQr()

def ComposeHeader():
    extendMenu = gl.dctSettings['Interface']['showExtendMenu']
    for i in LstBtnShowModUserSettings: i.SetVisible(extendMenu)
    for i in LstBtnSetTheme: i.SetVisible(not extendMenu)

def ComposeVcsBar():
    if not gl.dctSettings['Interface']['showRecButton'] and not gl.dctSettings['Interface']['showPartButton']:
        for i in gl.LstTLP:
            i.ShowPopup('PopVcs3Dark')
            i.ShowPopup('PopVcs3Light')
    elif not gl.dctSettings['Interface']['showRecButton'] and gl.dctSettings['Interface']['showPartButton']:
        for i in gl.LstTLP:
            i.ShowPopup('PopVcs4Dark')
            i.ShowPopup('PopVcs4Light')
    else:
        for i in gl.LstTLP:
            i.ShowPopup('PopVcs5Dark')
            i.ShowPopup('PopVcs5Light')

def ComposeContentMenu():
    lstFlexContentBtns = []
    if gl.dctSettings['Interface']['Input2Button']['Show']:
        lstFlexContentBtns.append([True, gl.dctSettings['Interface']['Input2Button']['Text'], '2'])
    if gl.dctSettings['Interface']['Input4Button']['Show']:
        lstFlexContentBtns.append([True, gl.dctSettings['Interface']['Input4Button']['Text'], '4'])
    if gl.dctSettings['Interface']['Input5Button']['Show']:
        lstFlexContentBtns.append([True, gl.dctSettings['Interface']['Input5Button']['Text'], '5'])
    if gl.dctSettings['Interface']['Input6Button']['Show']:
        lstFlexContentBtns.append([True, gl.dctSettings['Interface']['Input6Button']['Text'], '6'])
    
    gl.dctFlexContentBtns = {}
    keys = range(8003,8007)
    for i in range(len(keys)):
        gl.dctFlexContentBtns[keys[i]] = lstFlexContentBtns[i] if i < len(lstFlexContentBtns) else [False, '', '0']
    
    for i in LstBtnContent:
        if i.ID in gl.dctFlexContentBtns:
            i.SetVisible(gl.dctFlexContentBtns[i.ID][0])
    
    setBtnContent()

def ShowFaReQr():
    popVcsDial = str(gl.dctSettings['Interface']['showFastNumbers']) + \
                 str(gl.dctSettings['Interface']['showRecentNumbers']) + \
                 str(gl.dctSettings['Interface']['showQrCode'])
    
    if popVcsDial == 'TrueTrueTrue': # Fast+Recent & QR
        for i in gl.LstTLP:
            i.ShowPopup('PopDialerLeftFaReDark')
            i.ShowPopup('PopDialerLeftFaReLight')
            i.ShowPopup('PopDialerRightQrDark')
            i.ShowPopup('PopDialerRightQrLight')
    if popVcsDial == 'FalseTrueTrue':
        for i in gl.LstTLP: # Recent & QR
            i.ShowPopup('PopDialerLeftRecentDark')
            i.ShowPopup('PopDialerLeftRecentLight')
            i.ShowPopup('PopDialerRightQrDark')
            i.ShowPopup('PopDialerRightQrLight')
    if popVcsDial == 'TrueFalseTrue': # Fast & QR
        for i in gl.LstTLP:
            i.ShowPopup('PopDialerLeftFastDark')
            i.ShowPopup('PopDialerLeftFastLight')
            i.ShowPopup('PopDialerRightQrDark')
            i.ShowPopup('PopDialerRightQrLight')
    if popVcsDial == 'FalseFalseTrue': # QR
        for i in gl.LstTLP:
            i.HidePopup('PopDialerLeftFaReDark')
            i.HidePopup('PopDialerLeftFaReLight')
            i.HidePopup('PopDialerLeftFastDark')
            i.HidePopup('PopDialerLeftFastLight')
            i.HidePopup('PopDialerLeftRecentDark')
            i.HidePopup('PopDialerLeftRecentLight')
            i.ShowPopup('PopDialerRightQrDark')
            i.ShowPopup('PopDialerRightQrLight')
    if popVcsDial == 'TrueTrueFalse': # Fast & Recent
        for i in gl.LstTLP:
            i.ShowPopup('PopDialerLeftFastDark')
            i.ShowPopup('PopDialerLeftFastLight')
            i.ShowPopup('PopDialerRightRecentDark')
            i.ShowPopup('PopDialerRightRecentLight')
    if popVcsDial == 'FalseTrueFalse': # Recent
        for i in gl.LstTLP:
            i.ShowPopup('PopDialerLeftRecentDark')
            i.ShowPopup('PopDialerLeftRecentLight')
            i.HidePopup('PopDialerRightRecentDark')
            i.HidePopup('PopDialerRightRecentLight')
            i.HidePopup('PopDialerRightQrDark')
            i.HidePopup('PopDialerRightQrLight')
    if popVcsDial == 'TrueFalseFalse': # Fast
        for i in gl.LstTLP:
            i.ShowPopup('PopDialerLeftFastDark')
            i.ShowPopup('PopDialerLeftFastLight')
            i.HidePopup('PopDialerRightRecentDark')
            i.HidePopup('PopDialerRightRecentLight')
            i.HidePopup('PopDialerRightQrDark')
            i.HidePopup('PopDialerRightQrLight')
    if popVcsDial == 'FalseFalseFalse': # no popups
        for i in gl.LstTLP:
            i.HidePopup('PopDialerLeftFaReDark')
            i.HidePopup('PopDialerLeftFaReLight')
            i.HidePopup('PopDialerLeftFastDark')
            i.HidePopup('PopDialerLeftFastLight')
            i.HidePopup('PopDialerLeftRecentDark')
            i.HidePopup('PopDialerLeftRecentLight')
            i.HidePopup('PopDialerRightRecentDark')
            i.HidePopup('PopDialerRightRecentLight')
            i.HidePopup('PopDialerRightQrDark')
            i.HidePopup('PopDialerRightQrLight')

Initialize()

gl.logEvent('*** adminGUI ***')

