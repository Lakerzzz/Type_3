from extronlib.system import GetUnverifiedContext
import urllib.error
import urllib.request
import base64
from re import compile
import json
import re
import time

__version__ = '241215'

class DeviceClass:
    def __init__(self, ipAddress, port, deviceUsername, devicePassword, SSLVerifyMode):

        self.port = port

        if SSLVerifyMode == 'Off':
            self._context = GetUnverifiedContext()
        else:
            self._context = None

        if deviceUsername is not None and devicePassword is not None:
            self.authentication = b'Basic ' + base64.b64encode(deviceUsername.encode() + b':' + devicePassword.encode())
        else:
            self.authentication = None

        if self.port == 443:  # HTTPS
            self.RootURL = 'https://{0}/'.format(ipAddress)
#            self.Opener = urllib.request.build_opener(urllib.request.HTTPBasicAuthHandler(),
#                                                      urllib.request.HTTPSHandler(context=self._context))
            self.Opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=self._context))
        else:  # HTTP
            self.RootURL = 'http://{0}:{1}/'.format(ipAddress, self.port)
            self.Opener = urllib.request.build_opener(urllib.request.HTTPBasicAuthHandler())

        self.connectionCounter = 15

        self.__Log = self.__unassigned
        self.__Error = self.__unassigned
        self.Subscription = {}
        self.counter = 0
        self.connectionFlag = True
        self.initializationChk = True
        self.Debug = False
        self.Models = {}
        self._jazzToken = None

        self.Commands = {
            'ConnectionStatus': {'Status': {}},
            'RequestToken': {'Status': {}},
            'Participants': {'Parameters':['Number'], 'Status': {}},
            'RequestEvent': {'Status': {}},
            'AnswerEvent': {'Status': {}},
            'Ping': {'Status': {}},
            'Clear': {'Status': {}},
        }

    def __unassigned(self, *args):
        pass

    @property
    def Log(self):
        return self.__Log

    @Log.setter
    def Log(self, handler):
        if callable(handler):
            def WrappedLog(*args):
                handler(__name__, *args)
            self.__Log = WrappedLog
        else:
            raise TypeError("'handler' is not callable")

    @property
    def Error(self):
        return self.__Error

    @Error.setter
    def Error(self, handler):
        if callable(handler):
            def WrappedError(*args):
                handler(__name__, *args)
            self.__Error = WrappedError
        else:
            raise TypeError("'handler' is not callable")

    @property
    def jazzToken(self):
        if self._jazzToken:
            return '{}...{}'.format(self._jazzToken[:5], self._jazzToken[-5:])
        else:
            return None

    def SetClear(self, value, qualifier):
        self.WriteStatus('Participants', '', None)

    def UpdatePing(self, value, qualifier):

        url = 'readiness'
        res = self.__UpdateHelper('Ping', value, qualifier, url)
        if res:
            self.WriteStatus('Ping', 'Pong', None)

    def UpdateParticipants(self, value, qualifier):

        confNumber = qualifier['Number']
        url = 'admin/meetings/active/sip/{}/participants'.format(confNumber)
        res = self.__UpdateHelper('Participants', value, qualifier, url)
        if res:
            try:
                data = json.loads(res)
                value = data['participants']
                self.WriteStatus('Participants', value, None)
                
            except KeyError as err:
                self.__Error('Participants', err)
                self.WriteStatus('Participants', '', None)
        else:
            self.WriteStatus('Participants', '', None)

    def __CheckResponseForErrors(self, command, res):
        headers = res.headers
        self.__Log(command, 'headers:\n{}'.format(headers))
        res = res.read().decode('utf-8')
        self.__Log(command, 'body:\n{}'.format(res))
        return res

    def SetRequestToken(self, value, qualifier):

        url = 'auth/login/extron'
        res = self.__SetHelper('RequestToken', value, qualifier, url)

        if res:
            try:
                cookies = res.headers['Set-Cookie']
                self._jazzToken = re.search('Authorization[^;]+', cookies).group(0)
                self.WriteStatus('RequestToken', 'Received at {}'.format(time.strftime('%y%m%d %X')), None)
            except Exception as err:
                self.__Error('RequestToken', err)
                self.WriteStatus('RequestToken', None, None)
                self._jazzToken = None
        else:
            self.WriteStatus('RequestToken', None, None)
            self._jazzToken = None

    def __SetHelper(self, command, value, qualifier, resource, data=None):

        url = '{0}{1}'.format(self.RootURL, resource)
        headers = {}
        headers['Authorization'] = 'Bearer {}'.format(value)
        my_request = urllib.request.Request(url, data, headers=headers, method='POST')
        try:
            res = self.Opener.open(my_request, timeout=2)
        except urllib.error.HTTPError as err:
            self.__Error(command, '{0} - {1}\n{2}\n{3}'.format(err.code,
                        err.reason, err.headers, err.fp.read()))
            res = ''
        except urllib.error.URLError as err:  # received if can't reach the server (times out)
            self.__Error(command, '{}'.format(err.reason))
            res = ''
        except Exception as err:  # includes HTTP status code 100 and any invalid status code
            self.__Error(command, '{}'.format(err.__class__))
            res = ''
        else:
            if res.status not in (200, 202):
                self.__Error(command, '{0} - {1}'.format(res.status, res.msg))
                res = ''
#            else:
#                res = self.__CheckResponseForErrors(command, res)
        return res

    def __UpdateHelper(self, command, value, qualifier, resource, data=None):

        if self.initializationChk:
            self.OnConnected()
            self.initializationChk = False

        self.counter = self.counter + 1
        if self.counter > self.connectionCounter and self.connectionFlag:
            self.OnDisconnected()

        url = '{0}{1}'.format(self.RootURL, resource)
        self.NewStatus('RequestEvent', url, None)
        headers = {}
        if self._jazzToken is not None:
            headers['Cookie'] = self._jazzToken
            my_request = urllib.request.Request(url, data=None, headers=headers, method='GET')
            try:
                res = self.Opener.open(my_request, timeout=2)
            except urllib.error.HTTPError as err:
                self.__Error(command, '{0} - {1}\n{2}\n{3}'.format(err.code,
                            err.reason, err.headers, err.fp.read()))
                res = ''
            except urllib.error.URLError as err:
                self.__Error(command, '{}'.format(err.reason))
                res = ''
            except Exception as err:
                self.__Error(command, '{}'.format(err.__class__))
                res = ''
            else:
                if res.status not in (200, 202):
                    self.__Error(command, '{0} - {1}'.format(res.status, res.msg))
                    res = ''
                else:
                    res = self.__CheckResponseForErrors(command, res)
                    self.NewStatus('AnswerEvent', res, None)
        else:
            self.__Error(command, '_jazzToken=None')
            res = ''
        return res

    def OnConnected(self):
        self.connectionFlag = True
        self.WriteStatus('ConnectionStatus', 'Connected')
        self.counter = 0

    def OnDisconnected(self):
        self.WriteStatus('ConnectionStatus', 'Disconnected')
        self.connectionFlag = False

    ######################################################    
    # RECOMMENDED not to modify the code below this point
    ######################################################
    # Send Control Commands
    def Set(self, command, value, qualifier=None):
        method = 'Set%s' % command
        if hasattr(self, method) and callable(getattr(self, method)):
            getattr(self, method)(value, qualifier)
        else:
            print(command, 'does not support Set.')

    # Send Update Commands
    def Update(self, command, qualifier=None):
        method = 'Update%s' % command
        if hasattr(self, method) and callable(getattr(self, method)):
            getattr(self, method)(None, qualifier)
        else:
            print(command, 'does not support Update.') 

    # This method is to tie an specific command with a parameter to a call back method
    # when its value is updated. It sets how often the command will be query, if the command
    # have the update method.
    # If the command doesn't have the update feature then that command is only used for feedback 
    def SubscribeStatus(self, command, qualifier, callback):
        Command = self.Commands.get(command)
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
            print(command, 'does not exist in the module')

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
        Command = self.Commands[command]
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

class HTTPClass(DeviceClass):
    def __init__(self, ipAddress, port, deviceUsername=None, devicePassword=None, Model=None, SSLVerifyMode='Off'):
        self.ConnectionType = 'HTTP'
        DeviceClass.__init__(self, ipAddress, port, deviceUsername, devicePassword, SSLVerifyMode)
        # Check if Model belongs to a subclass      
        if len(self.Models) > 0:
            if Model not in self.Models:
                print('Model mismatch')             
            else:
                self.Models[Model]()
 
    #ModuleVersion
    def ModuleVersion(self):
        return __version__
