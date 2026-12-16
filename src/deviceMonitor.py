from extronlib.system import Wait

import globals as gl
from adminGUI import DctBtnShowModSettingsN, LstBtnShowModSettingsN
from adminGUI import LstBtnModSettingsLCD1_ConnStatus
from adminGUI import DctBtnModSettingsLCD1, LstBtnModSettingsLCD1
from adminGUI import LstLblModSettingsLCD1Volume, LstSldModSettingsLCD1Volume
from adminGUI import LstBtnModSettingsLCD2_ConnStatus
from adminGUI import DctBtnModSettingsLCD2, LstBtnModSettingsLCD2
from adminGUI import LstLblModSettingsLCD2Volume, LstSldModSettingsLCD2Volume

QUERY_DELAY = 1
QUERY_LIST = [('Input', None)]

def Initialize():
    gl.logEvent('*** deviceMonitor ***')
    gl.portMonitor1.Connect()
    if gl.portMonitor2: gl.portMonitor2.Connect()

#===============================================================================
#                   Monitor1
#===============================================================================
queryIndex1 = 0

def Query1():
    global queryIndex1
    command, qualifier = QUERY_LIST[queryIndex1]
    gl.portMonitor1.Update(command, qualifier)
    queryIndex1 += 1
    if queryIndex1 >= len(QUERY_LIST):
        queryIndex1 = 0
    pollingWait1.Restart()

pollingWait1 = Wait(QUERY_DELAY, Query1)
pollingWait1.Cancel()

def ConnectionStatus1(command, value, qualifier):
    gl.logEvent('portMonitor1', command, value, qualifier)
    GveId = gl.dctConfig['Monitor1']['GveId']
    gl.GVEServer.SendStatus(GveId, 'Connection', value)
    
    for i in LstBtnModSettingsLCD1_ConnStatus:
        i.SetState(1) if value == 'Connected' else i.SetState(0)
        i.SetText(value)
    
    for i in LstBtnShowModSettingsN:
        if DctBtnShowModSettingsN[i.ID]['Mod'] == 'ModSettingsLCD1':
            i.SetState(2) if value == 'Connected' else i.SetState(4)

def Status1(command, value, qualifier):
    gl.logEvent('portMonitor1', command, value, qualifier)
    for i in LstBtnModSettingsLCD1:
        if DctBtnModSettingsLCD1[i.ID][0] == command:
            if DctBtnModSettingsLCD1[i.ID][2] == qualifier:
                i.SetState(1) if DctBtnModSettingsLCD1[i.ID][1] == value else i.SetState(0)
    if command == 'Power':
        GveId = gl.dctConfig['Monitor1']['GveId']
        gl.GVEServer.SendStatus(GveId, 'Power', value)
        if value == 'Off':
            pollingWait1.Cancel()
        else:
            pollingWait1.Restart()

def VolumeStatus1(command, value, qualifier):
    gl.logEvent('portMonitor1', command, value, qualifier)
    for i in LstSldModSettingsLCD1Volume: i.SetFill(value)
    for i in LstLblModSettingsLCD1Volume: i.SetText('{}'.format(value))

def Log1(command, value, qualifier):
    if 'monitor1' in gl.dctLogLevel and gl.dctLogLevel['monitor1'] == 'on':
        gl.MessagingSystem.Send('portMonitor1 {}: {}'.format(command, value))

gl.portMonitor1.SubscribeStatus('ConnectionStatus', None, ConnectionStatus1)
gl.portMonitor1.SubscribeStatus('Power', None, Status1)
gl.portMonitor1.SubscribeStatus('Input', None, Status1)
gl.portMonitor1.SubscribeStatus('AspectRatio', None, Status1)
gl.portMonitor1.SubscribeStatus('OnScreenDisplay', None, Status1)
gl.portMonitor1.SubscribeStatus('ExecutiveMode', None, Status1)
gl.portMonitor1.SubscribeStatus('AudioMute', None, Status1)
gl.portMonitor1.SubscribeStatus('VideoMute', None, Status1)
gl.portMonitor1.SubscribeStatus('Volume', None, VolumeStatus1)
gl.portMonitor1.SubscribeStatus('Log', None, Log1)


#===============================================================================
#                   Monitor2
#===============================================================================
if gl.portMonitor2:
    
    queryIndex2 = 0
    
    def Query2():
        global queryIndex2
        command, qualifier = QUERY_LIST[queryIndex2]
        gl.portMonitor2.Update(command, qualifier)
        queryIndex2 += 1
        if queryIndex2 >= len(QUERY_LIST):
            queryIndex2 = 0
        pollingWait2.Restart()
    
    pollingWait2 = Wait(QUERY_DELAY, Query2)
    pollingWait2.Cancel()
    
    def ConnectionStatus2(command, value, qualifier):
        gl.logEvent('portMonitor2', command, value, qualifier)
        GveId = gl.dctConfig['Monitor2']['GveId']
        gl.GVEServer.SendStatus(GveId, 'Connection', value)
        
        for i in LstBtnModSettingsLCD2_ConnStatus:
            i.SetState(1) if value == 'Connected' else i.SetState(0)
            i.SetText(value)
        
        for i in LstBtnShowModSettingsN:
            if DctBtnShowModSettingsN[i.ID]['Mod'] == 'ModSettingsLCD2':
                i.SetState(2) if value == 'Connected' else i.SetState(4)
    
    def Status2(command, value, qualifier):
        gl.logEvent('portMonitor2', command, value, qualifier)
        for i in LstBtnModSettingsLCD2:
            if DctBtnModSettingsLCD2[i.ID][0] == command:
                if DctBtnModSettingsLCD2[i.ID][2] == qualifier:
                    i.SetState(1) if DctBtnModSettingsLCD2[i.ID][1] == value else i.SetState(0)
        if command == 'Power':
            GveId = gl.dctConfig['Monitor2']['GveId']
            gl.GVEServer.SendStatus(GveId, 'Power', value)
            if value == 'Off':
                pollingWait2.Cancel()
            else:
                pollingWait2.Restart()
    
    def VolumeStatus2(command, value, qualifier):
        gl.logEvent('portMonitor2', command, value, qualifier)
        for i in LstSldModSettingsLCD2Volume: i.SetFill(value)
        for i in LstLblModSettingsLCD2Volume: i.SetText('{}'.format(value))
    
    def Log2(command, value, qualifier):
        if 'monitor2' in gl.dctLogLevel and gl.dctLogLevel['monitor2'] == 'on':
            gl.MessagingSystem.Send('portMonitor2 {}: {}'.format(command, value))
    
    gl.portMonitor2.SubscribeStatus('ConnectionStatus', None, ConnectionStatus2)
    gl.portMonitor2.SubscribeStatus('Power', None, Status2)
    gl.portMonitor2.SubscribeStatus('Input', None, Status2)
    gl.portMonitor2.SubscribeStatus('AspectRatio', None, Status2)
    gl.portMonitor2.SubscribeStatus('OnScreenDisplay', None, Status2)
    gl.portMonitor2.SubscribeStatus('ExecutiveMode', None, Status2)
    gl.portMonitor2.SubscribeStatus('AudioMute', None, Status2)
    gl.portMonitor2.SubscribeStatus('VideoMute', None, Status2)
    gl.portMonitor2.SubscribeStatus('Volume', None, VolumeStatus2)
    gl.portMonitor2.SubscribeStatus('Log', None, Log2)


Initialize()