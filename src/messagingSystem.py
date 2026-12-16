from extronlib.ui import Button, Knob, Label, Level, Slider
from extronlib.system import Clock, MESet, Timer, Wait, GetSystemUpTime, RestartSystem
from extronlib.system import File

from json import loads, dumps
from copy import deepcopy
import re

import globals as gl
from Messaging import messaging

MessagingSystem = messaging()
gl.MessagingSystem = MessagingSystem

def SendConfig(match):
    controllerConfig = {
        "IP Address" : gl.Processor.IPAddress,
        "MAC Address" : gl.Processor.MACAddress,
        "Model Name" : gl.Processor.ModelName,
        "Part Number" : gl.Processor.PartNumber,
        "Serial Number" : gl.Processor.SerialNumber,
        "Firmware Version" : gl.Processor.FirmwareVersion,
        "User Usage" : MessagingSystem.sec2time(gl.Processor.UserUsage),
    }
    controllerConfig.update(gl.Processor.SystemSettings)
    config = dumps({"Controller": controllerConfig,
                    "System Config": gl.dctConfig,
                    "System Settings": gl.dctSettings
                    
    }, sort_keys=True, indent=2, default = lambda o: '{}'.format(type(o).__qualname__))
    MessagingSystem.Send('\r\n*** System configuration ***\r\n{}'.format(config), marktime=False)

def SendStatus(match):
    systemStatus = {}
    systemStatus['System up time'] = MessagingSystem.sec2time(GetSystemUpTime())
    
    systemStatus['Codec'] = {}
    systemStatus['Codec']['ConnectionStatus'] = gl.portCodec.ReadStatus('ConnectionStatus')
    systemStatus['Codec']['CallStatus'] = gl.portCodec.ReadStatus('CallStatus')
    systemStatus['Codec']['CallTypeStatus'] = gl.portCodec.ReadStatus('CallTypeStatus')
    systemStatus['Codec']['ConferenceStatus'] = gl.portCodec.ReadStatus('ConferenceStatus')
    systemStatus['Codec']['ConferenceTypeStatus'] = gl.portCodec.ReadStatus('ConferenceTypeStatus')
    systemStatus['Codec']['SpeakerVolume'] = gl.portCodec.ReadStatus('SpeakerVolume')
    systemStatus['Codec']['MicMute'] = gl.portCodec.ReadStatus('MicMute')
    systemStatus['Codec']['Presentation'] = gl.portCodec.ReadStatus('Presentation')
    systemStatus['Codec']['RemotePresentation'] = gl.portCodec.ReadStatus('RemotePresentation')
    systemStatus['Codec']['SIPStatus'] = gl.portCodec.ReadStatus('SIPStatus')
    systemStatus['Codec']['Presentation'] = gl.portCodec.ReadStatus('Presentation')
    systemStatus['Codec']['RemotePresentation'] = gl.portCodec.ReadStatus('RemotePresentation')
    systemStatus['Codec']['SessionId'] = gl.portCodec.SessionId
    systemStatus['Codec']['acCSRFToken'] = gl.portCodec.acCSRFToken
    systemStatus['Codec']['Model'] = gl.portCodec.Model
    
    systemStatus['Matrix'] = {}
    systemStatus['Matrix']['ConnectionStatus'] = gl.portMatrix.ReadStatus('ConnectionStatus')
    systemStatus['Matrix']['Input'] = gl.portMatrix.ReadStatus('Input', {'Type': 'Audio/Video'})
    systemStatus['Matrix']['Temperature'] = gl.temperatureMatrix
    
    systemStatus['DSP'] = {}
    systemStatus['DSP']['ConnectionStatus'] = gl.portDSP.ReadStatus('ConnectionStatus')
    
    systemStatus['Monitor1'] = {}
    systemStatus['Monitor1']['ConnectionStatus'] = gl.portMonitor1.ReadStatus('ConnectionStatus')
    systemStatus['Monitor1']['Power'] = gl.portMonitor1.ReadStatus('Power')
    systemStatus['Monitor1']['Input'] = gl.portMonitor1.ReadStatus('Input')
    
    if gl.portMonitor2:
        systemStatus['Monitor2'] = {}
        systemStatus['Monitor2']['ConnectionStatus'] = gl.portMonitor2.ReadStatus('ConnectionStatus')
        systemStatus['Monitor2']['Power'] = gl.portMonitor2.ReadStatus('Power')
        systemStatus['Monitor2']['Input'] = gl.portMonitor2.ReadStatus('Input')
    
    systemStatus['Switcher1'] = {}
    systemStatus['Switcher1']['ConnectionStatus'] = gl.portSwitcher1.ReadStatus('ConnectionStatus')
    systemStatus['Switcher1']['Input'] = gl.portSwitcher1.ReadStatus('Input')
    
    if gl.portSwitcher2:
        systemStatus['Switcher2'] = {}
        systemStatus['Switcher2']['ConnectionStatus'] = gl.portSwitcher2.ReadStatus('ConnectionStatus')
        systemStatus['Switcher2']['Input'] = gl.portSwitcher2.ReadStatus('Input')
    
    systemStatus['MicGate'] = {}
    systemStatus['MicGate']['ConnectionStatus'] = gl.portMicGateState
    
    systemStatus['QRCode'] = {}
    systemStatus['QRCode']['ConnectionStatus'] = gl.portQR.ReadStatus('ConnectionStatus')
    systemStatus['QRCode']['deviceID'] = gl.deviceId
    systemStatus['QRCode']['timestamp'] = gl.timestamp
    
    systemStatus['systemState'] = gl.systemState
    systemStatus['systemMenu'] = '{}'.format(gl.systemMenu)
    systemStatus['autoInput'] = gl.autoInput
    systemStatus['vcsContentNumber'] = gl.vcsContentNumber
    systemStatus['presSourceNumber'] = gl.presSourceNumber
    systemStatus['dctLogLevel'] = gl.dctLogLevel
    systemStatus['JazzToken'] = gl.portJazzParticipants.ReadStatus('RequestToken')
    systemStatus['dctFlexContentBtns'] = gl.dctFlexContentBtns
    
    systemStatus['TLP_1'] = {}
    systemStatus['TLP_1']['ConnectionStatus'] = gl.tlp_1State
    
    if gl.TLP_2:
        systemStatus['TLP_2'] = {}
        systemStatus['TLP_2']['ConnectionStatus'] = gl.tlp_2State
    
    systemStatus = dumps(systemStatus, sort_keys=True, indent=2, default = lambda o: '{}'.format(type(o).__qualname__))
    MessagingSystem.Send('\r\n*** System status ***\r\n{}'.format(systemStatus), marktime=False)

def ComposeStatus():
    callStatus = 'idle'
    if gl.portCodec.ReadStatus('ConferenceTypeStatus') != 'No call':
        callStatus = 'inCall'
    systemStatus = {
        "codec": {
            "ConnectionStatus": gl.portCodec.ReadStatus('ConnectionStatus'),
            "CallStatus": callStatus,
            "MicrophoneMute": gl.micMute,
            "CameraMute": gl.camMute,
        },
        "audio": {
            "Volume": 50,
        },
        "qrCode": {
            "deviceId": gl.deviceId,
        },
    }
    return systemStatus

gl.ComposeStatus = ComposeStatus

def ControllerReboot(match):
    MessagingSystem.Send('Control Processor now rebooting\r\rReconnect again')
    gl.Processor.Reboot()

def ProgramRestart(match):
    MessagingSystem.Send('Program now restarting\r\rReconnect again')
    RestartSystem()

def CodecReconnect(match):
    gl.portCodec.Disconnect()

def LogLevel(match):
    device = match.group(1).lower()
    level = match.group(2)
    gl.dctLogLevel[device] = level
    MessagingSystem.Send('Log {} {}'.format(device, level))

def logEvent(*args):
    txt = ''
    for i in args:
        if isinstance(i, (Button, Slider, Label, Level)):
            txt += '{}({}) {} '.format(i.Name, i.ID, i.Host)
        else:
            txt += '{} '.format(i)
    print(txt)
    MessagingSystem.Send(txt)
    MessagingSystem.ToFile(txt)

gl.logEvent = logEvent

def PinSet(match):
    gl.dctConfig['SettingsPin'] = match.group(1)
    gl.saveConfig()
    MessagingSystem.Send('PIN set successfully')

def DeviceSet(match):
    device = match.group(1)
    try:
        port = gl.dctDevices[device]
        command = match.group(2)
        value = loads(match.group(3))
        qualifier = loads(match.group(4))
        MessagingSystem.Send('{} Set command: {}, value: {}, qualifier: {}'.format(device, command, value, qualifier))
        port.Set(command, value, qualifier)
    except Exception as e:
        MessagingSystem.Send('DeviceSet Error: {}'.format(e))

def DeviceUpdate(match):
    device = match.group(1)
    try:
        port = gl.dctDevices[device]
        command = match.group(2)
        qualifier = loads(match.group(3))
        MessagingSystem.Send('{} Update command: {}, qualifier: {}'.format(device, command, qualifier))
        port.Update(command, qualifier)
    except Exception as e:
        MessagingSystem.Send('DeviceUpdate Error: {}'.format(e))

def DeviceSend(match):
    device = match.group(1)
    try:
        port = gl.dctDevices[device]
        string = match.group(2)
        MessagingSystem.Send('{} Send string: {}'.format(device, string))
        port.Send(string + '\r')
    except Exception as e:
        MessagingSystem.Send('DeviceSend Error: {}'.format(e))

def DeviceNewStatus(match):
    device = match.group(1)
    try:
        port = gl.dctDevices[device]
        command = match.group(2)
        value = loads(match.group(3))
        qualifier = loads(match.group(4))
        MessagingSystem.Send('{} NewStatus command: {}, value: {}, qualifier: {}'.format(device, command, value, qualifier))
        port.NewStatus(command, value, qualifier)
    except Exception as e:
        MessagingSystem.Send('DeviceNewStatus Error: {}'.format(e))

def DeviceWriteStatus(match):
    device = match.group(1)
    try:
        port = gl.dctDevices[device]
        command = match.group(2)
        value = loads(match.group(3))
        qualifier = loads(match.group(4))
        MessagingSystem.Send('{} WriteStatus command: {}, value: {}, qualifier: {}'.format(device, command, value, qualifier))
        port.WriteStatus(command, value, qualifier)
    except Exception as e:
        MessagingSystem.Send('DeviceWriteStatus Error: {}'.format(e))

def OCSEmul(match):
    from gui import OccupancySensorChanged
    value = match.group(1).capitalize()
    MessagingSystem.Send('OccupancySensorChanged: {}'.format(value))
    OccupancySensorChanged(None, value)

def ConfGet(match):
    try:
        keys = [i.group(1) for i in re.finditer('\[(.*?)\]', match.group(1))]
        value = gl.dctConfig
        for i in keys:
            value = value[loads(i)]
        path = ''
        for i in keys: path += '[{}]'.format(i)
        MessagingSystem.Send('gl.dctConfig{} = {}'.format(path, value))
    except Exception as e:
        MessagingSystem.Send('ConfGet Error: {}'.format(e))

def ConfSet(match):
    try:
        keys = [i.group(1) for i in re.finditer('\[(.*?)\]', match.group(1))]
        value = gl.dctConfig
        if len(keys) > 0:
            for i in range(len(keys)):
                if i < len(keys)-1:
                    value = value[loads(keys[i])]
            value[loads(keys[len(keys)-1])] = loads(match.group(2))
            gl.saveConfig()
            path = ''
            for i in keys: path += '[{}]'.format(i)
            MessagingSystem.Send('gl.dctConfig{} = {}'.format(path, match.group(2)))
        else:
            gl.dctConfig = loads(match.group(2))
            gl.saveConfig()
            MessagingSystem.Send('gl.dctConfig = {}'.format(match.group(2)))
    except Exception as e:
        MessagingSystem.Send('Config Set Error: {}'.format(e))

def ConfReset(match):
    gl.resetConfig()

def ConfRefresh(match):
    gl.refreshConfig()

def SettGet(match):
    try:
        keys = [i.group(1) for i in re.finditer('\[(.*?)\]', match.group(1))]
        value = gl.dctSettings
        for i in keys:
            value = value[loads(i)]
        path = ''
        for i in keys: path += '[{}]'.format(i)
        MessagingSystem.Send('gl.dctSettings{} = {}'.format(path, value))
    except Exception as e:
        MessagingSystem.Send('SettingsGet Error: {}'.format(e))

def SettSet(match):
    try:
        keys = [i.group(1) for i in re.finditer('\[(.*?)\]', match.group(1))]
        value = gl.dctSettings
        if len(keys) > 0:
            for i in range(len(keys)):
                if i < len(keys)-1:
                    value = value[loads(keys[i])]
            value[loads(keys[len(keys)-1])] = loads(match.group(2))
            gl.saveSettings()
            path = ''
            for i in keys: path += '[{}]'.format(i)
            MessagingSystem.Send('gl.dctSettings{} = {}'.format(path, match.group(2)))
        else:
            gl.dctSettings = loads(match.group(2))
            gl.saveSettings()
            MessagingSystem.Send('gl.dctSettings = {}'.format(match.group(2)))
    except Exception as e:
        MessagingSystem.Send('SettingsSet Error: {}'.format(e))

def SettReset(match):
    gl.resetSettings()

def SettRefresh(match):
    gl.refreshSettings()

def GetReqToken(match=None):
    msg = ''
    try:
        with File('token.txt', 'r') as f:
            gl.token = f.readline()
        msg = 'ReqToken: {}...{}'.format(gl.token[:3], gl.token[-3:])
    except Exception as e:
        msg = 'File "token.txt" failed to read: {}'.format(e)
        gl.token = None
    logEvent(msg)

def GetJazzToken(match=None):
    gl.portJazzParticipants.Set('RequestToken', gl.token)
    MessagingSystem.Send('GetJazzToken')

def ReadReqToken(match=None):
    if gl.token:
        MessagingSystem.Send('Token: {}...{}'.format(gl.token[:12], gl.token[-12:]))
    else:
        MessagingSystem.Send('Token: None')

def GetParticipants(match):
    num = match.group(1)
    if num[:3] == '877':
        gl.portParticipants.Update('Participants', {'Number':num[1:]})
    else:
        gl.portJazzParticipants.Update('Participants', {'Number':num})
    MessagingSystem.Send('GetParticipants')

def PingJazz(match=None):
    gl.portJazzParticipants.Update('Ping')
    MessagingSystem.Send('PingJazz')

def GateConfig(match):
    gl.portMicGate.Send('\x01' + 'system config' + '\x02' + 'start' + '\x03')
    MessagingSystem.Send('GateConfig request')

def GateStatus(match):
    gl.portMicGate.Send('\x01' + 'system status' + '\x02' + 'start' + '\x03')
    MessagingSystem.Send('GateStatus request')

def GateRestart(match):
    gl.portMicGate.Send('\x01' + 'program restart' + '\x02' + 'start' + '\x03')
    MessagingSystem.Send('GateRestart request')

def GateReboot(match):
    gl.portMicGate.Send('\x01' + 'controller reboot' + '\x02' + 'start' + '\x03')
    MessagingSystem.Send('GateReboot request')

def GateVersion(match):
    gl.portMicGate.Send('\x01' + 'version' + '\x02' + 'start' + '\x03')
    MessagingSystem.Send('GateVersion request')

def GateAuto(match):
    gl.portMicGate.Send('\x01' + 'auto' + '\x02' + '{}'.format(match.group(1)) + '\x03')
    MessagingSystem.Send('GateAuto {}'.format(match.group(1)))

def GateLog(match):
    gl.portMicGate.Send('\x01' + 'log' + '\x02' + '{}'.format(match.group(1)) + '\x03')
    MessagingSystem.Send('GateLog {}'.format(match.group(1)))

def GateDT(match):
    gl.portMicGate.Send('\x01' + 'debounce time' + '\x02' + '{}'.format(match.group(1)) + '\x03')
    MessagingSystem.Send('GateDT {}'.format(match.group(1)))

def ShureConnect(match):
    port = {'1': '192.168.254.11', '2': '192.168.254.11'}[match.group(1)]
    command = {'connect': 'Connect', 'disconnect': 'Disconnect'}[match.group(2)]
    gl.portMicGate.Send('\x01' + port + '\x02' + command + '\x03')
    MessagingSystem.Send('portMicGate {}: Command: {}'.format(port, command))

def ShowHidePages(match):
    from gui import setSystemMenu
    host = {'1':gl.TLP_1, '2':gl.TLP_2}[match.group(1)]
    action = match.group(2)
    page = match.group(3)
    setSystemMenu(host, page, action)

def ShowHidePagesNum(match):
    host = {'1':gl.TLP_1, '2':gl.TLP_2}[match.group(1)]
    action = match.group(2)
    page = int(match.group(3))
    if action == 'ShowPage': host.ShowPage(page)
    if action == 'ShowPopup': host.ShowPopup(page)
    if action == 'HidePopup': host.HidePopup(page)

def PingAddress(match):
    address = match.group(1)
    MessagingSystem.Send('Try to ping: {}'.format(address))
    try:
        s, f, t = Ping(address, 1)
        txt = 'success: {0}, failure: {1}, time: {2}'.format(s, f, t)
    except Exception as err:
        txt = err
    MessagingSystem.Send('Ping result: {}'.format(txt))


MessagingSystem.AddMatchString(re.compile('(system config)|(^sc)'), SendConfig)
MessagingSystem.AddMatchString(re.compile('(system (status|state))|(^ss)'), SendStatus)
MessagingSystem.AddMatchString(re.compile('[Cc]ontroller reboot'), ControllerReboot)
MessagingSystem.AddMatchString(re.compile('[Pp]rogram restart'), ProgramRestart)
MessagingSystem.AddMatchString(re.compile('[Cc]odec reconnect'), CodecReconnect)
MessagingSystem.AddMatchString(re.compile('log ([Cc]odec) (0|1|2|3|on|off)'), LogLevel)
MessagingSystem.AddMatchString(re.compile('log ([Mm]atrix) (on|off)'), LogLevel)
MessagingSystem.AddMatchString(re.compile('log ([Mm]onitor[12]) (on|off)'), LogLevel)
MessagingSystem.AddMatchString(re.compile('log ([Ss]witcher[12]) (on|off)'), LogLevel)
MessagingSystem.AddMatchString(re.compile('log (vcs) (on|off|write)'), LogLevel)
MessagingSystem.AddMatchString(re.compile('log (jazz) (on|off|write)'), LogLevel)
MessagingSystem.AddMatchString(re.compile('log ([Qq][Rr][Cc]ode) (on|off)'), LogLevel)
MessagingSystem.AddMatchString(re.compile('log ([Gg][Vv][Ee]) (on|off)'), LogLevel)
MessagingSystem.AddMatchString(re.compile('log ([Dd][Ss][Pp]) (on|off)'), LogLevel)
MessagingSystem.AddMatchString(re.compile('log ([Ss]hure) (on|off)'), LogLevel)
MessagingSystem.AddMatchString(re.compile('PIN set (\d{1,8})'), PinSet)
MessagingSystem.AddMatchString(re.compile('(Codec|Matrix|DSP|Monitor[12]|Switcher[12]) set ([\w\d]+)~([" \w\d]+)~(\{[":, \w\d]*\})'), DeviceSet)
MessagingSystem.AddMatchString(re.compile('(Codec|Matrix|DSP|Monitor[12]|Switcher[12]) update ([\w\d]+)~(\{[":, \w\d]*\})'), DeviceUpdate)
MessagingSystem.AddMatchString(re.compile('(Codec|Matrix|DSP|Monitor[12]|Switcher[12]) send (.+)'), DeviceSend)
MessagingSystem.AddMatchString(re.compile('(Codec|Matrix|DSP|Monitor[12]|Switcher[12]) newstatus ([\w\d]+)~([" \w\d]+)~(\{[":, \w\d]*\})'), DeviceNewStatus)
MessagingSystem.AddMatchString(re.compile('(Codec|Matrix|DSP|Monitor[12]|Switcher[12]) writestatus ([\w\d]+)~([" \w\d]+)~(\{[":, \w\d]*\})'), DeviceWriteStatus)
MessagingSystem.AddMatchString(re.compile('OCS emulate (on|off)'), OCSEmul)
MessagingSystem.AddMatchString(re.compile('config get(.*)'), ConfGet)
MessagingSystem.AddMatchString(re.compile('config set(.*)~(.*)'), ConfSet)
MessagingSystem.AddMatchString(re.compile('config reset'), ConfReset)
MessagingSystem.AddMatchString(re.compile('config refresh'), ConfRefresh)
MessagingSystem.AddMatchString(re.compile('settings get(.*)'), SettGet)
MessagingSystem.AddMatchString(re.compile('settings set(.*)~(.*)'), SettSet)
MessagingSystem.AddMatchString(re.compile('settings reset'), SettReset)
MessagingSystem.AddMatchString(re.compile('settings refresh'), SettRefresh)
MessagingSystem.AddMatchString(re.compile('get req token'), GetReqToken)
MessagingSystem.AddMatchString(re.compile('read req token'), ReadReqToken)
MessagingSystem.AddMatchString(re.compile('get jazz token'), GetJazzToken)
MessagingSystem.AddMatchString(re.compile('get part (\d{9})'), GetParticipants)
MessagingSystem.AddMatchString(re.compile('ping jazz'), PingJazz)
MessagingSystem.AddMatchString(re.compile('shure(1|2) (connect|disconnect)'), ShureConnect)
MessagingSystem.AddMatchString(re.compile('(gate config)|(^gc)'), GateConfig)
MessagingSystem.AddMatchString(re.compile('(gate status)|(^gs)'), GateStatus)
MessagingSystem.AddMatchString(re.compile('gate restart'), GateRestart)
MessagingSystem.AddMatchString(re.compile('gate reboot'), GateReboot)
MessagingSystem.AddMatchString(re.compile('gate version'), GateVersion)
MessagingSystem.AddMatchString(re.compile('gate auto (on|off)'), GateAuto)
MessagingSystem.AddMatchString(re.compile('gate log (on|off|0|1|2)'), GateLog)
MessagingSystem.AddMatchString(re.compile('gate dt (\d.\d)'), GateDT)
MessagingSystem.AddMatchString(re.compile('[Tt]lp(1|2) (Show|Hide) (.+)'), ShowHidePages)
MessagingSystem.AddMatchString(re.compile('[Tt]lp(1|2) (ShowPage|ShowPopup|HidePopup) (\d{1,5})'), ShowHidePagesNum)
MessagingSystem.AddMatchString(re.compile('ping (.*)'), PingAddress)

MessagingHelp = ['    Control system commands:',
                 'system config -- System config',
                 'system status -- System status',
                 'controller reboot -- reboot contoller',
                 'program restart -- Stops the main script running on the primary controller only, then starts it again',
                 'log codec (0|1|2|3) -- response from Codec, 0 - off, 1 - errors only, 2 - responses except CallStatus, 3 - all responses',
                 'log matrix (on|off) -- receive from Matrix',
                 'log monitor(1|2) (on|off) -- receive from Monitor1 or 2',
                 'log switcher(1|2) (on|off) -- receive from Switcher1 or 2',
                 'log vcs (on|off|write) -- events from VcsParticipants',
                 'log jazz (on|off|write) -- events from JazzParticipants',
                 'log qrcode (on|off) -- events from QRCode',
                 'log gve (on|off) -- events from GVE client',
                 'get req token -- read token from file',
                 'get jazz token -- obtain token from Jazz server', 
                 'get part (877009998|876071715) -- request to server',
                 'config get -- full config',
                 'config get ["Codec"] -- items from config',
                 'config set ~{"Codec": "IPAddress": "10.96.192.2", ...} -- set the whole config',
                 'config set ["Codec"]["IPAddress"]~"10.96.192.2" -- set items in config',
                 'config reset -- save config from code (dctDefConfig) to inner ftp',
                 'config refresh -- get config from inner ftp and put it to work config (dctConfig)',
                 'PIN set 0000 -- set PIN-code for admin menu (1...8 digits)',
                 ' '
                 ]
MessagingSystem.AddHelpString(MessagingHelp)
MessagingSystem.EnableMsg()
MessagingSystem.EnableLog()
logEvent('MessagingSystem {} loaded'.format(MessagingSystem.ModuleVersion()))
