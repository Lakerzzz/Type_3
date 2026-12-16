from extronlib.interface import SerialInterface, EthernetClientInterface
from extronlib.system import ProgramLog
import json
import base64
import struct
import base64
import random
import array
from extronlib import Version

minimumVersion = (3,4,6)
version = tuple(int(i) for i in Version().split('.'))

FIN = 0x80
OPCODE = 0x0f
MASKED = 0x80
PAYLOAD_LEN = 0x7f
PAYLOAD_LEN_EXT16 = 0x7e
PAYLOAD_LEN_EXT64 = 0x7f

STREAM = 0x0
TEXT = 0x1
BINARY = 0x2
CLOSE = 0x8
PING = 0x9
PONG = 0xA

def _mask(_m, _d):
    for i in range(len(_d)):
        _d[i] ^= _m[i % 4]
    return _d.tostring()

class DeviceClass:
    
    def __init__(self, Hostname):

        self.Unidirectional = 'False'
        self.connectionCounter = 15
        self.DefaultResponseTimeout = 0.3
        self.Subscription = {}
        self.ReceiveData = self.__ReceiveData
        self.counter = 0
        self.connectionFlag = True
        self.initializationChk = False
        self.Debug = False
        self.deviceUsername = None
        self.devicePassword = None
        self.Models = {}

        self.messageID = 0
        self.Authenticated = False
        self.hostname = Hostname
        self.uri = '/ws/controller'
        self._receiveBuffer = None

        self.Commands = {
            'ConnectionStatus': {'Status': {}},
            'Ping': {'Status': {}},
            'Log': {'Status': {}, 'Parameters': ['Name']},
            'Request': {'Status': {}, 'Parameters': ['params', 'id']},
            'Responce': {'Status': {}, 'Parameters': ['params', 'id']},
            'Notification': {'Status': {}, 'Parameters': ['params']},
            'Error': {'Status': {}, 'Parameters': ['params', 'id']},
        }

        self.Methods = (
            'call',
            'callend',
            'systemstatus',
            'systemconfig',
            'showqrcode',
            'config'
        )

        self.Errors = {
            -32700: 'Parse error',
            -32600: 'Invalid Request',
            -32601: 'Method not found',
            -32602: 'Invalid params',
            -32603: 'Internal error',
            -32002: 'Device is busy',
            -32001: 'Device is offline',
        }

        self._handshake = (
            "GET %(uri)s HTTP/1.1\r\n"
            "Host: %(hostname)s\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            "Origin: https://%(origin)s\r\n"
            "Sec-WebSocket-Key: %(randomstring)s\r\n"
            "Sec-WebSocket-Version: 13\r\n"
            "Sec-WebSocket-Protocol: json\r\n"
            "Authorization: %(authentication)s\r\n"
            "\r\n"
        )
   
    def authentication(self):
        authentication = b'Basic ' + base64.b64encode(self.deviceUsername.encode() + b':' + self.devicePassword.encode())
        return authentication.decode()
    
    def SetLoginHandShake(self, value, qualifier):

        handshake = self._handshake % {'uri': self.uri,
                                       'hostname': self.hostname,
                                       "origin": self.hostname,
                                       'randomstring': self.generatestring(),
                                       'authentication': self.authentication()}
        self.NewStatus('Log', handshake, {'Name': 'SetLoginHandShake'})
        self.Send(handshake)

    def SetResponce(self, value, qualifier):
        data = {'jsonrpc': '2.0'}
        data['result'] = qualifier['result']
        data['id'] = qualifier['id']
        ResponceString = json.dumps(data)
        self.__SetHelper('Responce', ResponceString, value, qualifier)

    def SetNotification(self, value, qualifier):
        data = {'jsonrpc': '2.0'}
        data['method'] = value
        if qualifier and 'params' in qualifier:
            data['params'] = qualifier['params']
        NotificationString = json.dumps(data)
        self.__SetHelper('Notification', NotificationString, value, qualifier)

    def SetError(self, value, qualifier):
        if value in self.Errors:
            data = {'jsonrpc': '2.0'}
            data['error'] = {}
            data['error']['code'] = value
            data['error']['message'] = self.Errors[value]
        else:
            raise KeyError('Invalid Error Number ' + '{}'.format(value)[:10])
        if qualifier and 'id' in qualifier:
            data['id'] = qualifier['id']
        if qualifier and 'description' in qualifier:
            data['description'] = qualifier['description']
        ErrorString = json.dumps(data)
        self.__SetHelper('Error', ErrorString, value, qualifier)

    def UpdatePing(self, value, qualifier):
        self.__UpdateHelper('Ping', None, value, qualifier)

    def generatestring(self):
        return base64.encodebytes('{}'.format(random.randint(-27555755, 666333366)).zfill(16).encode()).decode(
            'utf-8').strip()

    def get_mask_key(self):
        return '{}'.format(random.randint(0, 6553)).zfill(4).encode()

    def try_decode_UTF8(self, data):
        try:
            return data.decode('utf-8')
        except UnicodeDecodeError:
            return False
        except Exception as e:
            raise (e)

    def encode_to_UTF8(self, data):
        try:
            return data.encode('utf-8', 'ignore')
        except UnicodeEncodeError as e:
            return False
        except Exception as e:
            raise (e)

    def mask(self, mask_key, data):

        if data is None:
            data = ""

        _m = array.array("B", mask_key)
        _d = array.array("B", data)
        return _mask(_m, _d)

    def checkXOR(self, data):
        found = [0, '']
        for i in ('method', 'result', 'error'):
            if i in data:
                found[0] += 1
                found[1] += '({}: '.format(i) + '{}), '.format(data[i])[:100]
        if found[0] > 1: return found[1].rstrip(', ')
        else: return None

    def HandleLoad(self, data):
        for i in data:
            if i not in ('jsonrpc', 'id', 'method', 'result', 'params', 'error'):
                self.SetError(-32600, {'description': 'Wrong member: ' + '{}'.format(i)[:100]})
                return
        
        ID = None if 'id' not in data else data['id']
        Method = None if 'method' not in data else data['method']
        Result = None if 'result' not in data else data['result']
        Params = None if 'params' not in data else data['params']
        Error = None if 'error' not in data else data['error']
        if 'id' in data:
            if isinstance(data['id'], int):
                xorError = self.checkXOR(data)
                if xorError:
                    self.SetError(-32600, {'description': xorError, 'id': ID})
                    return
                if Method is not None:
                    if isinstance(Method, str):
                        if Method.lower() in self.Methods:
                            self.NewStatus('Request', Method, {'params': Params, 'id': ID}) # добавить проверку Params
                        else: self.SetError(-32601, {'description': 'method: ' + '{}'.format(Method)[:100], 'id': ID})
                    else: self.SetError(-32600, {'description': 'Wrong method format: ' + '{!r}'.format(Method)[:100], 'id': ID})
                if Result is not None:
                    self.NewStatus('Responce', Result, {'params': Params, 'id': ID}) # добавить проверку Params
                if Error is not None:
                    self.NewStatus('Error', Error, {'params': Params, 'id': ID}) # добавить проверку Params
            else:
                self.SetError(-32600, {'description': 'Wrong id format: ' + '{}'.format(ID)[:100], 'id': ID})
        else:
            xorError = self.checkXOR(data)
            if xorError:
                self.SetError(-32600, {'description': xorError})
                return
            if Method is not None:
                if isinstance(Method, str):
                    if Method in self.Methods:
                        self.NewStatus('Notification', Method, {'params': Params}) # добавить проверку Params
                    else: self.SetError(-32601, {'description': 'method: ' + '{}'.format(Method)[:100]})
                else: self.SetError(-32600, {'description': 'Wrong method format: ' + '{}'.format(Method)[:100]})
            if Result is not None:
                self.SetError(-32600, {'description': 'Missed member (id) for (result): ' + '{}'.format(Result)[:100]})
            if Error is not None:
                self.NewStatus('Error', Error, {'params': Params, 'id': 0})

    def ReceiveSocketData(self, value):
        try:
            data = value.decode()
            data = json.loads(data)
            self.NewStatus('Log', '{}'.format(data), {'Name': 'ReceiveSocketData'})
            self.HandleLoad(data)
        except Exception as err:
            self.SetError(-32700, {'description': '{}'.format(value)[:256]})
            self.NewStatus('Log', 'Error:\r\n{}'.format(err), {'Name': 'ReceiveSocketData'})

    def _get_masked(self, mask_key, message):
        s = self.mask(mask_key, message)
        return mask_key + s

    def send_text(self, message, masked=True, opcode=TEXT):

        if opcode == TEXT:
            self.NewStatus('Log', 'message: {0},\r\nmasked: {1},\r\nopcode: {2}'.format(message, masked, opcode), {'Name': 'send_text'})
        if opcode == PING:
            self.NewStatus('Log', 'message: {0},\r\nmasked: {1},\r\nopcode: {2}'.format(message, masked, opcode), {'Name': 'send_text_ping'})
        if opcode == PONG:
            self.NewStatus('Log', 'message: {0},\r\nmasked: {1},\r\nopcode: {2}'.format(message, masked, opcode), {'Name': 'send_text_pong'})
        if isinstance(message, bytes):
            message = self.try_decode_UTF8(message)  # this is slower but ensures we have UTF-8
            if not message:
                return False

        header = bytearray()
        payload = self.encode_to_UTF8(message)
        payload_length = len(payload)
        if payload_length <= 125:
            header.append(FIN | opcode)
            header.append(1 << 7 | payload_length)
        elif payload_length >= 126 and payload_length <= 65535:
            header.append(FIN | opcode)
            header.append(1 << 7 | PAYLOAD_LEN_EXT16)
            header.extend(struct.pack(">H", payload_length))
        elif payload_length < 18446744073709551616:
            header.append(FIN | opcode)
            header.append(1 << 7 | PAYLOAD_LEN_EXT64)
            header.extend(struct.pack(">Q", payload_length))

        else:
            raise Exception("Message is too big. Consider breaking it into chunks.")

        if masked:
            mask_key = self.get_mask_key()
            self.Send(bytes(header + self._get_masked(mask_key, payload)))
        else:
            self.Send(bytes(header + payload))

    def read_bytes(self, num):
        tempt = self._receiveBuffer[:num]
        self._receiveBuffer = self._receiveBuffer[num:]
        return tempt[:num]

    def read_message(self, data):
        self._receiveBuffer = data
        try:
            b1, b2 = self.read_bytes(2)
        except ValueError as e:
            b1, b2 = 0, 0
        fin = b1 & FIN
        opcode = b1 & OPCODE
        masked = b2 & MASKED
        payload_length = b2 & PAYLOAD_LEN
        if payload_length == 126:
            payload_length = struct.unpack(">H", self.read_bytes(2))[0]
        elif payload_length == 127:
            payload_length = struct.unpack(">Q", self.read_bytes(8))[0]
        if masked:
            masks = self.read_bytes(4)
            decoded = ""
            for char in self.read_bytes(payload_length):
                char ^= masks[len(decoded) % 4]
                decoded += chr(char)
            if opcode == TEXT:
                if callable(self.ReceiveSocketData):
                    self.ReceiveSocketData(decoded)
            elif opcode == PING:
                self.send_text(decoded, opcode=PONG)
        else:
            if opcode == TEXT:
                self.NewStatus('Log', 'text before: {}\r\n'.format(self._receiveBuffer), {'Name': 'read_message'})
                text = self._receiveBuffer[:payload_length]
                self.NewStatus('Log', 'text after: {}\r\n'.format(text), {'Name': 'read_message'})
                self.ReceiveSocketData(text)
                self._receiveBuffer = self._receiveBuffer[payload_length:]
                self.NewStatus('Log', 'text rest: {}\r\n'.format(self._receiveBuffer), {'Name': 'read_message'})
                if len(self._receiveBuffer) > 0:
                    self.read_message(self._receiveBuffer)
            elif opcode == PING:
                self.send_text("", opcode=PONG)
            elif opcode == PONG:
                self.NewStatus('Log', 'PONG', {'Name': 'read_message'})
                self.WriteStatus('Ping', 'Pong')

    def __ReceiveData(self, interface, data):
        self.NewStatus('Log', '{}'.format(data), {'Name': '__ReceiveData'})
        try:
            if self.Authenticated:
                self.read_message(data)
            if b'101' in data:  # add check for hash
                self.Authenticated = True
                self.NewStatus('Log', 'WebSocket handshaking performed', {'Name': '__ReceiveData'})
                self.OnConnected()
                body = data[data.find(b'\r\n\r\n')+4:]
                if len(body) > 0:
                    self.read_message(body)
        except UnicodeDecodeError as e:
            pass

    def __SetHelper(self, command, commandstring, value, qualifier):
        self.Debug = True
        self.send_text(commandstring)

    def __UpdateHelper(self, command, commandstring, value, qualifier):

        if self.Unidirectional == 'True':
            self.Discard('Inappropriate Command ' + command)
        else:
            if self.initializationChk:
                self.OnConnected()
                self.initializationChk = False

            self.counter = self.counter + 1
            if self.counter > self.connectionCounter and self.connectionFlag:
                self.OnDisconnected()

            self.messageID += 1
            if command == 'Ping':
                self.send_text("", opcode=PING)
            else:
                self.send_text(commandstring)

    def OnConnected(self):
        self.connectionFlag = True
        self.WriteStatus('ConnectionStatus', 'Connected')
        self.counter = 0

        #self.SetLoginHandShake(None, None)

    def OnDisconnected(self):
        self.WriteStatus('ConnectionStatus', 'Disconnected')
        self.connectionFlag = False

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
            Subscribe = self.Subscription[command]    # {'method':{'callback': ConnectionStatusDef, 'qualifier': None}}
            Method = Subscribe['method']    # {'callback': ConnectionStatusDef, 'qualifier': None}
            Command = self.Commands[command]    # {'Status': {}}
            if qualifier:
                for Parameter in Command['Parameters']:
                    try:
                        Method = Method[qualifier[Parameter]]
                    except:
                        break
            if 'callback' in Method and Method['callback']:
                Method['callback'](command, value, qualifier)  

    '''self.Subscription - словарь, строка 51
       При выполнении подписки portName.SubscribeStatus('ConnectionStatus', None, ConnectionStatusDef)
       в функции SubscribeStatus сначала ищется такая команда в словаре команд self.Commands = {'ConnectionStatus': {'Status': {}}}
       Если найдена, создаётся запись 'ConnectionStatus': {'method':{}}
       затем {'method':{'callback': ConnectionStatusDef}
       затем {'method':{'callback': ConnectionStatusDef, 'qualifier': None}
       Итого 'ConnectionStatus': {'method':{'callback': ConnectionStatusDef, 'qualifier': None}}'''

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

class EthernetClass(EthernetClientInterface, DeviceClass):

    def __init__(self, Hostname, IPPort, Protocol='TCP', ServicePort=0, Model=None):
        EthernetClientInterface.__init__(self, Hostname, IPPort, Protocol, ServicePort)
        version = tuple(int(i) for i in Version().split('.'))
        if version >= minimumVersion :
            EthernetClientInterface.SSLWrap(self, certificate=None, cert_reqs='CERT_NONE', ssl_version='TLSv2', ca_certs= None)
        else:
            self.Error(['Minimum API version not met. Needs to be >= 3.4.6'])
        self.ConnectionType = 'Ethernet'
        DeviceClass.__init__(self, Hostname)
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
