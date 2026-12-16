from extronlib import event
from extronlib.ui import Button, Label, Slider
from extronlib.system import Clock, Timer, Wait

import time

import globals as gl

## Functions -------------------------------------------------------------------

dctStart = {'pwrCount':6, 'inpCount':6, 'input':'HDMI 1'}

def lcdSettings():
    spinner('Stop')
    Wait(10, lambda: gl.portMonitor1.Set('OnScreenDisplay', 'Off'))
    if gl.portMonitor2: Wait(11, lambda: gl.portMonitor2.Set('OnScreenDisplay', 'Off'))

def inputHDMI():
    port = dctStart['input']
    if gl.portMonitor1.ReadStatus('Input') != port: gl.portMonitor1.Set('Input', port)
    else:
        if gl.portMonitor2:
            if gl.portMonitor2.ReadStatus('Input') == port:
                lcdSettings()
                return
        else:
            lcdSettings()
            return
    if gl.portMonitor2:
        if gl.portMonitor2.ReadStatus('Input') != port: gl.portMonitor2.Set('Input', port)
        else:
            if gl.portMonitor1.ReadStatus('Input') == port:
                lcdSettings()
                return
    dctStart['inpCount'] -= 1
    if dctStart['inpCount'] > 0:
        Wait(6, inputHDMI)
    else:
        lcdSettings()

def powerOn(*args):
    if args and args[0] in ('HDMI 1', 'HDMI 2'):
        spinner(72)
        dctStart['pwrCount'] = 6
        dctStart['inpCount'] = 6
        dctStart['input'] = args[0]
        soundbarWakeUp()
        SoundbarTimer.Restart()
    if gl.portMonitor1.ReadStatus('Power') != 'On': gl.portMonitor1.Set('Power', 'On')
    else:
        if gl.portMonitor2:
            if gl.portMonitor2.ReadStatus('Power') == 'On':
                inputHDMI()
                return
        else:
            inputHDMI()
            return
    if gl.portMonitor2:
        if gl.portMonitor2.ReadStatus('Power') != 'On': gl.portMonitor2.Set('Power', 'On')
        else:
            if gl.portMonitor1.ReadStatus('Power') == 'On':
                inputHDMI()
                return
    dctStart['pwrCount'] -= 1
    if dctStart['pwrCount'] > 0:
        Wait(6, powerOn)
    else:
        inputHDMI()

def soundbarWakeUp(timer=None, count=None):
    if gl.dctConfig['BoseYamahaTv']['Model'] == 'BOSE300':
        gl.portBoseYamahaTv.PlayCount('BosePowerOn')
        Wait(1, lambda: gl.portBoseYamahaTv.PlayCount('B_TV'))
    if gl.dctConfig['BoseYamahaTv']['Model'] == 'YAS107':
        gl.portBoseYamahaTv.PlayCount('YamahaPowerOn')
        Wait(1, lambda: gl.portBoseYamahaTv.PlayCount('Y1_TV'))
    if gl.dctConfig['BoseYamahaTv']['Model'] == 'YAS108':
        gl.portBoseYamahaTv.PlayCount('YamahaPowerOn')
        Wait(1, lambda: gl.portBoseYamahaTv.PlayCount('Y3_ANALOG'))
    if gl.dctConfig['BoseYamahaTv']['Model'] == 'YAS109':
        gl.portBoseYamahaTv.PlayCount('YamahaPowerOn')
        Wait(1, lambda: gl.portBoseYamahaTv.PlayCount('Y2_TV'))

powerOffCounter = 6

def powerOff(*args):
    global powerOffCounter
    if args and args[0] == 'Start':
        gl.systemState = 'PowerOff'
        spinner(36)
        powerOffCounter = 6
        clearMods()
        gl.portMatrix.Set('Input', '1', {'Type': 'Audio/Video'})
    if gl.portMonitor1.ReadStatus('Power') != 'Off': gl.portMonitor1.Set('Power', 'Off')
    else:
        if gl.portMonitor2:
            if gl.portMonitor2.ReadStatus('Power') == 'Off':
                for i in gl.LstTLP: i.ShowPage('PageStart')
                spinner('Stop')
                return
        else:
            for i in gl.LstTLP: i.ShowPage('PageStart')
            spinner('Stop')
            return
    if gl.portMonitor2:
        if gl.portMonitor2.ReadStatus('Power') != 'Off': gl.portMonitor2.Set('Power', 'Off')
        else:
            if gl.portMonitor1.ReadStatus('Power') == 'Off':
                for i in gl.LstTLP: i.ShowPage('PageStart')
                spinner('Stop')
                return
    powerOffCounter -= 1
    if powerOffCounter > 0:
        Wait(6, powerOff)
    else:
        for i in gl.LstTLP: setSystemMenu(i, 'PageStart')
        spinner('Stop')

SoundbarTimer = Timer(300, soundbarWakeUp)
SoundbarTimer.Stop()

micMuteChilled = True

def micMuteCalmDown():
    global micMuteChilled
    micMuteChilled = True
    gl.MessagingSystem.Send('micMuteChilled = True')

micMuteDebouncingWait = Wait(0.7, micMuteCalmDown)

def shure(value):
    global micMuteChilled
    gl.MessagingSystem.Send('shure: {}'.format(value))
    micMuteDebouncingWait.Restart()
    if micMuteChilled:
        micMuteChilled = False
        gl.micMute = value
        for i in LstBtnVcsMicMute:
            i.SetState(0) if gl.micMute == 'On' else i.SetState(1)
        if gl.portCodec.ReadStatus('MicMute') != gl.micMute: gl.portCodec.Set('MicMute', gl.micMute)
        gl.portMicGate.Send('\x01' + 'DeviceMute' + '\x02' + gl.micMute + '\x03')

#===============================================================================
#                   PageStart
#===============================================================================
LstBtnStart = [Button(i, 1000) for i in gl.LstTLP]

@event(LstBtnStart, 'Pressed')
def LstBtnStartEvent(button, state):
    gl.logEvent(button, state)
    setSystemState('Presentation')

#===============================================================================
#                   PageHome
#===============================================================================
LstBtnLogo = [Button(i, 1001, holdTime = 3) for i in gl.LstTLP]
LstBtnShowModVolume = [Button(i, 1002) for i in gl.LstTLP]
LstBtnShowModUserSettings = [Button(i, 1003) for i in gl.LstTLP]
LstBtnHelp = [Button(i, 1004) for i in gl.LstTLP]
LstBtnPower = [Button(i, 1005, holdTime = 2) for i in gl.LstTLP]
LstLblPageHomeHeader = [Label(i, 1020) for i in gl.LstTLP]
LstLblPageStartDate = [Label(i, 1101) for i in gl.LstTLP]
LstLblTime = [Label(i, 1102) for i in gl.LstTLP]
LstBtnVcsLamp = [Button(i, 1201) for i in gl.LstTLP]
LstLblVcsNumber = [Label(i, 1202) for i in gl.LstTLP]
LstBtnShowDialer = [Button(i, 2099) for i in gl.LstTLP]
LstBtnShowModContent = [Button(i, 2000) for i in gl.LstTLP]
LstLblContent = [Label(i, 2100) for i in gl.LstTLP]
LstBtnShowModCamPresHome = [Button(i, 4206) for i in gl.LstTLP] # for BYOM mode
for i in LstBtnShowModContent: i.SetState(1)
for i in LstBtnShowModCamPresHome: i.SetVisible(False)
for i in LstLblContent: i.SetText('')

months = ('января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря')

def DateTime():
    day = time.strftime('%d ')
    year = time.strftime(' %Y')
    t = time.strftime(' %H:%M')
    m = int(time.strftime('%m'))
    for i in LstLblPageStartDate: i.SetText(day + months[m-1] + year)
    for i in LstLblTime: i.SetText(day + months[m-1] + t)
    DateTimeWait.Restart()

DateTimeWait = Wait(60, DateTime)
DateTime()

def setSystemMenu(host, name, action=None):
    theme = gl.dctSettings['Interface'][host.DeviceAlias]['Theme']
    if 'Page' in name[:4]:
        if name != 'PageStart':
            name = name + theme
        host.ShowPage(name)
        gl.systemMenu[host]['Page'] = name
    if 'Mod' in name[:3]:
        if action == 'Show':
            if name == 'ModHelp':
                name = {
                    'PageHomeDark':  'ModHelpHome',
                    'PageHomeLight': 'ModHelpHome',
                    'PageDialerDark':  'ModHelpDialer',
                    'PageDialerLight': 'ModHelpDialer',
                    'PageVcsDark':     'ModHelpVcs',
                    'PageVcsLight':    'ModHelpVcs',
                }[gl.systemMenu[host]['Page']]
            if name != 'ModParticipantsSettings' and 'ModSettings' not in name:
                checkName = name + {'Dark':'Light', 'Light':'Dark'}[theme]
                if checkName in gl.systemMenu[host]['Mod']:
                    host.HidePopup(checkName)
                    try:
                        gl.systemMenu[host]['Mod'].remove(checkName)
                    except:
                        pass
                name = name + theme
            host.ShowPopup(name)
            gl.systemMenu[host]['Mod'].append(name)
        else:
            if name != 'ModParticipantsSettings' and 'ModSettings' not in name:
                name = name + theme
            host.HidePopup(name)
            try:
                gl.systemMenu[host]['Mod'].remove(name)
            except:
                pass
    if len(gl.systemMenu[host]['Mod']) > 3:
        gl.systemMenu[host]['Mod'] = gl.systemMenu[host]['Mod'][-3:]
    gl.MessagingSystem.Send('{}'.format(gl.systemMenu))

def clearMods():
    gl.isModVcsLayoutsShown = False
    for host in gl.systemMenu:
        for name in gl.systemMenu[host]['Mod']:
            name = name.replace('Dark', '')
            name = name.replace('Light', '')
            if name != 'ModSpinner': setSystemMenu(host, name, 'Hide')

def byomBtnsHideShow(value):
    for i in LstBtnShowModCamPresHome: i.SetVisible({'Hide':False, 'Show':True}[value])

def setBtnContent():
    inp3 = gl.portMatrix.ReadStatus('InputSignalStatus', {'Input':'3'})
    inp7 = gl.portMatrix.ReadStatus('InputSignalStatus', {'Input':'7'})
    inp8 = gl.portMatrix.ReadStatus('InputSignalStatus', {'Input':'8'})
    
    for i in LstBtnContent:
        if i.ID == 8001:
            txt = gl.dctSettings['Interface']['Input3Button']['Text']
            if inp3 == 'Not Active':
                i.SetEnable(0)
                i.SetState(2)
                i.SetText('        ' + txt + ' (нет сигнала)')
            else:
                if gl.presSourceNumber == '3':
                    i.SetEnable(1)
                    i.SetState(1)
                else:
                    i.SetEnable(1)
                    i.SetState(0)
                i.SetText('        ' + txt)
        
        elif i.ID == 8002:
            txt = gl.dctSettings['Interface']['Input7Button']['Text']
            if inp7 == 'Not Active' and inp8 == 'Not Active':
                i.SetEnable(0)
                i.SetState(2)
                i.SetText('        ' + txt + ' (нет сигнала)')
            else:
                if gl.presSourceNumber in ('7','8'):
                    i.SetEnable(1)
                    i.SetState(1)
                else:
                    i.SetEnable(1)
                    i.SetState(0)
                i.SetText('        ' + txt)
        
        else:
            if gl.dctFlexContentBtns[i.ID][0]:
                inp = gl.dctFlexContentBtns[i.ID][2]
                txt = gl.dctFlexContentBtns[i.ID][1]
                if gl.portMatrix.ReadStatus('InputSignalStatus', {'Input': inp}) == 'Not Active':
                    i.SetEnable(0)
                    i.SetState(2)
                    i.SetText('        ' + txt + ' (нет сигнала)')
                else:
                    if gl.presSourceNumber == inp:
                        i.SetEnable(1)
                        i.SetState(1)
                    else:
                        i.SetEnable(1)
                        i.SetState(0)
                    i.SetText('        ' + txt)

def switchPresSource():
    if gl.presSourceNumber != '0':
        gl.portMatrix.Set('Input', gl.presSourceNumber, {'Type': 'Audio/Video'})
    setBtnContent()
    #for i in LstLblContent:
        #i.SetText({
            #'0': 'Нет сигнала',
            #'2': gl.dctSettings['Interface']['Input2Button']['Text'],
            #'3': gl.dctSettings['Interface']['Input3Button']['Text'],
            #'4': gl.dctSettings['Interface']['Input4Button']['Text'],
            #'5': gl.dctSettings['Interface']['Input5Button']['Text'],
            #'6': gl.dctSettings['Interface']['Input6Button']['Text'],
            #'7': gl.dctSettings['Interface']['Input7Button']['Text'],
            #'8': gl.dctSettings['Interface']['Input8Button']['Text'],
        #}[gl.presSourceNumber])
    tvBtnsHideShow('Show') if gl.presSourceNumber == '4' else tvBtnsHideShow('Hide')
    byomBtnsHideShow('Show') if gl.presSourceNumber == '5' else byomBtnsHideShow('Hide')

def setSystemState(value):
    gl.logEvent('setSystemState({})'.format(value))
    
    if value == 'PowerOff':
        powerOff('Start')
        hangupProcedure()
        SoundbarTimer.Stop()
        gl.portMicGate.Send('\x01' + 'LEDBrightness' + '\x02' + 'Disabled' + '\x03')
    
    if value == 'Presentation':
        if gl.systemState == 'PowerOff': powerOn('HDMI 1')
        else:
            if gl.portMonitor1.ReadStatus('Input') != 'HDMI 1': gl.portMonitor1.Set('Input', 'HDMI 1')
            if gl.portMonitor2 and gl.portMonitor2.ReadStatus('Input') != 'HDMI 1':
                gl.portMonitor2.Set('Input', 'HDMI 1')
        for i in gl.LstTLP: setSystemMenu(i, 'PageHome')
        switchPresSource()
        
        for i in LstBtnVcsLamp: i.SetState(0)
        for i in LstLblVcsNumber: i.SetText('')
        gl.phoneNumber = ''
        for i in LstLblDialer: i.SetText(gl.phoneNumber)
        gl.vcsRecord = 'Off'
        for i in LstBtnVcsRecord: i.SetState(0)
        gl.portMatrix.Send('\x1Bm20006*0AU\r')
        gl.portMatrix.Send('\x1Bm20107*0AU\r')
        gl.autoprotocol = False
        autoprotNote('Hide')
        clearParticipants()
        #gl.micMute = 'On'
        shure('On')
        gl.portMicGate.Send('\x01' + 'LEDBrightness' + '\x02' + 'Disabled' + '\x03')
        gl.systemState = 'Presentation'
    
    if value == 'Vcs':
        if gl.systemState == 'PowerOff': powerOn('HDMI 2')
        else:
            if gl.portMonitor1.ReadStatus('Input') != 'HDMI 2': gl.portMonitor1.Set('Input', 'HDMI 2')
            if gl.portMonitor2 and gl.portMonitor2.ReadStatus('Input') != 'HDMI 2':
                gl.portMonitor2.Set('Input', 'HDMI 2')
            spinner('Stop')
        for i in LstBtnVcsLamp: i.SetState(1)
        for i in gl.LstTLP: setSystemMenu(i, 'PageVcs')
        
        gl.portMatrix.Set('Input', '1', {'Type': 'Audio/Video'})
        
        #gl.micMute = gl.dctSettings['MicMuteOnConnect'] if not gl.autoprotocol else 'Off'
        value = gl.dctSettings['MicMuteOnConnect'] if not gl.autoprotocol else 'Off'
        shure(value)
        
        gl.camMute = gl.dctSettings['CamMuteOnConnect']
        gl.portCodec.Set('CameraMute', gl.camMute)
        for i in LstBtnVcsCameraMute:
            i.SetState(0) if gl.camMute == 'On' else i.SetState(1)
        preset = {'On':'6', 'Off':gl.lastCamPreset}[gl.camMute]
        gl.portCodec.Set('CameraPreset', preset, {'Action': 'Recall'})
        
        gl.portMatrix.Send('\x1Bm20006*1AU\r')
        gl.portMatrix.Send('\x1Bm20107*1AU\r')
        
        startParticipants()
        
        gl.portMicGate.Send('\x01' + 'LEDBrightness' + '\x02' + '100%' + '\x03')
        
        gl.systemState = 'Vcs'

@event(LstBtnLogo, 'Held')
def LstBtnLogoEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModSettingsPin', 'Show')

@event(LstBtnShowModVolume, 'Pressed')
def LstBtnShowModVolumeEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModVolume', 'Show')

@event(LstBtnShowModUserSettings, 'Pressed')
def LstBtnShowModUserSettingsEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModUserSettings', 'Show')

@event(LstBtnHelp, 'Pressed')
def LstBtnHelpEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModHelp', 'Show')

@event(LstBtnPower, ['Pressed', 'Released', 'Tapped', 'Held'])
def LstBtnPowerEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    if state == 'Tapped':
        button.SetState(0)
        setSystemMenu(button.Host, 'ModConfirmPowerOff', 'Show')
    elif state == 'Held':
        button.SetState(0)
        setSystemState('PowerOff')
#        powerOff('Start')
#        hangupProcedure()

@event(LstBtnShowDialer, 'Pressed')
def LstBtnShowDialerEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'PageDialer')

@event(LstBtnShowModContent, 'Pressed')
def LstBtnShowModContentEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModContent', 'Show')

#===============================================================================
#                   ModContent
#===============================================================================
DctBtnContent = {
    8001: '        Apple TV',
    8002: '        Провод',
    8003: '        ТВ',
    8004: '',
    8005: '',
    8006: '',
}
LstBtnContent = [Button(i, k) for i in gl.LstTLP for k in DctBtnContent]
LstBtnHideModContent = [Button(i, 8199) for i in gl.LstTLP]
for i in LstBtnContent: i.SetText(DctBtnContent[i.ID])
for i in LstBtnContent:
    if DctBtnContent[i.ID] == '': i.SetVisible(False)

@event(LstBtnContent, 'Pressed')
def LstBtnContentEvent(button, state):
    gl.logEvent(button, state)
    soundbarWakeUp()
    gl.presSourceNumber = {
        8001: '3',
        8002: gl.autoInput,
        8003: gl.dctFlexContentBtns[8003][2],
        8004: gl.dctFlexContentBtns[8004][2],
        8005: gl.dctFlexContentBtns[8005][2],
        8006: gl.dctFlexContentBtns[8006][2],
    }[button.ID]
    if gl.systemState != 'Presentation':
        setSystemState('Presentation')
    else:
        switchPresSource()

@event(LstBtnHideModContent, 'Pressed')
def LstBtnHideModContentEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModContent', 'Hide')

#===============================================================================
#                   ModVolume
#===============================================================================
LstBtnMainMute = [Button(i, 1301) for i in gl.LstTLP]
LstSldMainVolume = [Slider(i, 1302) for i in gl.LstTLP]
LstBtnHideModVolume = [Button(i, 1304) for i in gl.LstTLP]
for i in LstSldMainVolume: i.SetRange(-50,0,1)

@event(LstSldMainVolume, ['Changed', 'Released'])
def LstSldMainVolumeEvent(slider, state, value):
    if state == 'Changed':
        for i in LstSldMainVolume: i.SetFill(value)
        gl.portMatrix.Send('wD9*{0}GRPM\r'.format(value * 10)) # так быстрее
    else:
        for i in LstBtnShowModVolume + LstBtnMainMute: i.SetState(0)
        gl.logEvent(slider, state, value)

@event(LstBtnMainMute, 'Pressed')
def LstBtnMainMuteEvent(button, state):
    gl.logEvent(button, state)
    gl.portMatrix.Set('GroupOutputVolume', -90)
    for i in LstBtnShowModVolume + LstBtnMainMute: i.SetState(1)
    for i in LstSldMainVolume: i.SetFill(-50)

@event(LstBtnHideModVolume, 'Pressed')
def LstBtnHideModVolumeEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModVolume', 'Hide')

#===============================================================================
#                   PageDialer
#===============================================================================
LstBtnFastDial = [Button(i, k, holdTime = 2) for i in gl.LstTLP for k in range(3001,3005)]
LstBtnRecentNums = [Button(i, k, holdTime = 2) for i in gl.LstTLP for k in range(3021,3024)]
LstBtnDialerDeleteChar = [Button(i, 3113, holdTime = 1) for i in gl.LstTLP]
LstBtnDialerCall = [Button(i, 3114, holdTime = 5) for i in gl.LstTLP]
LstLblDialer = [Label(i, 3120) for i in gl.LstTLP]
DctChar = {3101:'1', 3102:'2', 3103:'3', 3104:'4', 3105:'5', 3106:'6', 3107:'7',
           3108:'8', 3109:'9', 3110:'0', 3111:'*', 3112:'#'}
LstBtnDialer = [Button(i, k, holdTime = 0.5) for i in gl.LstTLP for k in DctChar]
LstBtnShowPageHome = [Button(i, 1030) for i in gl.LstTLP]

for i in LstBtnRecentNums: i.SetText('')

lstRecentNums = ['', '', '']

def recentNums():
    if lstRecentNums[1] != gl.phoneNumber and lstRecentNums[0] != gl.phoneNumber:
        lstRecentNums[2] = lstRecentNums[1]
        lstRecentNums[1] = lstRecentNums[0]
        lstRecentNums[0] = gl.phoneNumber
    if lstRecentNums[0] != gl.phoneNumber:
        lstRecentNums[1] = lstRecentNums[0]
        lstRecentNums[0] = gl.phoneNumber
    list(map(lambda o: o.SetText('   ' + lstRecentNums[o.ID-3021]), LstBtnRecentNums))

def callProcedure():
    spinner(24)
    gl.systemState = 'Dialing'
    for i in LstLblVcsNumber: i.SetText(gl.phoneNumber)
    gl.portCodec.Set('Call', gl.phoneNumber, {'Baudrate': gl.dctSettings['Codec']['CallBandwidth']})
    recentNums()
    @Wait(20)
    def showModConnectEvent():
        if gl.portCodec.ReadStatus('ConferenceTypeStatus') == 'No call' and gl.systemState == 'Dialing':
            for i in LstLblConnectFailure1: i.SetText(gl.phoneNumber)
            for i in gl.LstTLP: setSystemMenu(i, 'ModConnectFailure', 'Show')
            gl.portQR.Set('Notification', 'status',
                {'params': {'status': 'idle', 'reason': 'Disconnected by user'}})

@event(LstBtnRecentNums, ['Pressed', 'Released', 'Tapped', 'Held'])
def LstBtnRecentNumsEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Tapped':
        button.SetState(0)
        if len(lstRecentNums[button.ID-3021]) > 0:
            gl.phoneNumber = lstRecentNums[button.ID-3021]
            for i in LstLblDialer: i.SetText('   ' + gl.phoneNumber)
            callProcedure()
    elif state == 'Held':
        button.SetState(0)
        lstRecentNums[button.ID-3021] = ''
        for i in LstBtnRecentNums:
            if i.ID == button.ID: i.SetText('')

@event(LstBtnFastDial, ['Pressed', 'Released', 'Tapped', 'Held'])
def LstBtnFastDialEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Tapped':
        button.SetState(0)
        gl.phoneNumber = gl.dctSettings['FastDial'][button.ID-3001]
        for i in LstLblDialer: i.SetText('   ' + gl.phoneNumber)
        if len(gl.phoneNumber) < 8:
            for i in LstLblDialer:
                i.SetText('too short number')
                @Wait(1)
                def clearLabel():
                    for i in LstLblDialer: i.SetText('   ' + gl.phoneNumber)
        else:
            if button.ID == 3004:
                gl.autoprotocol = True
                autoprotNote('Show')
                
            callProcedure()
    elif state == 'Held':
        button.SetState(0)
        gl.dctSettings['FastDial'][button.ID-3001] = gl.phoneNumber
        gl.saveSettings()
        Initialize()

@event(LstBtnDialer, ['Pressed', 'Held', 'Tapped'])
def LstBtnDialerEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        gl.phoneNumber = gl.phoneNumber + DctChar[button.ID]
        for i in LstLblDialer:
            i.SetText('   ' + gl.phoneNumber)
    elif state == 'Held':
        if button.ID == 3110:
            gl.phoneNumber = gl.phoneNumber[:-1]
            gl.phoneNumber = gl.phoneNumber + '+'
        elif button.ID == 3111:
            gl.phoneNumber = gl.phoneNumber[:-1]
            gl.phoneNumber = gl.phoneNumber + '.'
        for i in LstLblDialer:
            i.SetText('   ' + gl.phoneNumber)
        button.SetState(0)
    else:
        button.SetState(0)

@event(LstBtnDialerDeleteChar, ['Pressed', 'Released', 'Held', 'Tapped'])
def LstBtnDialerDeleteCharEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        if gl.phoneNumber != '':
            gl.phoneNumber = gl.phoneNumber[:-1]
    elif state == 'Held':
        button.SetState(0)
        gl.phoneNumber = ''
    elif state == 'Tapped':
        button.SetState(0)
    else:
        button.SetState(0)
    for i in LstLblDialer:
        i.SetText('   ' + gl.phoneNumber)

@event(LstBtnDialerCall, ['Pressed', 'Released', 'Tapped', 'Held'])
def LstBtnDialerCallEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Tapped':
        button.SetState(0)
        if len(gl.phoneNumber) < 8:
            for i in LstLblDialer:
                i.SetText('too short number')
                @Wait(1)
                def clearLabel():
                    for i in LstLblDialer: i.SetText('   ' + gl.phoneNumber)
        else:
            callProcedure()
    elif state == 'Held':
        button.SetState(0)
        for i in gl.LstTLP: setSystemMenu(button.Host, 'PageVcs')

@event(LstBtnShowPageHome, 'Pressed')
def LstBtnShowPageHomeEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'PageHome')

#===============================================================================
#                   PageVcs
#===============================================================================
LstBtnShowModContentVcs = [Button(i, 4001) for i in gl.LstTLP]
LstLblVcsContent = [Label(i, 4010) for i in gl.LstTLP]
DctBtnCamPreset = {4101:'1', 4102:'2', 4103:'3', 4104:'4', 4105:'4', 4106:'6'} # 4105 and 4106 for admin menu
LstBtnCamPreset = [Button(i, k, holdTime = 2) for i in gl.LstTLP for k in DctBtnCamPreset]
LstBtnShowModVcsLayouts = [Button(i, 4201, holdTime = 2.5) for i in gl.LstTLP]
LstLblShowModVcsLayout = [Label(i, 4211) for i in gl.LstTLP]
LstBtnShowModSecondDialer = [Button(i, 4202) for i in gl.LstTLP]
LstLblShowModSecondDialer = [Label(i, 4212) for i in gl.LstTLP]
LstBtnShowModParticipants = [Button(i, 4203, holdTime = 5) for i in gl.LstTLP]
LstLblShowModParticipants = [Label(i, 4213) for i in gl.LstTLP]
LstBtnVcsRecord = [Button(i, 4204) for i in gl.LstTLP]
LstLblVcsRecord = [Label(i, 4214) for i in gl.LstTLP]
LstBtnShowModCamPres = [Button(i, 4205) for i in gl.LstTLP]
LstLblShowModCamPres = [Label(i, 4215) for i in gl.LstTLP]
LstBtnVcsMicMute = [Button(i, 4301) for i in gl.LstTLP]
LstBtnVcsCameraMute = [Button(i, 4302) for i in gl.LstTLP]
LstBtnVcsShowModConfirmHangup = [Button(i, 4401, holdTime = 2) for i in gl.LstTLP]
LstBtnVcsContentLabel = [Button(i, 4020) for i in gl.LstTLP]
LstBtnVcsAutoprotLamp = [Button(i, 1211) for i in gl.LstTLP]
LstLblVcsAutoprot = [Label(i, 1212) for i in gl.LstTLP]
LstBtnVcsAutoprotNote = [Button(i, 1213) for i in gl.LstTLP]
LstBtnHideAutoprotNote = [Button(i, 1214) for i in gl.LstTLP]
for i in LstBtnVcsAutoprotLamp: i.SetState(1)

for i in LstBtnVcsContentLabel: i.SetVisible(0)

def autoprotNote(action = 'Show'):
    if action == 'Show':
        for i in LstBtnVcsAutoprotLamp + LstLblVcsAutoprot + LstBtnVcsAutoprotNote + LstBtnHideAutoprotNote:
            i.SetVisible(True)
    if action == 'Hide':
        for i in LstBtnVcsAutoprotLamp + LstLblVcsAutoprot + LstBtnVcsAutoprotNote + LstBtnHideAutoprotNote:
            i.SetVisible(False)

@event(LstBtnHideAutoprotNote, 'Pressed')
def LstBtnHideAutoprotNotePressed(button, state):
    gl.logEvent(button, state)
    for i in LstBtnVcsAutoprotNote + LstBtnHideAutoprotNote:
        i.SetVisible(False)

def setVcsPres():
    txt = ''
    if gl.portCodec.ReadStatus('Presentation') == 'Start':
        for i in LstBtnShowModContentVcs: i.SetState(1)
        txt = {
            '0': '',
            '3': gl.dctSettings['Interface']['Input3Button']['Text'],
            '7': gl.dctSettings['Interface']['Input7Button']['Text'],
            '8': gl.dctSettings['Interface']['Input8Button']['Text'],
        }[gl.vcsContentNumber]
    else:
        for i in LstBtnShowModContentVcs: i.SetState(0)
        if gl.dctSettings['SwitchMode'] == 'Auto':
            gl.vcsContentNumber = gl.autoInput
            setBtnVcsContent()
            if gl.vcsContentNumber != '0':
                gl.portMatrix.Set('LoopOut', gl.vcsContentNumber)
        
    for i in LstLblVcsContent: i.SetText(txt)
    spinner('Stop')

@event(LstBtnShowModContentVcs, 'Pressed')
def LstBtnShowModContentVcsPressed(button, state):
    gl.logEvent(button, state)
    if button.State == 0:
        setSystemMenu(button.Host, 'ModContentVcs', 'Show')
    else:
        gl.portCodec.Set('Presentation', 'Stop')
        spinner(2)

@event(LstBtnVcsShowModConfirmHangup, ['Pressed', 'Released', 'Tapped', 'Held'])
def LstBtnVcsShowModConfirmHangupEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Held':
        button.SetState(0)
        spinner(10)
        hangupProcedure()
    elif state == 'Tapped':
        button.SetState(0)
        for i in gl.LstTLP: setSystemMenu(i, 'ModConfirmHangup', 'Show')

@event(LstBtnVcsMicMute, 'Pressed')
def LstBtnVcsMicMutePressed(button, state):
    gl.logEvent(button, state)
    value = {'On':'Off', 'Off':'On'}[gl.micMute]
    shure(value)

@event(LstBtnVcsCameraMute, 'Pressed')
def LstBtnVcsCameraMutePressed(button, state):
    gl.logEvent(button, state)
    gl.camMute = {'On':'Off', 'Off':'On'}[gl.camMute]
    gl.portCodec.Set('CameraMute', gl.camMute)
    for i in LstBtnVcsCameraMute:
        i.SetState(0) if gl.camMute == 'On' else i.SetState(1)
    preset = {'On':'6', 'Off':gl.lastCamPreset}[gl.camMute]
    gl.portCodec.Set('CameraPreset', preset, {'Action': 'Recall'})

@event(LstBtnShowModVcsLayouts, ['Pressed', 'Released', 'Tapped', 'Held'])
def LstBtnShowModVcsLayoutsEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        gl.isModVcsLayoutsShown = True
        gl.UpdateVcsLayouts()
    elif state == 'Tapped':
        setSystemMenu(button.Host, 'ModVcsLayouts', 'Show')
    elif state == 'Held':
        setSystemMenu(button.Host, 'ModVcsLayoutsFull', 'Show')
    if state in ('Tapped', 'Released'):
        button.SetState(0)

@event(LstBtnCamPreset, ['Pressed', 'Tapped', 'Held'])
def LstBtnCamPresetEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        gl.lastCamPreset = DctBtnCamPreset[button.ID]
    elif state == 'Tapped':
        button.SetState(0)
        gl.portCodec.Set('CameraPreset', gl.lastCamPreset, {'Action': 'Recall'})
    elif state == 'Held':
        if button.ID != 4104:
            gl.portCodec.Set('CameraPreset', gl.lastCamPreset, {'Action': 'Save'})
            for i in LstLblCamPreset: i.SetText('Сохранено')
            @Wait(1)
            def clearLabel():
                for i in LstLblCamPreset: i.SetText('Для сохранения ракурса удерживайте\r кнопку в течение 2 сек.')
        button.SetState(0)

@event(LstBtnShowModCamPres + LstBtnShowModCamPresHome, ['Pressed', 'Released'])
def LstBtnShowModCamPresEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Released':
        button.SetState(0)
        setSystemMenu(button.Host, 'ModCamPresets', 'Show')

@event(LstBtnShowModSecondDialer, ['Pressed', 'Released'])
def LstBtnShowModSecondDialerEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        gl.secondDialerNumber = ''
        for i in LstLblSecondDialer: i.SetText(gl.secondDialerNumber)
        setSystemMenu(button.Host, 'ModSecondDialer', 'Show')

@event(LstBtnVcsRecord, 'Pressed')
def LstBtnVcsRecordEvent(button, state):
    gl.logEvent(button, state)
    if gl.vcsRecord == 'Off':
        for i in LstLblConfirmRecord: i.SetText('Включить запись ?')
    else:
        for i in LstLblConfirmRecord: i.SetText('Остановить запись ?')
    setSystemMenu(button.Host, 'ModConfirmRecord', 'Show')

#===============================================================================
#                   ModContentVcs
#===============================================================================
DctBtnVcsContent = {
    8101: '        Apple TV',
    8102: '        Провод',
    8103: '',
    8104: '',
    8105: '',
}
LstBtnVcsContent = [Button(i, k) for i in gl.LstTLP for k in DctBtnVcsContent]
LstBtnVcsContentStart = [Button(i, 8201) for i in gl.LstTLP]
LstBtnHideModContentVcs = [Button(i, 8198) for i in gl.LstTLP]
for i in LstBtnVcsContent: i.SetText(DctBtnVcsContent[i.ID])
for i in LstBtnVcsContent:
    if DctBtnVcsContent[i.ID] == '': i.SetVisible(False)

def setBtnVcsContent():
    inp3 = gl.portMatrix.ReadStatus('InputSignalStatus', {'Input':'3'})
    inp7 = gl.portMatrix.ReadStatus('InputSignalStatus', {'Input':'7'})
    inp8 = gl.portMatrix.ReadStatus('InputSignalStatus', {'Input':'8'})
    
    for i in LstBtnVcsContent:
        if i.ID == 8101:
            txt = gl.dctSettings['Interface']['Input3Button']['Text']
            if inp3 == 'Not Active':
                i.SetEnable(0)
                i.SetState(2)
                i.SetText('        ' + txt + ' (нет сигнала)')
            else:
                if gl.vcsContentNumber == '3':
                    i.SetEnable(1)
                    i.SetState(1)
                else:
                    i.SetEnable(1)
                    i.SetState(0)
                i.SetText('        ' + txt)
        
        if i.ID == 8102:
            txt = gl.dctSettings['Interface']['Input7Button']['Text']
            if inp7 == 'Not Active' and inp8 == 'Not Active':
                i.SetEnable(0)
                i.SetState(2)
                i.SetText('        ' + txt + ' (нет сигнала)')
            else:
                if gl.vcsContentNumber in ('7','8'):
                    i.SetEnable(1)
                    i.SetState(1)
                else:
                    i.SetEnable(1)
                    i.SetState(0)
                i.SetText('        ' + txt)

@event(LstBtnVcsContent, 'Pressed')
def LstBtnVcsContentEvent(button, state):
    gl.logEvent(button, state)
    gl.vcsContentNumber = {
        8101: '3',
        8102: gl.autoInput,
    }[button.ID]
    setBtnVcsContent()
    gl.portMatrix.Set('LoopOut', gl.vcsContentNumber)

@event(LstBtnVcsContentStart, 'Pressed')
def LstBtnVcsContentStartEvent(button, state):
    gl.logEvent(button, state)
    if gl.portCodec.ReadStatus('Presentation') != 'Start' and gl.vcsContentNumber != '0':
        gl.portCodec.Set('Presentation', 'Start')
        setSystemMenu(button.Host, 'ModContentVcs', 'Hide')
        spinner(2)

@event(LstBtnHideModContentVcs, 'Pressed')
def LstBtnHideModContentVcsEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModContentVcs', 'Hide')

#===============================================================================
#                   ModCamPresets
#===============================================================================
LstLblCamPreset = [Label(i, 4511) for i in gl.LstTLP]
DctMoveBtns = {4501:('CameraControl', 'Start tilting upward',      'Stop tilting upward'),
               4502:('CameraControl', 'Start tilting downward',    'Stop tilting downward'),
               4503:('CameraControl', 'Start moving to the left',  'Stop moving to the left'),
               4504:('CameraControl', 'Start moving to the right', 'Stop moving to the right'),
               4505:('CameraControl', 'Start zooming in',          'Stop zooming in'),
               4506:('CameraControl',  'Start zooming out',        'Stop zooming out')
               }
LstBtnCamMove = [Button(i, k) for i in gl.LstTLP for k in DctMoveBtns]
LstBtnHideModCamPresets = [Button(i, 4199) for i in gl.LstTLP]

@event(LstBtnCamMove, ['Pressed', 'Released'])
def LstBtnCamMoveEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        gl.portCodec.Set(DctMoveBtns[button.ID][0], DctMoveBtns[button.ID][1])
    else:
        button.SetState(0)
        gl.portCodec.Set(DctMoveBtns[button.ID][0], DctMoveBtns[button.ID][2])

@event(LstBtnHideModCamPresets, ['Pressed', 'Released'])
def LstBtnHideModCamPresetsEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Released':
        button.SetState(0)
        setSystemMenu(button.Host, 'ModCamPresets', 'Hide')

#===============================================================================
#                   ModSecondDialer
#===============================================================================
DctBtnSecondDialer = {5101:'1', 5102:'2', 5103:'3', 5104:'4', 5105:'5', 5106:'6',
                      5107:'7', 5108:'8', 5109:'9', 5110:'0', 5111:'*', 5112:'#'}
LstBtnSecondDialer = [Button(i, k) for i in gl.LstTLP for k in DctBtnSecondDialer]
LstLblSecondDialer = [Label(i, 5114) for i in gl.LstTLP]
LstBtnHideModSecondDialer = [Button(i, 5199) for i in gl.LstTLP]

@event(LstBtnSecondDialer, ['Pressed', 'Released'])
def LstBtnSecondDialerEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        char = DctBtnSecondDialer[button.ID]
        gl.secondDialerNumber += char
        for i in LstLblSecondDialer: i.SetText('   ' + gl.secondDialerNumber)
        gl.portCodec.Set('SecondDial', char)
    else:
        button.SetState(0)
        if gl.secondDialerNumber[-1:] == '#':
            setSystemMenu(button.Host, 'ModSecondDialer', 'Hide')

@event(LstBtnHideModSecondDialer, ['Pressed', 'Released'])
def LstBtnHideModSecondDialerEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Released':
        button.SetState(0)
        setSystemMenu(button.Host, 'ModSecondDialer', 'Hide')

#===============================================================================
#                   ModVcsLayouts
#===============================================================================
DctBtnVcsLayouts = {7101: [2], 7102: [3,4], 7103: [6,7,8,9], 7104: [1], 7105: [5,10,11,12,13,14,15,16,17,18,19]}
LstBtnVcsLayouts = [Button(i, k) for i in gl.LstTLP for k in DctBtnVcsLayouts]
LstBtnHideModVcsLayouts = [Button(i, 7198) for i in gl.LstTLP]

def setLayoutsBtns():
    
    for i in LstBtnVcsLayouts:
        if i.ID == 7102:
            if gl.vcsLayoutCurMode == 3: i.SetText('            Презентация локальная')
            elif gl.vcsLayoutCurMode == 4: i.SetText('            Презентация удалённая')
            else: i.SetText('            Презентация')
        
        if gl.vcsLayoutCurMode in DctBtnVcsLayouts[i.ID]:
            i.SetEnable(1)
            i.SetState(1)
        else:
            if any([x in DctBtnVcsLayouts[i.ID] for x in gl.vcsLayoutModeList]):
                i.SetEnable(1)
                i.SetState(0)
            else:
                i.SetEnable(0)
                i.SetState(2)
    
    for i in LstBtnVcsLayoutsFull:
        if DctBtnVcsLayoutsFull[i.ID] == gl.vcsLayoutCurMode:
            i.SetEnable(1)
            i.SetState(1)
        else:
            if DctBtnVcsLayoutsFull[i.ID] in gl.vcsLayoutModeList:
                i.SetEnable(1)
                i.SetState(0)
            else:
                i.SetEnable(0)
                i.SetState(2)

@event(LstBtnVcsLayouts, 'Pressed')
def LstBtnVcsLayoutsEvent(button, state):
    gl.logEvent(button, state)
    availableLayouts = list(set(DctBtnVcsLayouts[button.ID]) & set(gl.vcsLayoutModeList))
    availableLayouts.reverse() # due to the higher priority of layout 4 (remote presentation)
    if gl.vcsLayoutCurMode in availableLayouts:
        next_index = availableLayouts.index(gl.vcsLayoutCurMode) + 1
        if next_index == len(availableLayouts): next_index = 0
        layout = availableLayouts[next_index]
    else:
        layout = availableLayouts[0]
    gl.portCodec.Set('Combination', layout)
    
    for i in LstBtnVcsLayouts:
        if i.ID == button.ID:
            i.SetState(1)
        else:
            if i.State == 1: i.SetState(0)

@event(LstBtnHideModVcsLayouts, ['Pressed', 'Released'])
def LstBtnHideModVcsLayoutsEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Released':
        button.SetState(0)
        gl.isModVcsLayoutsShown = False
        setSystemMenu(button.Host, 'ModVcsLayouts', 'Hide')

#===============================================================================
#                   ModVcsLayoutsFull
#===============================================================================
DctBtnVcsLayoutsFull = {7001: 1, 7002: 2, 7003: 3, 7004: 4, 7005: 6, 7006: 7,
        7007: 8, 7008: 9, 7009: 11, 7010: 12, 7011: 14, 7012: 15}
LstBtnVcsLayoutsFull = [Button(i, k) for i in gl.LstTLP for k in DctBtnVcsLayoutsFull]
LstBtnVcsLayoutsFullChange = [Button(i, 7021) for i in gl.LstTLP]
LstBtnHideModVcsLayoutsFull = [Button(i, 7199) for i in gl.LstTLP]

@event(LstBtnVcsLayoutsFull, 'Pressed')
def LstBtnVcsLayoutsFullEvent(button, state):
    gl.logEvent(button, state)
    gl.portCodec.Set('Combination', DctBtnVcsLayoutsFull[button.ID])
    for i in LstBtnVcsLayoutsFull:
        if i.ID == button.ID: i.SetState(1)
        else:
            if i.State == 1: i.SetState(0)

@event(LstBtnVcsLayoutsFullChange, ['Pressed', 'Released'])
def LstBtnVcsLayoutsFullChangeEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        gl.portCodec.Set('Combination', 'Change')
    else:
        button.SetState(0)

@event(LstBtnHideModVcsLayoutsFull, ['Pressed', 'Released'])
def LstBtnHideModVcsLayoutsFullEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Released':
        button.SetState(0)
        gl.isModVcsLayoutsShown = False
        setSystemMenu(button.Host, 'ModVcsLayoutsFull', 'Hide')

#===============================================================================
#                   ModTv
#===============================================================================
LstBtnShowModTv = [Button(i, 26000) for i in gl.LstTLP]
LstBtnHideModTv = [Button(i, 26199) for i in gl.LstTLP]
DctBtnTv = {
    26001:'TV1', 26002:'TV2', 26003:'TV3', 26004:'TV4', 26005:'TV5',
    26006:'TV6', 26007:'TV7', 26008:'TV8', 26009:'TV9', 26010:'TV0',
    26011:'TVCHUP', 26012:'TVCHDOWN', 26013:'TVPOWER', 26014:'TVHOME', 26015:'TVRETURN',
    26016:'TVUP', 26017:'TVDOWN', 26018:'TVLEFT', 26019:'TVRIGHT', 26020:'TVOK'
}
LstBtnTv = [Button(i, k) for i in gl.LstTLP for k in DctBtnTv]

def tvBtnsHideShow(value):
    if value == 'Hide':
        for i in LstBtnTv:
            if i.ID in (26011,26012): i.SetVisible(False)
        for i in LstBtnShowModTv: i.SetVisible(False)
    if value == 'Show':
        for i in LstBtnTv:
            if i.ID in (26011,26012): i.SetVisible(True)
        for i in LstBtnShowModTv: i.SetVisible(True)

@event(LstBtnShowModTv, 'Pressed')
def LstBtnShowModTvEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModTv', 'Show')

@event(LstBtnHideModTv, 'Pressed')
def LstBtnHideModTvEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModTv', 'Hide')

@event(LstBtnTv, ['Pressed', 'Released'])
def LstBtnTvEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        gl.portBoseYamahaTv.PlayCount(DctBtnTv[button.ID])
    elif state == 'Released':
        button.SetState(0)

#===============================================================================
#                   ModHelp
#===============================================================================
LstBtnHideModHelpHome = [Button(i, 10109) for i in gl.LstTLP]
LstBtnHideModHelpDialer = [Button(i, 10129) for i in gl.LstTLP]
LstBtnHideModHelpVcs = [Button(i, 10149) for i in gl.LstTLP]
LstLblHelpQRCode0 = [Label(i, 10200) for i in gl.LstTLP]
LstLblHelpQRCode1 = [Label(i, 10211) for i in gl.LstTLP]
LstLblHelpQRCode2 = [Label(i, 10212) for i in gl.LstTLP]
LstLblHelpQRCode3 = [Label(i, 10213) for i in gl.LstTLP]
LstLblHelpQRCode4 = [Label(i, 10214) for i in gl.LstTLP]
LstLblHelpDialerNum3 = [Label(i, 10123) for i in gl.LstTLP]
LstLblHelpDialer3 = [Label(i, 10133) for i in gl.LstTLP]

@event(LstBtnHideModHelpHome, ['Pressed', 'Released'])
def LstBtnHideModHelpHomeEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    if state == 'Released':
        button.SetState(0)
        setSystemMenu(button.Host, 'ModHelpHome', 'Hide')

@event(LstBtnHideModHelpDialer, ['Pressed', 'Released'])
def LstBtnHideModHelpDialerEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    if state == 'Released':
        button.SetState(0)
        setSystemMenu(button.Host, 'ModHelpDialer', 'Hide')

@event(LstBtnHideModHelpVcs, ['Pressed', 'Released'])
def LstBtnHideModHelpVcsEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    if state == 'Released':
        button.SetState(0)
        setSystemMenu(button.Host, 'ModHelpVcs', 'Hide')

#===============================================================================
#                   ModConfirmHangup
#===============================================================================
LstBtnHideModConfirmHangup = [Button(i, 18002) for i in gl.LstTLP]
LstBtnVcsHangup = [Button(i, 18001) for i in gl.LstTLP]

@event(LstBtnHideModConfirmHangup, ['Pressed', 'Released'])
def LstBtnHideModConfirmHangupEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        for i in gl.LstTLP: setSystemMenu(i, 'ModConfirmHangup', 'Hide')

def hangupProcedure():
    if gl.systemState != 'PowerOff':
        setSystemState('Presentation')
    if gl.portCodec.ReadStatus('ConferenceTypeStatus') != 'No call':
        gl.portCodec.Set('PhoneHook', 'Hangup')
        gl.portCodec.Set('CameraPreset', '6', {'Action': 'Recall'})

@event(LstBtnVcsHangup, ['Pressed', 'Released'])
def LstBtnVcsHangupEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        spinner(20)
        for i in gl.LstTLP: setSystemMenu(i, 'ModConfirmHangup', 'Hide')
        hangupProcedure()

#===============================================================================
#                   ModConfirmPowerOff
#===============================================================================
LstBtnHideModConfirmPowerOff = [Button(i, 17002) for i in gl.LstTLP]
LstBtnPowerOff = [Button(i, 17001) for i in gl.LstTLP]

@event(LstBtnPowerOff, ['Pressed', 'Released'])
def LstBtnPowerOffEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        setSystemState('PowerOff')
        for i in gl.LstTLP: setSystemMenu(i, 'ModConfirmPowerOff', 'Hide')

@event(LstBtnHideModConfirmPowerOff, ['Pressed', 'Released'])
def LstBtnHideModConfirmPowerOffEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        for i in gl.LstTLP: setSystemMenu(i, 'ModConfirmPowerOff', 'Hide')

#===============================================================================
#                   ModConnectFailure
#===============================================================================
LstBtnHideModConnectFailure = [Button(i, 21001) for i in gl.LstTLP]
LstLblConnectFailure1 = [Label(i, 21002) for i in gl.LstTLP]

@event(LstBtnHideModConnectFailure, ['Pressed', 'Released'])
def LstBtnHideModConnectFailureEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        for i in gl.LstTLP: setSystemMenu(i, 'ModConnectFailure', 'Hide')

#===============================================================================
#                   ModTimerPowerOff and Occupancy Sensor
#===============================================================================
LstBtnTimerPowerOffCancel = [Button(i, 20002) for i in gl.LstTLP]
LstLblTimerPowerOff = [Label(i, 20001) for i in gl.LstTLP]

countdown = 30
countdownState = 'Stop'

@event(gl.portOCS100, 'StateChanged')
def OccupancySensorChanged(interface, state):
    global countdown, countdownState
    sendOccupState(state)
    if state == 'On':
        countdown = gl.dctSettings['MotionDetectorTimer'] * 60
        if countdown > 0:
            countdownProcedure()
    elif state == 'Off':
        countdownState = 'Stop'
        for i in gl.LstTLP: setSystemMenu(i, 'ModTimerPowerOff', 'Hide')

def sendOccupState(state):
    value = {'On': 'Unoccuped', 'Off': 'Occuped'}[state]
    gl.logEvent('Room', value)
    GveId = gl.dctConfig['OCS']['GveId']
    gl.GVEServer.SendStatus(GveId, 'Occupancy', value)

occupState = 'On' if gl.portOCS100.State == 'On' else 'Off'
sendOccupState(occupState)

def countdownRun():
    global countdown, countdownState
    m, s = divmod(countdown, 60)
    for i in LstLblTimerPowerOff: i.SetText('{:02d}:{:02d}'.format(m, s))
    if countdown == 600:
        for i in gl.LstTLP: setSystemMenu(i, 'ModTimerPowerOff', 'Show')
    countdown -= 1
    if countdown < 0:
        countdownState = 'Stop'
        gl.logEvent('System powered off')
        setSystemState('PowerOff')
        for i in gl.LstTLP: setSystemMenu(i, 'ModTimerPowerOff', 'Hide')
    if countdownState == 'Run':
        Wait(1, countdownRun)

def countdownProcedure(clock=None, dt=None):
    global countdown, countdownState
    if gl.systemState != 'PowerOff':
        if clock == None:
            gl.logEvent('Unocupped timeout countdown started.')
        else:
            countdown = 600
            gl.logEvent('NightlyShutdown countdown started.')
        countdownState = 'Run'
        countdownRun()

nightlyShutdown = Clock(['23:00:00'], None, countdownProcedure)

@event(LstBtnTimerPowerOffCancel, 'Pressed')
def LstBtnTimerPowerOffCancelEvent(button, state):
    global countdownState
    gl.logEvent(button, state)
    countdownState = 'Stop'
    for i in gl.LstTLP: setSystemMenu(i, 'ModTimerPowerOff', 'Hide')

#===============================================================================
#                   ModSpinner
#===============================================================================
LstBtnSpinner = [Button(i, 16001) for i in gl.LstTLP]

StopSpinnerWait = Wait(1, lambda: showModSpinner('Stop'))

def spinner(value):
    global StopSpinnerWait
    if value == 'Stop':
        showModSpinner('Stop')
        StopSpinnerWait.Cancel()
    else:
        showModSpinner('Start')
        StopSpinnerWait = Wait(value, lambda: showModSpinner('Stop'))

SpinnerSections = 15
SpinnerSpeed = 1/SpinnerSections
SpinnerState = None
SpCurrSection = 0

def rotateSpinner():
    global SpinnerState
    global SpCurrSection
    if SpinnerState == 'Start':
        for i in LstBtnSpinner:
            i.SetState(SpCurrSection)
        SpCurrSection = SpCurrSection + 1 if SpCurrSection < SpinnerSections-1 else 0
        SpinnerWait.Restart()
    else:
        pass

SpinnerWait = Wait(SpinnerSpeed, rotateSpinner)
SpinnerWait.Cancel()

def showModSpinner(value):
    global SpinnerState
    global SpCurrSection
    SpCurrSection = 0
    SpinnerState = value
    if value == 'Start':
        for i in gl.LstTLP:
            setSystemMenu(i, 'ModSpinner', 'Show')
            SpinnerWait.Restart()
    elif value == 'Stop':
        for i in gl.LstTLP:
            setSystemMenu(i, 'ModSpinner', 'Hide')

#===============================================================================
#                   ModParticipantsSettings
#===============================================================================
LstBtnParticipantsSetReq = [Button(i, k) for i in gl.LstTLP for k in (14411,14412)]
LstBtnParticipantsPollTimeUpDown = [Button(i, k, holdTime = 0.5, repeatTime=0.3) for i in gl.LstTLP for k in (14413, 14414)]
LstBtnParticipantsTimeLabel1 = [Button(i, 14415) for i in gl.LstTLP]
LstBtnParticipantsTimeLabel2 = [Button(i, 14416) for i in gl.LstTLP]
LstBtnParticipantsSendRequest = [Button(i, 14417) for i in gl.LstTLP]
LstBtnParticipantsLabelRequest = [Button(i, 14418) for i in gl.LstTLP]
LstBtnParticipantsLabelAnswer = [Button(i, 14419) for i in gl.LstTLP]
LstBtnParticipantsFontSize = [Button(i, k) for i in gl.LstTLP for k in (14454,14456,14458,14460)]

DctBtnParticTestNum = {14501:'1', 14502:'2', 14503:'3', 14504:'4', 14505:'5',
                       14506:'6', 14507:'7', 14508:'8', 14509:'9', 14510:'0'}
LstBtnParticTestNum = [Button(i, k) for i in gl.LstTLP for k in DctBtnParticTestNum]
LstBtnParticTestDelChar = [Button(i, 14511, holdTime = 1) for i in gl.LstTLP]
LstLblParticTestNumber = [Label(i, 14521) for i in gl.LstTLP]
LstBtnParticTestServ = [Button(i, k) for i in gl.LstTLP for k in (14531,14532)]
LstBtnHideModParticipantsSettings = [Button(i, 14198) for i in gl.LstTLP]

@event(LstBtnHideModParticipantsSettings, ['Pressed', 'Released'])
def LstBtnHideModParticipantsSettingsEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Released':
        button.SetState(0)
        setSystemMenu(button.Host, 'ModParticipantsSettings', 'Hide')

#===============================================================================
#                   ModParticipants
#===============================================================================
LstBtnParticipantsPageBack = [Button(i, 14441) for i in gl.LstTLP]
LstBtnParticipantsPageNext = [Button(i, 14442) for i in gl.LstTLP]
LstBtnParticipantsTestMode = [Button(i, 14470, holdTime = 2) for i in gl.LstTLP]
LstBtnParticipantsTest = [Button(i, k) for i in gl.LstTLP for k in (14471,14472)]
LstLblParticipantsHeader = [Label(i, 14420) for i in gl.LstTLP]
LstLblParticipantsPageNum = [Label(i, 14421) for i in gl.LstTLP]
LstLblParticipantsTotalCount = [Label(i, 14422) for i in gl.LstTLP]
LstLblParticipants = [Label(i, k) for i in gl.LstTLP for k in range(14001,14015)]
LstBtnHideModParticipants = [Button(i, 14199) for i in gl.LstTLP]

@event(LstBtnHideModParticipants, ['Pressed', 'Released'])
def LstBtnHideModParticipantsEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Released':
        button.SetState(0)
        setSystemMenu(button.Host, 'ModParticipants', 'Hide')

@event(LstBtnParticipantsFontSize, 'Pressed')
def LstBtnParticipantsFontSizeEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Participants']['FontSize'] = \
        {14460:'20', 14458:'18', 14456:'16', 14454:'14'}[button.ID]
    for i in LstBtnParticipantsFontSize:
        i.SetState(0) if i.ID == button.ID else i.SetState(1)

@event(LstBtnParticipantsSetReq, 'Pressed')
def LstBtnParticipantsSetReqEvent(button, state):
    gl.logEvent(button, state)
    for i in LstBtnParticipantsSetReq:
        i.SetState(0) if i.ID == button.ID else i.SetState(1)
    if button.ID == 14411:
        gl.dctSettings['Participants']['ReqMode'] = 'once'
        for i in LstBtnParticipantsTimeLabel1 + LstBtnParticipantsTimeLabel2:
            i.SetState(1)
        for i in LstBtnParticipantsPollTimeUpDown:
            i.SetState(2)
            i.SetEnable(False)
        getParticipants('Stop')
    else:
        gl.dctSettings['Participants']['ReqMode'] = 'poll'
        for i in LstBtnParticipantsTimeLabel1 + LstBtnParticipantsTimeLabel2:
            i.SetState(0)
        for i in LstBtnParticipantsPollTimeUpDown:
            i.SetState(0)
            i.SetEnable(True)
        getParticipants('Start')
    gl.saveSettings()

@event(LstBtnParticipantsPollTimeUpDown, ['Pressed', 'Released', 'Tapped', 'Repeated'])
def LstBtnParticipantsPollTimeUpDownEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed': button.SetState(1)
    if state in ('Pressed', 'Repeated'):
        step = {'Pressed':1, 'Repeated':10}[state]
        if button.ID == 14413: gl.dctSettings['Participants']['PollTime'] -= step
        elif button.ID == 14414: gl.dctSettings['Participants']['PollTime'] += step
        if gl.dctSettings['Participants']['PollTime'] < 1: gl.dctSettings['Participants']['PollTime'] = 1
        if gl.dctSettings['Participants']['PollTime'] > 120: gl.dctSettings['Participants']['PollTime'] = 120
        for i in LstBtnParticipantsTimeLabel1: i.SetText(str(gl.dctSettings['Participants']['PollTime']))
    if state in ('Tapped', 'Released'):
        button.SetState(0)
        gl.saveSettings()

@event(LstBtnParticipantsSendRequest, ['Pressed', 'Released'])
def LstBtnParticipantsSendRequestEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        UpdateParticipants()
    elif state == 'Released':
        button.SetState(0)

@event(LstBtnParticTestNum, ['Pressed', 'Released'])
def LstBtnParticTestNumEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        gl.participantsNumber = gl.participantsNumber + DctBtnParticTestNum[button.ID]
        for i in LstLblParticTestNumber:
            i.SetText(gl.participantsNumber)
    else:
        button.SetState(0)

@event(LstBtnParticTestDelChar, ['Pressed', 'Released', 'Held', 'Tapped'])
def LstBtnParticTestDelCharEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        if gl.participantsNumber != '':
            gl.participantsNumber = gl.participantsNumber[:-1]
    elif state == 'Held':
        button.SetState(0)
        gl.participantsNumber = ''
    elif state == 'Tapped':
        button.SetState(0)
    else:
        button.SetState(0)
    for i in LstLblParticTestNumber:
        i.SetText(gl.participantsNumber)

@event(LstBtnParticTestServ, 'Pressed')
def LstBtnParticTestServEvent(button, state):
    gl.logEvent(button, state)
    gl.participantsService = {14531:'vcs', 14532:'jazz'}[button.ID]
    for i in LstBtnParticTestServ:
        if i.ID == button.ID: i.SetState(0)
        else: i.SetState(1)

@event(LstBtnParticipantsPageBack, ['Pressed', 'Released'])
def LstBtnParticipantsPageBackEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        gl.participantsPage -= 1
        createParticipantsPage()
    else:
        button.SetState(0)

@event(LstBtnParticipantsPageNext, ['Pressed', 'Released'])
def LstBtnParticipantsPageNextEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
        gl.participantsPage += 1
        createParticipantsPage()
    else:
        button.SetState(0)

@event(LstBtnShowModParticipants, ['Pressed', 'Released', 'Tapped', 'Held'])
def LstBtnShowModParticipantsEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Tapped':
        button.SetState(0)
        setSystemMenu(button.Host, 'ModParticipants', 'Show')
    elif state == 'Held':
        button.SetState(0)
        setSystemMenu(button.Host, 'ModParticipantsSettings', 'Show')

@event(LstBtnParticipantsTestMode, ['Pressed', 'Released', 'Tapped', 'Held'])
def LstBtnParticipantsTestModeEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    elif state == 'Tapped':
        button.SetState(0)
    elif state == 'Held':
        for i in LstBtnParticipantsTest: i.SetVisible(True)
        getParticipants('Stop')

@event(LstBtnParticipantsTest, ['Pressed', 'Released'])
def LstBtnParticipantsTestEvent(button, state):
    gl.logEvent(button, state)
    lstTest = ['{} Александров Александр Александрович'.format(i+1) for i in range({14471:20, 14472:100}[button.ID])]
    if state == 'Pressed':
        button.SetState(1)
        gl.portParticipants.WriteStatus('Participants', lstTest, None)
        gl.participantsService = 'vcs'
        gl.participantsPage = 0
        createParticipantsPage()
    else:
        button.SetState(0)

def clearParticipants():
    gl.participantsPage = 0
    for i in LstBtnParticipantsTest: i.SetVisible(False)
    for i in LstBtnParticipantsTestMode: i.SetState(0)
    gl.portParticipants.Set('Clear', None)
    gl.portJazzParticipants.Set('Clear', None)
    createParticipantsPage()

def startParticipants():
    currentNum()
    getParticipants('Start')
    

def currentNum():
    gl.participantsNumber = gl.phoneNumber
    if gl.participantsNumber[:3] == '876':
        gl.participantsService = 'jazz'
        gl.GetJazzToken()
    else:
        gl.participantsService = 'vcs'
    for i in LstBtnParticTestServ:
        if i.ID == {'vcs':14531, 'jazz':14532}[gl.participantsService]: i.SetState(0)
        else: i.SetState(1)
    for i in LstLblParticTestNumber:
        i.SetText(gl.participantsNumber)

def UpdateParticipants():
    if gl.participantsService == 'jazz':
        gl.portJazzParticipants.Update('Participants', {'Number':gl.participantsNumber})
    else:
        gl.portParticipants.Update('Participants', {'Number':gl.participantsNumber[1:]})

def getParticipants(*args):
    if args and args[0] == 'Stop': gl.participantsPollState = 'Stop'
    if args and args[0] == 'Start': gl.participantsPollState = 'Start'
    if gl.participantsPollState == 'Start':
        UpdateParticipants()
        if gl.dctSettings['Participants']['ReqMode'] == 'poll' \
                and gl.systemState != 'PowerOff' \
                and LstBtnParticipantsTest[0].Visible == False \
                and gl.portCodec.ReadStatus('ConferenceTypeStatus') != 'No call':
            Wait(gl.dctSettings['Participants']['PollTime'], getParticipants)
        else:
            gl.participantsPollState = 'Stop'
            for i in LstLblParticipantsTotalCount: i.SetText('')

def createParticipantsPage():
    stringsPerPage, stringCut = (14,40)
    lstPart = []
    if gl.participantsService == 'vcs':
        part = gl.portParticipants.ReadStatus('Participants', None)
        if part: lstPart = part
    elif gl.participantsService == 'jazz':
        part = gl.portJazzParticipants.ReadStatus('Participants', None)
        if part:
            for i in part: lstPart.append(i['participantName'])
    
    for i in LstLblParticipantsHeader: i.SetText('Участники ({})'.format(len(lstPart)))
    for i in LstLblParticipantsTotalCount: i.SetText('{}'.format(len(lstPart)))
    
    for i in LstLblParticipants:
        if i.ID in range(14001, 14001+stringsPerPage):
            index = i.ID - 14001   + gl.participantsPage * stringsPerPage
            if index < len(lstPart):
                i.SetText('{}'.format(lstPart[index])[:stringCut])
            else:
                i.SetText('')
    
    for i in LstBtnParticipantsPageBack:
        if gl.participantsPage > 0:
            i.SetVisible(1)
        else:
            i.SetVisible(0)
    
    for i in LstBtnParticipantsPageNext:
        if len(lstPart) > (gl.participantsPage + 1) * stringsPerPage:
            i.SetVisible(1)
        else:
            i.SetVisible(0)
    
    pages = int(len(lstPart) / stringsPerPage) + 1
    page = gl.participantsPage + 1
    pages_text = ''
    if pages > 1: pages_text = '{}/{}'.format(page, pages)
    for i in LstLblParticipantsPageNum: i.SetText(pages_text)

#===============================================================================
#                   ModConfirmRecord
#===============================================================================
LstBtnHideModConfirmRecord = [Button(i, 51002) for i in gl.LstTLP]
LstBtnRecConfirmed = [Button(i, 51001) for i in gl.LstTLP]
LstLblConfirmRecord = [Label(i, 51101) for i in gl.LstTLP]

@event(LstBtnHideModConfirmRecord, ['Pressed', 'Released'])
def LstBtnHideModConfirmRecordEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        for i in gl.LstTLP: setSystemMenu(i, 'ModConfirmRecord', 'Hide')

def checkRec():
    gl.portParticipants.Update('Participants', {'Number':gl.phoneNumber[-8:]})
    if 'vcs_recording_server' in gl.portParticipants.ReadStatus('Participants', None):
        gl.vcsRecord = 'On'
        for i in LstBtnVcsRecord: i.SetState(1)
    else:
        gl.vcsRecord = 'Off'
        for i in LstBtnVcsRecord: i.SetState(0)
        for i in gl.LstTLP: setSystemMenu(i, 'ModRecordFailure', 'Show')

@event(LstBtnRecConfirmed, ['Pressed', 'Released'])
def LstBtnRecConfirmedEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        if gl.vcsRecord == 'Off':
            for i in LstBtnVcsRecord: i.SetBlinking('Medium', [0,1])
            gl.portCodec.Set('SecondDial', '*')
            gl.portCodec.Set('SecondDial', '2')
            Wait(3, checkRec)
        else:
            gl.portCodec.Set('SecondDial', '*')
            gl.portCodec.Set('SecondDial', '3')
            gl.vcsRecord = 'Off'
            for i in LstBtnVcsRecord: i.SetState(0)
        for i in gl.LstTLP: setSystemMenu(i, 'ModConfirmRecord', 'Hide')

#===============================================================================
#                   ModRecordFailure
#===============================================================================
LstBtnHideModRecordFailure = [Button(i, 22001) for i in gl.LstTLP]

@event(LstBtnHideModRecordFailure, ['Pressed', 'Released'])
def LstBtnHideModRecordFailureEvent(button, state):
    gl.logEvent(button, state)
    if state == 'Pressed':
        button.SetState(1)
    else:
        button.SetState(0)
        for i in gl.LstTLP: setSystemMenu(i, 'ModRecordFailure', 'Hide')

#===============================================================================
#                   ModUserSettings
#===============================================================================
LstBtnHideModUserSettings = [Button(i, 6199) for i in gl.LstTLP]
LstBtnSetTheme = [Button(i, 1006) for i in gl.LstTLP]    # hide in extended menu
LstBtnUserSetTheme = [Button(i, 6001) for i in gl.LstTLP]
LstLblUserSetTheme = [Label(i, 6101) for i in gl.LstTLP]
LstBtnUserSetCamMute = [Button(i, 6002) for i in gl.LstTLP]    # event in adminGUI
LstLblUserSetCamMute = [Label(i, 6102) for i in gl.LstTLP]    # event in adminGUI
LstBtnUserSetMicMute = [Button(i, 6003) for i in gl.LstTLP]    # event in adminGUI
LstLblUserSetMicMute = [Label(i, 6103) for i in gl.LstTLP]    # event in adminGUI
LstBtnUserSetShowFastNumbers = [Button(i, 6004) for i in gl.LstTLP]    # event in adminGUI
LstLblUserSetShowFastNumbers = [Label(i, 6104) for i in gl.LstTLP]    # event in adminGUI
LstBtnUserSetShowRecentNumbers = [Button(i, 6005) for i in gl.LstTLP]    # event in adminGUI
LstLblUserSetShowRecentNumbers = [Label(i, 6105) for i in gl.LstTLP]    # event in adminGUI
LstBtnUserSetShowQrCode = [Button(i, 6006) for i in gl.LstTLP]    # event in adminGUI
LstLblUserSetShowQrCode = [Label(i, 6106) for i in gl.LstTLP]    # event in adminGUI

@event(LstBtnHideModUserSettings, 'Pressed')
def LstBtnHideModUserSettingsEvent(button, state):
    gl.logEvent(button, state)
    setSystemMenu(button.Host, 'ModUserSettings', 'Hide')

def changeTheme(host):
    page = gl.systemMenu[host]['Page'].replace('Dark', '').replace('Light', '')
    setSystemMenu(host, page)
    for i in gl.systemMenu[host]['Mod']:
        mod = i.replace('Dark', '').replace('Light', '')
        setSystemMenu(host, mod, 'Show') 

@event(LstBtnSetTheme + LstBtnUserSetTheme, 'Pressed')
def LstBtnUserSetThemeEvent(button, state):
    gl.logEvent(button, state)
    gl.dctSettings['Interface'][button.Host.DeviceAlias]['Theme'] = \
        {'Dark':'Light', 'Light':'Dark'}[gl.dctSettings['Interface'][button.Host.DeviceAlias]['Theme']]
    for i in LstBtnSetTheme + LstBtnUserSetTheme:
        i.SetState({'Light':0, 'Dark':1}[gl.dctSettings['Interface'][i.Host.DeviceAlias]['Theme']])
    changeTheme(button.Host)
    gl.saveSettings()

#===============================================================================
#                   Offline Page
#===============================================================================
LstLblOffline1 = [Label(i, 10001) for i in gl.LstTLP]
LstLblOffline2 = [Label(i, 10002) for i in gl.LstTLP]
LstLblOffline3 = [Label(i, 10003) for i in gl.LstTLP]
LstLblOfflineQRCode1 = [Label(i, 10011) for i in gl.LstTLP]
LstLblOfflineQRCode2 = [Label(i, 10012) for i in gl.LstTLP]
LstLblOfflineQRCode3 = [Label(i, 10013) for i in gl.LstTLP]
LstLblOfflineQRCode4 = [Label(i, 10014) for i in gl.LstTLP]
LstLblVersion = [Label(i, 10009) for i in gl.LstTLP]
for i in LstLblVersion: i.SetText(gl.version)

#===============================================================================
#                   Initialize
#===============================================================================
def Initialize():
    for i in LstLblPageHomeHeader: i.SetText(gl.dctConfig['SystemName'])
    for i in LstBtnFastDial:
        if i.ID != 3004:
            i.SetText('   ' + gl.dctSettings['FastDial'][i.ID-3001])
    
    for i in LstBtnSetTheme + LstBtnUserSetTheme:
        i.SetState({'Light':0, 'Dark':1}\
            [gl.dctSettings['Interface'][i.Host.DeviceAlias]['Theme']])
    
    for i in LstBtnParticipantsSetReq:
        i.SetState(0) if i.ID == {'once':14411, 'poll':14412}\
            [gl.dctSettings['Participants']['ReqMode']] else i.SetState(1)
    for i in LstBtnParticipantsTimeLabel1:
        i.SetText(str(gl.dctSettings['Participants']['PollTime']))
    for i in LstBtnParticipantsFontSize:
        i.SetState(0) if i.ID == {'20':14460, '18':14458, '16':14456, '14':14454}\
            [gl.dctSettings['Participants']['FontSize']] else i.SetState(1)

Initialize()

gl.logEvent('*** gui ***')
