from extronlib.interface import SerialInterface, EthernetClientInterface
from re import compile, search
from math import floor
from extronlib.system import Wait, ProgramLog

class DeviceClass:
    def __init__(self):

        self.Unidirectional = 'False'
        self.connectionCounter = 15
        self.DefaultResponseTimeout = 0.3
        self.Subscription = {}
        self.ReceiveData = self.__ReceiveData
        self.__receiveBuffer = b''
        self.__maxBufferSize = 2048
        self.__matchStringDict = {}  
        self.counter = 0
        self.connectionFlag = True
        self.initializationChk = True
        self.Debug = False
        self.numOfInputs = 8
        self.numOfOutputs = 8
        self.deviceUsername = 'admin'
        self.devicePassword = None
        self.Models = {}

        self.Commands = {
            'ConnectionStatus': {'Status': {}},
            'SerialNumber': {'Status': {}},
            'MatrixTieCommand': {'Parameters': ['Input', 'Output'], 'Status': {}},
            'OutputTieStatus': {'Parameters': ['Output'], 'Status': {}},
            'OutputHDCP': {'Status': {}},
            }

        self.VerboseDisabled = True
        self.PasswdPromptCount = 0
        self.Authenticated = 'Not Needed'

        self.refresh_matrix = False
        self.ConfiguredWindoWallStatus = []

        if self.Unidirectional == 'False':
            self.AddMatchString(compile(b'@AV (\d) to (\w)\r\n'), self.__MatchOutputTieStatus, None)
            self.AddMatchString(compile(b'@AUDIO_SRC (\d)\r\n'), self.__MatchAudioSrcStatus, None)
            self.AddMatchString(compile(b'@V(\d.\d.\d)\r\n'), self.__MatchSerialNumber, None)
            self.AddMatchString(compile(b'@OUTPUT_HDCP (\d)\r\n'), self.__MatchSerialNumber, None)

    @property
    def NumberofInputs(self):
        return self.numOfInputs

    @NumberofInputs.setter
    def NumberofInputs(self, value):
        if 1 <= int(value) <= 4:
            self.numOfInputs = int(value)

    @property
    def NumberofOutputs(self):
        return self.numOfOutputs

    @NumberofOutputs.setter
    def NumberofOutputs(self, value):
        if 1 <= int(value) <= 4:
            self.numOfOutputs = int(value)

    def SetPassword(self):
        self.Send(self.devicePassword + '\r\n')

    def __MatchPassword(self, match, tag):
        self.PasswdPromptCount += 1
        if self.PasswdPromptCount > 1:
            self.Error(['Log in failed. Please supply proper Admin password'])
            self.Authenticated = 'None'
        else:
            self.SetPassword()

    def __MatchLoginAdmin(self, match, tag):
    
        self.Authenticated = 'Admin'
        self.PasswdPromptCount = 0

    def __MatchLoginUser(self, match, tag):

        self.Authenticated = 'User'
        self.PasswdPromptCount = 0
        self.Error(['Logged in as User. May have limited functionality.'])

    def __MatchVerboseMode(self, match, tag):
        self.OnConnected()

        self.VerboseDisabled = False
        self.SetRefreshMatrix('All', None)


    def UpdateSerialNumber(self, value, qualifier):
        UpdateSerialCmd = '#GET_FIRMWARE_VERSION\r\n'
        self.__UpdateHelper('SerialNumber', UpdateSerialCmd, value, qualifier)

    def __MatchSerialNumber(self, match, tag):
        if self.Debug:
            print('Matrix Matched SerialNumber gr1 {}'.format(match.group(1)))
        self.WriteStatus('SerialNumber', match.group(1).decode())

    def SetMatrixTieCommand(self, value, qualifier):

        input_ = int(qualifier['Input'])
        output = qualifier['Output']

        ValueStateValues = {
            1 : 'A',
            2 : 'B',
            3 : 'C',
            4 : 'D',
            }

        if output in ValueStateValues: 
            matrixTieCommand = '#SET_AV {1} TO {0}\r\n'.format(ValueStateValues[output], input_)
            self.__SetHelper('MatrixTieCommand', matrixTieCommand, value, qualifier)
        else:
            self.Discard('Invalid Command for SetMatrixTieCommand')            

    def UpdateOutputTieStatus(self, value, qualifier):
        out_ = qualifier['Out']
        if out_ == 'All':
            out_ = ''

        ValueStateValues = {
            1 : 'A',
            2 : 'B',
            3 : 'C',
            4 : 'D'
            }

        if out_ in ValueStateValues:         
          UpdateOutputTieStatusCmd = '#GET_AV {}\r\n'.format(ValueStateValues[out_])
        else:
            self.Discard('Invalid Command for UpdateOutputTieStatus') 
        self.__UpdateHelper('MatrixTieCommand', UpdateOutputTieStatusCmd, value, qualifier)
    
    def __MatchOutputTieStatus(self, match, tag):
        if self.Debug:
            print('Matrix Matched OutputTieStatus gr1 {}'.format(match.group(1)))
            print('Matrix Matched OutputTieStatus gr2 {}'.format(match.group(2)))
            print('Matrix Matched OutputTieStatus gr3 {}'.format(match.group(3)))
            print('Matrix Matched OutputTieStatus gr4 {}'.format(match.group(4)))
            print('Matrix Matched OutputTieStatus gr5 {}'.format(match.group(5)))
            print('Matrix Matched OutputTieStatus gr6 {}'.format(match.group(6)))
            print('Matrix Matched OutputTieStatus gr7 {}'.format(match.group(7)))
            print('Matrix Matched OutputTieStatus gr8 {}'.format(match.group(8)))

    def __MatchAudioSrcStatus(self, match, tag):
        if self.Debug:
            print('Matrix Matched __MatchAudioSrcStatus gr1 {}'.format(match.group(1)))

    def SetOutputHDCP(self, value, qualifier):

        ValueStateValues = {
            'HDCP1.4' : '1',
            'HDCP2.0' : '2',
            'Off'     : '3',
            }

        if value in ValueStateValues:
            OutputHDCPCmdString = '#SET_OUTPUT_HDCP {}\r\n'.format(ValueStateValues[value])
            self.__SetHelper('OutputHDCP', OutputHDCPCmdString, value, qualifier)
        else:
            self.Discard('Invalid Command for SetOutputHDCP')

    def UpdateOutputHDCP(self, value, qualifier):
        UpdateOutputHDCPCmd = '#GET_OUTPUT_HDCP\r\n'
        self.__UpdateHelper('OutputHDCP', UpdateOutputHDCPCmd, value, qualifier)

    def __MatchOutputHDCPStatus(self, match, tag):
        if self.Debug:
            print('Matrix Matched OutputHDCPStatus gr1 {}'.format(match.group(1)))

    def __SetHelper(self, command, commandstring, value, qualifier):
        if self.Debug:
            print('to Matrix send set {}'.format(commandstring))
        self.Send(commandstring)

    def __UpdateHelper(self, command, commandstring, value, qualifier):
        if self.initializationChk:
            self.OnConnected()
            self.initializationChk = False

        self.counter = self.counter + 1
        if self.counter > self.connectionCounter and self.connectionFlag:
            self.OnDisconnected()

        if self.Authenticated in ['User', 'Admin', 'Not Needed']:
            if self.Unidirectional == 'True':
                self.Discard('Inappropriate Command ' + command)
            else:
                if self.Debug:
                    print('to Matrix send update {}'.format(commandstring))
                self.Send(commandstring)
        else:
            self.Discard('Inappropriate Command ' + command)
    
    def OnConnected(self):
        self.connectionFlag = True
        self.WriteStatus('ConnectionStatus', 'Connected')
        self.counter = 0

    def OnDisconnected(self):
        self.WriteStatus('ConnectionStatus', 'Disconnected')
        self.connectionFlag = False

        if 'Serial' not in self.ConnectionType:
            self.Authenticated = 'Not Needed'
            self.PasswdPromptCount = 0
        self.VerboseDisabled = True
        self.refresh_matrix = False
        self.ConfiguredWindoWallStatus = []
    
    ######################################################    
    # RECOMMENDED not to modify the code below this point
    ######################################################

    # Send Control Commands
    def Set(self, command, value, qualifier=None):
        method = getattr(self, 'Set%s' % command, None)
        if method is not None and callable(method):
            method(value, qualifier)
        else:
            raise AttributeError(command + 'does not support Set.')

    # Send Update Commands
    def Update(self, command, qualifier=None):
        method = getattr(self, 'Update%s' % command, None)
        if method is not None and callable(method):
            method(None, qualifier)
        else:
            raise AttributeError(command + 'does not support Update.')

    # This method is to tie an specific command with a parameter to a call back method
    # when its value is updated. It sets how often the command will be query, if the command
    # have the update method.
    # If the command doesn't have the update feature then that command is only used for feedback 
    def SubscribeStatus(self, command, qualifier, callback):
        Command = self.Commands.get(command, None)
        if Command:
            if command not in self.Subscription:
                self.Subscription[command] = {'method':{}}
        
            Subscribe = self.Subscription[command]
            Method = Subscribe['method']
        
            if qualifier:
                for Parameter in Command['Parameters']:
                    try:
                        Method = Method[qualifier[Parameter]]
                    except:
                        if Parameter in qualifier:
                            Method[qualifier[Parameter]] = {}
                            Method = Method[qualifier[Parameter]]
                        else:
                            return
        
            Method['callback'] = callback
            Method['qualifier'] = qualifier    
        else:
            raise KeyError('Invalid command for SubscribeStatus ' + command)

    # This method is to check the command with new status have a callback method then trigger the callback
    def NewStatus(self, command, value, qualifier):
        if command in self.Subscription :
            Subscribe = self.Subscription[command]
            Method = Subscribe['method']
            Command = self.Commands[command]
            if qualifier:
                for Parameter in Command['Parameters']:
                    try:
                        Method = Method[qualifier[Parameter]]
                    except:
                        break
            if 'callback' in Method and Method['callback']:
                Method['callback'](command, value, qualifier)  

    # Save new status to the command
    def WriteStatus(self, command, value, qualifier=None):
        self.counter = 0
        if not self.connectionFlag:
            self.OnConnected()
        Command = self.Commands[command]
        Status = Command['Status']
        if qualifier:
            for Parameter in Command['Parameters']:
                try:
                    Status = Status[qualifier[Parameter]]
                except KeyError:
                    if Parameter in qualifier:
                        Status[qualifier[Parameter]] = {}
                        Status = Status[qualifier[Parameter]]
                    else:
                        return  
        try:
            if Status['Live'] != value:
                Status['Live'] = value
                self.NewStatus(command, value, qualifier)
        except:
            Status['Live'] = value
            self.NewStatus(command, value, qualifier)

    # Read the value from a command.
    def ReadStatus(self, command, qualifier=None):
        Command = self.Commands.get(command, None)
        if Command:
            Status = Command['Status']
            if qualifier:
                for Parameter in Command['Parameters']:
                    try:
                        Status = Status[qualifier[Parameter]]
                    except KeyError:
                        return None
            try:
                return Status['Live']
            except:
                return None
        else:
            raise KeyError('Invalid command for ReadStatus: ' + command)

    def __ReceiveData(self, interface, data):
        self.__receiveBuffer += data
        if self.Debug:
            print('Matrix __receiveBuffer {}'.format(self.__receiveBuffer))
        index = 0

        for regexString, CurrentMatch in self.__matchStringDict.items():
            while True:
                result = search(regexString, self.__receiveBuffer)
                if result:
                    index = result.start()
                    CurrentMatch['callback'](result, CurrentMatch['para'])
                    self.__receiveBuffer = self.__receiveBuffer[:result.start()] + self.__receiveBuffer[result.end():]
                else:
                    break
                    
        if index: 
            self.__receiveBuffer = self.__receiveBuffer[index:]
        else:
            self.__receiveBuffer = self.__receiveBuffer[-self.__maxBufferSize:]

    def AddMatchString(self, regex_string, callback, arg):
        if regex_string not in self.__matchStringDict:
            self.__matchStringDict[regex_string] = {'callback': callback, 'para':arg}

    def MissingCredentialsLog(self, credential_type):
        if isinstance(self, EthernetClientInterface):
            port_info = 'IP Address: {0}:{1}'.format(self.IPAddress, self.IPPort)
        elif isinstance(self, SerialInterface):
            port_info = 'Host Alias: {0}\r\nPort: {1}'.format(self.Host.DeviceAlias, self.Port)
        else:
            return 
        ProgramLog("{0} module received a request from the device for a {1}, "
                   "but device{1} was not provided.\n Please provide a device{1} "
                   "and attempt again.\n Ex: dvInterface.device{1} = '{1}'\n Please "
                   "review the communication sheet.\n {2}"
                   .format(__name__, credential_type, port_info), 'warning') 

class SerialClass(SerialInterface, DeviceClass):

    def __init__(self, Host, Port, Baud=9600, Data=8, Parity='None', Stop=1, FlowControl='Off', CharDelay=0, Mode='RS232', Model=None):
        SerialInterface.__init__(self, Host, Port, Baud, Data, Parity, Stop, FlowControl, CharDelay, Mode)
        self.ConnectionType = 'Serial'
        DeviceClass.__init__(self)
        if len(self.Models) > 0:
            if Model not in self.Models: 
                print('Model mismatch')              
            else:
                self.Models[Model]()

    def Error(self, message):
        portInfo = 'Host Alias: {0}, Port: {1}'.format(self.Host.DeviceAlias, self.Port)
        print('Module: {}'.format(__name__), portInfo, 'Error Message: {}'.format(message[0]), sep='\r\n')

    def Discard(self, message):
        self.Error([message])

class EthernetClass(EthernetClientInterface, DeviceClass):

    def __init__(self, Hostname, IPPort, Protocol='TCP', ServicePort=0, Model=None):
        EthernetClientInterface.__init__(self, Hostname, IPPort, Protocol, ServicePort)
        self.ConnectionType = 'Ethernet'
        DeviceClass.__init__(self) 
        # Check if Model belongs to a subclass       
        if len(self.Models) > 0:
            if Model not in self.Models: 
                print('Model mismatch')              
            else:
                self.Models[Model]()

    def Error(self, message):
        portInfo = 'IP Address/Host: {0}:{1}'.format(self.Hostname, self.IPPort)
        print('Module: {}'.format(__name__), portInfo, 'Error Message: {}'.format(message[0]), sep='\r\n')
  
    def Discard(self, message):
        self.Error([message])

    def Disconnect(self):
        EthernetClientInterface.Disconnect(self)
        self.OnDisconnected()

