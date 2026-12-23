from extronlib import event, Version
from extronlib.device import eBUSDevice, ProcessorDevice, UIDevice
from extronlib.interface import (CircuitBreakerInterface, ContactInterface,
    DigitalInputInterface, DigitalIOInterface, EthernetClientInterface,
    EthernetServerInterfaceEx, FlexIOInterface, IRInterface, PoEInterface,
    RelayInterface, SerialInterface, SWACReceptacleInterface, SWPowerInterface,
    VolumeInterface)
from extronlib.ui import Button, Knob, Label, Level, Slider
from extronlib.system import Clock, MESet, Timer, Wait
from copy import deepcopy

import globals as gl

from ConnectionHandler import GetConnectionHandler
from persistent	import persistent
from gve_interface_SR import gveClient

import hwei_vtc_HTTP_API as Codec
#import hwei_vtc_CloudLink_Box_310_610_v1_1_0_0qwe as Codec
import lg_display_xxUL3E_v1_2_0_0 as Monitor
import extr_Scaler_IN806_IN1808_Series_v1_1_6_0b as Matrix
import extr_switcher_DTP_T_USW_Series_v1_0_5_0 as Switcher
#import extr_scaler_IN1606_IN1608_Series_v1_7_0_0 as Matrix
#import extr_switcher_DTP_T_SW4_HD_4K as Switcher
import extr_dsp_DMP_64_Plus_Series_v1_0_5_0 as DSP
import shur_dsp_MXA_Series_Gate as Shure
from participants import HTTPClass as PSPMod
from jazzParticipants import HTTPClass as JazzPSPMod
import my_webSocket as WebSocket

gl.Processor = ProcessorDevice('ProcessorAlias')

gl.TLP_1 = UIDevice('TLP_1')

try:
    gl.TLP_2 = UIDevice('TLP_2')
except:
    pass

if gl.TLP_2:
    gl.LstTLP = [gl.TLP_1, gl.TLP_2]
else:
    gl.LstTLP = [gl.TLP_1]

for i in gl.LstTLP:
    gl.systemMenu[i] = {}
    gl.systemMenu[i]['Page'] = 'PageStart'
    gl.systemMenu[i]['Mod'] = []

#===============================================================================
#                                Config
#===============================================================================
dctDefConfig = {}

dctDefConfig['SystemName'] = 'Type 3 C'

dctDefConfig['Codec'] = {}
dctDefConfig['Codec']['IPAddress'] = '192.168.1.8'
dctDefConfig['Codec']['IPPort'] = 1880
dctDefConfig['Codec']['Username'] = 'api'
dctDefConfig['Codec']['Password'] = 'Terminal()258'
dctDefConfig['Codec']['Model'] = 'Box310'
dctDefConfig['Codec']['GveId'] = 'CODEC'

dctDefConfig['Matrix'] = {}
dctDefConfig['Matrix']['IPAddress'] = '192.168.1.2'
dctDefConfig['Matrix']['IPPort'] = 22023
dctDefConfig['Matrix']['Username'] = 'admin'
dctDefConfig['Matrix']['Password'] = '12345'
dctDefConfig['Matrix']['Model'] = 'IN1808 IPCP SA'
dctDefConfig['Matrix']['GveId'] = 'MATRIX'

dctDefConfig['DSP'] = {}
dctDefConfig['DSP']['IPAddress'] = '192.168.1.3'
dctDefConfig['DSP']['IPPort'] = 22023
dctDefConfig['DSP']['Username'] = 'admin'
dctDefConfig['DSP']['Password'] = '12345'
dctDefConfig['DSP']['Model'] = 'DMP 64 Plus C AT'
dctDefConfig['DSP']['GveId'] = 'DSP'

dctDefConfig['Switcher1'] = {}
dctDefConfig['Switcher1']['IPAddress'] = dctDefConfig['Matrix']['IPAddress']
dctDefConfig['Switcher1']['IPPort'] = 2002
dctDefConfig['Switcher1']['Model'] = 'DTP T USW 233'
dctDefConfig['Switcher1']['GveId'] = 'SW'

dctDefConfig['Switcher2'] = {}
dctDefConfig['Switcher2']['IPAddress'] = ''
dctDefConfig['Switcher2']['IPPort'] = 2002
dctDefConfig['Switcher2']['Model'] = 'DTP T USW 233'
dctDefConfig['Switcher2']['GveId'] = 'SW2'

dctDefConfig['Monitor1'] = {}
dctDefConfig['Monitor1']['Port'] = 'COM2'
dctDefConfig['Monitor1']['Model'] = '65UL3E'
dctDefConfig['Monitor1']['GveId'] = 'SCREEN'

dctDefConfig['Monitor2'] = {}
dctDefConfig['Monitor2']['Port'] = 'COM3'
dctDefConfig['Monitor2']['Model'] = '65UL3E'
dctDefConfig['Monitor2']['GveId'] = 'SCREEN2'

dctDefConfig['MicGate'] = {}
dctDefConfig['MicGate']['Port'] = 'COM1'

dctDefConfig['BoseYamahaTv'] = {}
dctDefConfig['BoseYamahaTv']['Driver'] = 'BoseYamahaTv_v2.eir'
dctDefConfig['BoseYamahaTv']['Port'] = 'IRS1'
dctDefConfig['BoseYamahaTv']['Model'] = 'YAS109' # BOSE300|YAS107|YAS108|YAS109

dctDefConfig['OCS'] = {}
dctDefConfig['OCS']['Port'] = 'DIO1'
dctDefConfig['OCS']['GveId'] = 'OCS'

dctDefConfig['Participants'] = {}
dctDefConfig['Participants']['Hostname'] = 'noc.sigma.sbrf.ru'
dctDefConfig['Participants']['IPPort'] = 443
dctDefConfig['Participants']['Username'] = 'vcsuser'
dctDefConfig['Participants']['Password'] = '12345'

dctDefConfig['JazzParticipants'] = {}
dctDefConfig['JazzParticipants']['Hostname'] = 'jazz.sberbank.ru'
dctDefConfig['JazzParticipants']['IPPort'] = 443

dctDefConfig['QRCode'] = {}
dctDefConfig['QRCode']['Hostname'] = 'pvlsg-vks000006.sigma.sbrf.ru'
dctDefConfig['QRCode']['IPPort'] = 443
dctDefConfig['QRCode']['Username'] = gl.Processor.IPAddress
dctDefConfig['QRCode']['Password'] = gl.Processor.MACAddress
dctDefConfig['QRCode']['GveId'] = 'QRCode'

dctDefConfig['GVEServer'] = 'v-msm-12r2-03.sigma.sbrf.ru'                       # 'Omega': 'v-msm-16x-001.omega.sbrf.ru', 'Sigma': 'v-msm-12r2-03.sigma.sbrf.ru'

dctDefConfig['TLP_1'] = {}
dctDefConfig['TLP_1']['GveId'] = 'PANEL'

if gl.TLP_2:
    dctDefConfig['TLP_2'] = {}
    dctDefConfig['TLP_2']['GveId'] = 'PANEL2'

dctDefConfig['SettingsPin'] = '12345'

Config = persistent('Config')

def saveConfig():
    gl.logEvent('saveConfig')
    Config.value = deepcopy(gl.dctConfig)

gl.saveConfig = saveConfig

def resetConfig():
    gl.logEvent('resetConfig')
    Config.value = deepcopy(dctDefConfig)

gl.resetConfig = resetConfig

def refreshConfig():
    gl.logEvent('refreshConfig')
    if isinstance(Config.value, dict):
        gl.dctConfig = deepcopy(Config.value)

gl.refreshConfig = refreshConfig

if Config.value == None:
    resetConfig()

refreshConfig()

#===============================================================================
#                                Settings
#===============================================================================
dctDefSettings = {}

dctDefSettings['Codec'] = {}
dctDefSettings['Codec']['Volume'] = 15
dctDefSettings['Codec']['PromptTone'] = 1
dctDefSettings['Codec']['CallBandwidth'] = '1920k'

dctDefSettings['Matrix'] = {}
dctDefSettings['Matrix']['Set'] = [
    ('OutputMute', 'Off', {'Output':'HDMI Out'}),
    ('OutputMute', 'Off', {'Output':'Line Out 1'}),
    ('OutputMute', 'Off', {'Output':'Line Out 2'}),
    ('OutputMute', 'Off', {'Output':'Line Out 3'}),
    ('OutputMute', 'Off', {'Output':'Line Out 4'}),
    ('OutputMute', 'Off', {'Output':'Amp Out'}),
    ('AudioRouting', 'Off', {'Input':'LineIn3', 'Output':'LineOut1'}),
    ('AudioRouting', 'Off', {'Input':'LineIn4', 'Output':'LineOut2'}),
    ('GroupMicMute', 'Off', None),
    ('GroupProgramMute', 'Off', None),
    ('GroupOutputMute', 'Off', None),
    ('AudioFormat', 'LPCM-2Ch', {'Input':'4'}),
]

dctDefSettings['Switcher1'] = {}
dctDefSettings['Switcher1']['Set'] = [
    ('HDCP',           'Off',                     {'Input':'2'}),
    ('HDCP',           'Off',                     {'Input':'3'}),
    ('EDID',           'VGA 1920x1080 @ 60',      {'Input':'1'}),
    ('EDID',           'HDMI 2ch 1080p @ 60',     {'Input':'2'}),
    ('EDID',           'HDMI 2ch 1080p @ 60',     {'Input':'3'}),
    ('AutoSwitchMode', 'Highest Active Input',    None),
]

dctDefSettings['Switcher2'] = {}
dctDefSettings['Switcher2']['Set'] = [
    ('HDCP',           'Off',                     {'Input':'2'}),
    ('HDCP',           'Off',                     {'Input':'3'}),
    ('EDID',           'VGA 1920x1080 @ 60',      {'Input':'1'}),
    ('EDID',           'HDMI 2ch 1080p @ 60',     {'Input':'2'}),
    ('EDID',           'HDMI 2ch 1080p @ 60',     {'Input':'3'}),
    ('AutoSwitchMode', 'Highest Active Input',    None),
]

dctDefSettings['Participants'] = {}
dctDefSettings['Participants']['FontSize'] = '16'
dctDefSettings['Participants']['ReqMode'] = 'poll'
dctDefSettings['Participants']['PollTime'] = 5

dctDefSettings['CamMuteOnConnect'] = 'Off'
dctDefSettings['MicMuteOnConnect'] = 'On'

dctDefSettings['FastDial'] = ['','','','']
dctDefSettings['NightlyShutdown'] = [True, 1380]
dctDefSettings['MotionDetectorTimer'] = 60

dctDefSettings['SwitchMode'] = 'Auto'

dctDefSettings['Interface'] = {}
for i in gl.LstTLP:
    dctDefSettings['Interface'][i.DeviceAlias] = {}
    dctDefSettings['Interface'][i.DeviceAlias]['Theme'] = 'Light'
dctDefSettings['Interface']['showFastNumbers'] = False
dctDefSettings['Interface']['showRecentNumbers'] = False
dctDefSettings['Interface']['showQrCode'] = False
dctDefSettings['Interface']['showRecButton'] = False
dctDefSettings['Interface']['showExtendMenu'] = False
dctDefSettings['Interface']['showAutoprot'] = False
dctDefSettings['Interface']['showCalendar'] = False
dctDefSettings['Interface']['showPartButton'] = True
dctDefSettings['Interface']['Input2Button'] = {}
dctDefSettings['Interface']['Input2Button']['Show'] = False
dctDefSettings['Interface']['Input2Button']['Text'] = 'Вход 2'
dctDefSettings['Interface']['Input3Button'] = {}
dctDefSettings['Interface']['Input3Button']['Show'] = True
dctDefSettings['Interface']['Input3Button']['Text'] = 'Apple TV'
dctDefSettings['Interface']['Input4Button'] = {}
dctDefSettings['Interface']['Input4Button']['Show'] = True
dctDefSettings['Interface']['Input4Button']['Text'] = 'ТВ'
dctDefSettings['Interface']['Input5Button'] = {}
dctDefSettings['Interface']['Input5Button']['Show'] = False
dctDefSettings['Interface']['Input5Button']['Text'] = 'BYOM'
dctDefSettings['Interface']['Input6Button'] = {}
dctDefSettings['Interface']['Input6Button']['Show'] = False
dctDefSettings['Interface']['Input6Button']['Text'] = 'Вход 6'
dctDefSettings['Interface']['Input7Button'] = {}
dctDefSettings['Interface']['Input7Button']['Show'] = True
dctDefSettings['Interface']['Input7Button']['Text'] = 'Провод'
dctDefSettings['Interface']['Input8Button'] = {}
dctDefSettings['Interface']['Input8Button']['Show'] = True
dctDefSettings['Interface']['Input8Button']['Text'] = 'Провод'
dctDefSettings['Interface']['vipHelp'] = False

Settings = persistent('Settings')

def saveSettings():
    gl.logEvent('saveSettings')
    Settings.value = deepcopy(gl.dctSettings)

gl.saveSettings = saveSettings

def resetSettings():
    gl.logEvent('resetSettings')
    Settings.value = deepcopy(dctDefSettings)

gl.resetSettings = resetSettings

def refreshSettings():
    gl.logEvent('refreshSettings')
    if isinstance(Settings.value, dict):
        gl.dctSettings = deepcopy(Settings.value)

gl.refreshSettings = refreshSettings

if Settings.value == None:
    resetSettings()

refreshSettings()

def deviceSettings(device):
    lstSet = enumerate(gl.dctSettings[device]['Set'], start=1)
    def steps(step):
        delay = 0.3 * step[0]
        command = step[1][0]
        value = step[1][1]
        qualifier = step[1][2]
        @Wait(delay)
        def Step():
            gl.dctDevices[device].Set(command, value, qualifier)
            gl.logEvent('{}.Set'.format(device), command, value, qualifier)
    list(map(steps, lstSet))

gl.deviceSettings = deviceSettings

#===============================================================================
#                                Ports
#===============================================================================
gl.portCodec = Codec.HTTPClass(
    gl.dctConfig['Codec']['IPAddress'],
    gl.dctConfig['Codec']['IPPort'],
    gl.dctConfig['Codec']['Username'],
    gl.dctConfig['Codec']['Password'],
    Model = gl.dctConfig['Codec']['Model'],
    SSLVerifyMode = 'Off',
)
gl.portCodec.connectionCounter = 3
gl.dctDevices['Codec'] = gl.portCodec

gl.portMatrix = GetConnectionHandler(
    Matrix.SSHClass(
        Hostname = gl.dctConfig['Matrix']['IPAddress'],
        IPPort =   gl.dctConfig['Matrix']['IPPort'],
        Credentials = (
            gl.dctConfig['Matrix']['Username'],
            gl.dctConfig['Matrix']['Password'],
        ),
        Model = gl.dctConfig['Matrix']['Model'],
    ),
    keepAliveQuery = 'Temperature',
    pollFrequency = 5,
)
gl.dctDevices['Matrix'] = gl.portMatrix

gl.portDSP = GetConnectionHandler(
    DSP.SSHClass(
        Hostname = gl.dctConfig['DSP']['IPAddress'],
        IPPort =   gl.dctConfig['DSP']['IPPort'],
        Credentials = (
            gl.dctConfig['DSP']['Username'],
            gl.dctConfig['DSP']['Password'],
        ),
        Model = gl.dctConfig['DSP']['Model'],
    ),
    keepAliveQuery = 'PartNumber',
    pollFrequency = 5,
)
gl.dctDevices['DSP'] = gl.portDSP

gl.portBoseYamahaTv = IRInterface(
    Host = gl.Processor,
    Port = gl.dctConfig['BoseYamahaTv']['Port'],
    File = gl.dctConfig['BoseYamahaTv']['Driver'],
)

gl.portSwitcher1 = GetConnectionHandler(
    Switcher.SerialOverEthernetClass(
        Hostname = gl.dctConfig['Switcher1']['IPAddress'],
        IPPort =   gl.dctConfig['Switcher1']['IPPort'],
        Model =    gl.dctConfig['Switcher1']['Model'],
    ),
    keepAliveQuery = 'ExecutiveMode',
    pollFrequency=10,
)
gl.dctDevices['Switcher1'] = gl.portSwitcher1

if gl.dctConfig['Switcher2']['IPAddress'] != '':
    gl.portSwitcher2 = GetConnectionHandler(
        Switcher.SerialOverEthernetClass(
            Hostname = gl.dctConfig['Switcher2']['IPAddress'],
            IPPort =   gl.dctConfig['Switcher2']['IPPort'],
            Model =    gl.dctConfig['Switcher2']['Model'],
        ),
        keepAliveQuery = 'ExecutiveMode',
        pollFrequency=10,
    )
    gl.dctDevices['Switcher2'] = gl.portSwitcher2

gl.portMonitor1 = GetConnectionHandler(
    Monitor.SerialClass(
        Host =  gl.Processor,
        Port =  gl.dctConfig['Monitor1']['Port'],
        Model = gl.dctConfig['Monitor1']['Model'],
    ),
    keepAliveQuery = 'Power',
    pollFrequency = 10,
)
gl.dctDevices['Monitor1'] = gl.portMonitor1

gl.portMonitor2 = GetConnectionHandler(
    Monitor.SerialClass(
        Host =  gl.Processor,
        Port =  gl.dctConfig['Monitor2']['Port'],
        Model = gl.dctConfig['Monitor2']['Model'],
    ),
    keepAliveQuery = 'Power',
    pollFrequency = 10,
)
gl.dctDevices['Monitor2'] = gl.portMonitor2

gl.portOCS100 = DigitalIOInterface(gl.Processor,'DIO1','DigitalInput',False)

gl.portMicGate = SerialInterface(
    gl.Processor,
    gl.dctConfig['MicGate']['Port'],
    Baud=115200, Data=8, Parity='None', Stop=1, FlowControl='Off', CharDelay=0, Mode='RS232'
)

gl.portParticipants = PSPMod(
    gl.dctConfig['Participants']['Hostname'],
    gl.dctConfig['Participants']['IPPort'],
    deviceUsername = gl.dctConfig['Participants']['Username'],
    devicePassword = gl.dctConfig['Participants']['Password'],
)

gl.portJazzParticipants = JazzPSPMod(
    gl.dctConfig['JazzParticipants']['Hostname'],
    gl.dctConfig['JazzParticipants']['IPPort'],
)

gl.portQR = WebSocket.EthernetClass(
    gl.dctConfig['QRCode']['Hostname'],
    gl.dctConfig['QRCode']['IPPort'],
)
gl.portQR.deviceUsername = gl.dctConfig['QRCode']['Username']
gl.portQR.devicePassword = gl.dctConfig['QRCode']['Password']
gl.portQR.connectionCounter = 5

gl.GVEServer = gveClient(gl.dctConfig['GVEServer'], gl.Processor, Interface='LAN')

gl.logEvent('*** config ***')

