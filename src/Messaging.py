from extronlib.interface import EthernetServerInterfaceEx
from extronlib.system import Wait, Clock, RFile, File, Timer, ProgramLog
import time, re

__version__ = '230618'
# Version notes:
'''
    v1.0 - Initial version based on log.py
    230618 - all exceptions write on ProgramLog
'''

class messaging(EthernetServerInterfaceEx):
    def __init__(self, Port=None):
        """ Ethernet Server Interface Port Constructor
        """
        self.Port = 5100 if Port is None else Port
        super().__init__(self.Port, Interface='LAN')
        '''self.SSLWrap(
            certificate=None,
            cert_reqs='CERT_NONE',
            ssl_version='TLSv2',
            ca_certs=None
        )'''
        self.dataBuffer = ""
        self.Connected = self.__Connected
        self.Disconnected = self.__Disconnected
        self._compile_list = {}
        self.ReceiveData = self.__ReceiveData
        self._ReceiveBuffer = ''
        self.ConnectionStatus = 'Disconnected'
        self.MaxQueue = 5 # Maximum connected clients waiting for authentiacation
        self.dctClients = {} # {ClientObject: {'status': 'Connected'|'Authenticated'|'Entered', 'connectedTime': time.monotonic()', receiveBuffer': ''}
        self._IdleConnectTimer = Timer(30, self._resetIdleConnection)
        self._IdleConnectTimer.Stop()
        self.client = None
        self.MsgStatus = None
        self.FileName = 'log' # Logfile name is appended with day number (Sunday is 0)
        self.FileLogging = None
        self.LogFileOpen() # Initialize Log file
        self.LogFile = None
        self.PurgeTimes = ['00:00:01'] # Log file is deleted after 7 days at this time
        self.PurgeDays = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
        self.LogPurgeTime = Clock(self.PurgeTimes, self.PurgeDays, self.LogPurge)
        self.LogPurgeTime.Enable()
        self.password = ''
        self.Subscription = {}
        self.Help = ['Messaging system commands:',
                     '? -- Help',
                     'ms set password newPass newPass -- Setting password if there was no password',
                     'ms set password oldPass newPass newPass -- Changing password if password already set',
                     'ms set password oldPass -- Deleting password',
                     'ms enable messages -- Turns on messaging to remote client',
                     'ms disable messages -- Turns off messaging to remote client after this session is ended',
                     'ms enable log -- Turns on logging to file',
                     'ms disable log -- Turns off logging to file',
                     'ms read log -- Reads todays log',
                     'ms read log -[1-6] -- Reads log of previous days (-1 -- yesterday, -6 -- six days ago)',
                     "ms delete todays log -- Delete today's log file",
                     'ms delete all logs -- Delete ALL log files',
                     'ms status -- Status of messaging and logging services',
                     'ms clients -- List of current clients',
                     'exit -- Disconnect from messaging system',
                     ' '
                     ]

        self.AddMatchString(re.compile('^\?|^[H|h]elp'), self.SendHelp)
        self.AddMatchString(re.compile('ms set password(.*)'), self.SetMSPassword)
        self.AddMatchString(re.compile('ms status'), self.MessagingStatus)
        self.AddMatchString(re.compile('ms clients'), self.MessagingClients)
        self.AddMatchString(re.compile('ms enable messages'), self.EnableMsg)
        self.AddMatchString(re.compile('ms disable messages'), self.DisableMsg)
        self.AddMatchString(re.compile('ms enable log'), self.EnableLog)
        self.AddMatchString(re.compile('ms disable log'), self.DisableLog)
        self.AddMatchString(re.compile('ms read log( -[1-6])?$'), self.ReadLog)
        self.AddMatchString(re.compile('ms delete todays log'), self.LogPurge)
        self.AddMatchString(re.compile('ms delete all logs'), self.LogPurgeAll)
        self.AddMatchString(re.compile('exit'), self.Exit)
        
        self.__InitPassword()


    def SetMSPassword(self, match): #(ms set password (oldPass newPass newPass))
        lst = match.group(1).split()
        print(lst)
        if len(lst) == 1 and lst[0] == self.password:
            password = ''
            self.__WritePassword(password)
        elif len(lst) == 2 and self.password == '' and lst[0] == lst[1]:
            password = lst[0]
            self.__WritePassword(password)
        elif len(lst) == 3 and lst[0] == self.password  and lst[1] == lst[2]:
            password = lst[1]
            self.__WritePassword(password)
        else:
            self.Send('Wrong parameters...')
    
    def __WritePassword(self, password):
        try:
            with RFile('messagingsystempassword', 'w') as f:
                f.write(password)
            self.password = password
            self.Send('Password changed successfully')
        except Exception as err:
            message = 'Messaging system password file failed to open'
            self.Error(message, err)
            self.Send('Password failed to change...')

    def __InitPassword(self):
        try:
            with RFile('messagingsystempassword') as f:
                password = f.readline()
                if isinstance(password, str):
                    self.password = password
        except Exception as e:
            print(e)
            self.password = ''
            print('Set default password!')

    def SendHelp(self, match=None):
        self.Send(' ')
        for i in self.Help:
            self.Send(i, marktime=False)

    def Exit(self, match):
        self.Send('*** Bye ***\r')
        self.client.Disconnect()

    def __Connected(self, client, state ):
        self.ToFile('Client {}:{} connected.'.format(client.IPAddress, client.ServicePort))
        if len(self.Clients) > self.MaxQueue:
            client.Send('\rSorry, the max number of clients reached. Try later.\r')
            self.ToFile('Client {} tried to connect, but max number of clients in queue reached. Forced to disconnect.'.format(client.IPAddress))
            client.Disconnect()
            return
        self.dctClients[client] = {}
        self.dctClients[client]['status'] = 'Connected'
        self.dctClients[client]['connectedTime'] = time.monotonic()
        self.dctClients[client]['receiveBuffer'] = ''
        if self._IdleConnectTimer.State != 'Running':
            self._IdleConnectTimer.Restart()
        if self.password == '':
            self.__CheckQueue(client)
        else:
            client.Send('\rEnter Password\r')

    def __CheckQueue(self, client):
        if self.dctClients[client]['status'] == 'Connected':
            self.dctClients[client]['status'] = 'Authenticated'
            self.ToFile('Client {}:{} authenticated.'.format(client.IPAddress, client.ServicePort))
        if self.client:
            client.Send('Only one client can log in at a time.\r')
            client.Send('Do you want to continue and force the other client ({}) to log off?\r\r'.format(self.client.IPAddress))
            client.Send('y/n ?\r')
        else:
            self.dctClients[client]['status'] = 'Entered'
            self.client = client
            self.client.Send('\rConnected to Diagnostics Port at {}\r\r'.format(time.strftime('%X - %x')))
            self.ToFile('Client {}:{} entered to Messaging System.'.format(client.IPAddress, client.ServicePort))

    def __Disconnected(self, client, state):
        self.ToFile('Client {}:{} disconnected.'.format(client.IPAddress, client.ServicePort))
        if client in self.dctClients:
            del self.dctClients[client]
        if len(self.dctClients) == 0:
            self._IdleConnectTimer.Stop()
        if client == self.client:
            self.client = None

    def __ReceiveData(self, client, data):
        if client in self.dctClients:
            self.dctClients[client]['receiveBuffer'] += data.decode()
            if '\r' in self.dctClients[client]['receiveBuffer']:
                command = self.dctClients[client]['receiveBuffer'].rstrip('\r')
                self.dctClients[client]['receiveBuffer'] = ''
                if self.dctClients[client]['status'] == 'Connected':
                    if command == self.password:
                        self.__CheckQueue(client)
                    else:
                        client.Send('\rWrong password\r')
                        self.ToFile('Client {}:{} tried to connect, but entered wrong password: "{}".'.
                                    format(client.IPAddress, client.ServicePort, command))
                        client.Disconnect()
                    return
                if self.dctClients[client]['status'] == 'Authenticated':
                    if command.startswith('y'):
                        if self.client:
                            self.client.Disconnect()
                        self.ToFile('Client {}:{} forced to disconnect the current client {}:{}.'.
                                    format(client.IPAddress, client.ServicePort,
                                    self.client.IPAddress, self.client.ServicePort))
                        self.client = None
                        self.__CheckQueue(client)
                    return
                if self.dctClients[client]['status'] == 'Entered':
                    self.CheckMatchedString(command)

    def AddMatchString(self, regex_string, callback):
        if regex_string not in self._compile_list:
            self._compile_list[regex_string] = {'callback': callback}

    # Check incoming unsolicited data to see if it was matched with device expectancy.

    def CheckMatchedString(self, command):
        searchSuccess = False
        for regexString in self._compile_list:
            result = re.search(regexString, command)
            if result:
                self._compile_list[regexString]['callback'](result)
                searchSuccess = True
        if not searchSuccess:
            self.Send('Unknown command\r')

    def Send(self, data, marktime=True):
        if self.client is not None:
            try:
                if marktime == False:
                    self.client.Send('{}\r'.format(data))
                else:
                    self.client.Send('{} | {}\r'.format(time.strftime('%y%m%d %X'), data))
            except Exception as err:
                message = 'Message Send failed'
                self.Error(message, err)

    def EnableMsg(self, match=None):
        if self.StartListen() == 'Listening':
            self.MsgStatus = 'Enabled'
            msg = 'Remote Messaging Enabled - Server will continue listening for connection after this session ends'
            self.Send(msg)
        else:
            message = 'Messaging System Service Port unavailable'
            self.Error(message)

    def DisableMsg(self, match=None):
        self.StopListen()
        self.MsgStatus = 'Disabled'
        msg = 'Remote Messaging Disabled - No further connections will be accepted when current session ends.'
        self.Send(msg)

    def EnableLog(self, match=None):
        self.FileLogging = 'Enabled'
        self.LogFileOpen(initMsg = 'File logging enabled')
        if self.MsgStatus == 'Enabled':
            self.Send('File logging enabled')

    def DisableLog(self, match=None):
        self.ToFile('File logging disabled')
        self.FileLogging = 'Disabled'
        if self.MsgStatus == 'Enabled':
            self.Send('File logging disabled')

    def ReadLog(self, match):
        if match.group(1):
            weekday = int(time.strftime('%w')) - int(match.group(1)[-1])
            if weekday < 0: weekday += 7
        else: weekday = time.strftime('%w')
        CurrentFile = '{}{}.txt'.format(self.FileName, weekday)
        self.Send('\r\r----- Start Log -----', marktime=False)
        try:
            with File(CurrentFile, 'r') as LogFile:
                for line in LogFile:
                    self.Send(line.strip(), marktime=False)
        except Exception as err:
            message = 'Log file {} failed to open'.format(CurrentFile)
            self.Error(message, err)
        self.Send('----- End Log -----\r\r', marktime=False)

    def LogPurgeAll(self, match=None):
        ''' Delete ALL logs, then initialize a new log file for today '''
        if self.MsgStatus == 'Enabled':
            self.Send('Purge all log files')
        print('Log purge All log files')
        try:
            for x in range(0,7):
                if File.Exists('{}{}.txt'.format(self.FileName, x)):
                    File.DeleteFile('{}{}.txt'.format(self.FileName, x))
                    self.Send('Log File {} Deleted'.format(x))
                else:
                    self.Send('No Log File {}{}.txt to Delete'.format(self.FileName,x))
            # Open a new file for today
            self.LogFileOpen()
        except Exception as err:
            message = 'Delete Log file failed'
            self.Error(message, err)

    def LogFileOpen(self, initMsg = 'Log file initialized'):
        ''' Open the log file to start logging '''
        CurrentFile = '{}{}.txt'.format(self.FileName, time.strftime('%w') )
        try:
            with File(CurrentFile, 'a') as self.LogFile:
                print('Log file opened - {}. {}.'.format(CurrentFile, initMsg))
                self.LogFile.write('{} | {}\r'.format(time.strftime('%y%m%d %X'), initMsg))
        except Exception as err:
            message = 'Log file {} failed to open'.format(CurrentFile)
            self.Error(message, err)

    def LogPurge(self, match=None, clock=None, datetime=None):
        '''
        Delete the previous log from 7 days ago based on appended name.
        If LogPurge is called with None provided as the value for clock and 
        datetime parameters the log file for today will be purged.
        This function also calls the LogFileOpen function to create a new log file
        after purging the desired file.
        '''
        CurrentFile = '{}{}.txt'.format(self.FileName, time.strftime('%w') )
        if clock == None:
            if self.MsgStatus == 'Enabled':
                self.Send("Purge today's log file")
            print("Purge today's log file")
        else:
            print('Log purge time trigger')
        try:
            if File.Exists(CurrentFile):
                File.DeleteFile(CurrentFile)
                print('Log File Deleted')
            else:
                print('No Log File to Delete')
            # Open a new file for today
            self.LogFileOpen()
        except Exception as err:
            message = 'Delete Log file {} failed'.format(CurrentFile)
            self.Error(message, err)

    def PurgeEnable(self):
        self.LogPurgeTime.Enable()
        msg = 'Log Purging Enabled'
        print(msg)
        self.Send(msg)

    def PurgeDisable(self):
        self.LogPurgeTime.Disable()
        msg = 'Log Purging Disabled'
        print(msg)
        self.Send(msg)

    def ToFile(self, data):
        if self.FileLogging is 'Enabled':
            CurrentFile = '{}{}.txt'.format(self.FileName, time.strftime('%w') )
            try:
                with File(CurrentFile, 'a') as self.LogFile:
                    self.LogFile.write('{} | {}\r'.format(time.strftime('%y%m%d %X'), data) )
            except Exception as err:
                message = 'Log file {} failed to open'.format(CurrentFile)
                self.Error(message, err)

    def MessagingStatus(self, match=None):
        if self.FileLogging == None:
            self.FileLogging = 'Disabled'
        msg = 'Messaging System Status:' +\
              '\r\tModuleVersion {}'.format(self.ModuleVersion()) +\
              '\r\tRemote Messaging {}'.format(self.MsgStatus) +\
              '\r\tFile Logging {}'.format(self.FileLogging) +\
              '\r\tLog Purging {}'.format(self.LogPurgeTime.State)
        print(msg)
        self.Send(msg)

    def MessagingClients(self, match=None):
        self.Send('    Current clients:', marktime=False)
        for i in self.dctClients:
            self.Send('{}:{} {} {}'.format(i.IPAddress, i.ServicePort,
                        self.dctClients[i]['status'], self.sec2time(time.monotonic() - self.dctClients[i]['connectedTime'])))
        self.Send('\r', marktime=False)

    def AddHelpString(self, help_string):
        if isinstance(help_string, str):
            self.Help.append(help_string)
        if isinstance(help_string, list):
            for i in help_string:
                self.Help.append(i)

    def _resetIdleConnection(self, timer, count):
        for i in self.dctClients:
            if self.dctClients[i]['status'] != 'Entered' and time.monotonic() - self.dctClients[i]['connectedTime'] > 30:
                i.Send('Disconnected by timeout')
                i.Disconnect()

    def sec2time(self, sec, n_msec=0):
        # Convert seconds to 'D days, HH:MM:SS.FFF'
        if hasattr(sec, '__len__'):
            return[self.sec2time(s) for s in sec]
        m, s = divmod(sec, 60)
        h, m = divmod(m, 60)
        d, h = divmod(h, 24)
        if n_msec > 0:
            pattern = '%%02d:%%02d:%%0%d.%df' % (n_msec+3, n_msec)
        else:
            pattern = r'%02d:%02d:%02d'
        if d == 0:
            return pattern % (h, m, s)
        return('%d days, ' + pattern) % (d, h, m, s)

    def Error(self, message=None, err=None):
        txt = 'Module: {}'.format(__name__)
        if message: txt += '\r\n{}'.format(message)
        if err: txt += '\r\nError: {}'.format(err)
        ProgramLog(txt, 'warning')

    #ModuleVersion
    def ModuleVersion(self):
        return __version__

