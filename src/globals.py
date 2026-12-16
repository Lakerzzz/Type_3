version = 'v260314-P14'
#===============================================================================
#                              Devices
#===============================================================================
Processor = None

TLP_1 = None
TLP_2 = None
LstTLP = None

portCodec = None
portMatrix = None
portSwitcher1 = None
portSwitcher2 = None
portMonitor1 = None
portMonitor2 = None
portBoseYamahaTv = None
portOCS100 = None
portMicGate = None
portParticipants = None
portJazzParticipants = None
portQR = None
GVEServer = None
MessagingSystem = None
#===============================================================================
#                              Variables
#===============================================================================
systemMenu = {} # current Page and Popups for each Control Panel
systemState = 'PowerOff'    # 'PowerOff'|'Presentation'|'Dialing'|'Vcs'
presSourceNumber = '3'
autoInput = '3'
phoneNumber = ''
vcsContentNumber = '0'
lastCamPreset = '1'
secondDialerNumber = ''    #DTMF dialer feedback
micMute = 'On'
shureMute = 'On'
camMute = 'On'
vcsRecord = 'Off'
deviceId = None
timestamp = None
token = ''

participantsPollState = 'Stop'
participantsPage = 0
participantsService = 'vcs'    #'vcs'|'jazz'
participantsNumber = ''

temperatureMatrix = 20

tlp_1State = 'Unknown'
tlp_2State = 'Unknown'
portMicGateState = 'Unknown'
dctConfig = {}
dctSettings = {}
dctDevices = {}
dctLogLevel = {}

autoprotocol = False
isModVcsLayoutsShown = False
dctFlexContentBtns = {} # buttons 8003...8006

vcsLayoutModeList = []
vcsLayoutCurMode = None
#===============================================================================
#                                Functions
#===============================================================================
def minutesToString(value):
    if isinstance(value, int) and 0 <= value <= 1439: 
        h, m = divmod(value, 60)
        timeString = '{:02d}:{:02d}:00'.format(h, m)
    else:
        print('Wrong time value')
        timeString = '23:00:00'
    return timeString

def saveConfig(*args,**kwargs):
    pass

def saveSettings(*args,**kwargs):
    pass

def logEvent(*args,**kwargs):
    pass

def ComposeStatus(*args,**kwargs):
    pass

def deviceSettings(*args,**kwargs):
    pass

def UpdateVcsLayouts(*args,**kwargs):
    pass
