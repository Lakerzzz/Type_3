from extronlib import event
from extronlib.system import Clock, Wait
from extronlib.system import File

import globals as gl
from gui import createParticipantsPage
from gui import LstBtnParticipantsLabelRequest, LstBtnParticipantsLabelAnswer

def fadeButton(buttons):
    def steps(btn):
        Wait(0.3, lambda: btn.SetState(1))
        Wait(0.6, lambda: btn.SetState(2))
        Wait(0.9, lambda: btn.SetState(3))
    list(map(steps, buttons))

def checkModPartSetShowed():
    state = None
    for i in gl.systemMenu:
        if 'ModParticipantsSettings' in gl.systemMenu[i]['Mod']:
            state = True
    return state

def RequestEvent(command, value, qualifier):
    if checkModPartSetShowed():
        txt = value[:40] + '\r\n' + value[40:]
        for i in LstBtnParticipantsLabelRequest:
            i.SetText(txt)
            i.SetState(0)
        fadeButton(LstBtnParticipantsLabelRequest)

def AnswerEvent(command, value, qualifier):
    if checkModPartSetShowed():
        for i in LstBtnParticipantsLabelAnswer:
            i.SetText(value)
            i.SetState(0)
        fadeButton(LstBtnParticipantsLabelAnswer)

def ParticipantsStatus(command, value, qualifier):
    createParticipantsPage()

@event(gl.portParticipants, 'Log')
def ParticipantsLog(interface, command, data):
    if 'vcs' in gl.dctLogLevel and gl.dctLogLevel['vcs'] == 'on':
        gl.MessagingSystem.Send('Log: {} | {} | {}'.format(interface, command, data))
    if 'vcs' in gl.dctLogLevel and gl.dctLogLevel['vcs'] == 'write':
        gl.logEvent('Log: {} | {} | {}'.format(interface, command, data))

@event(gl.portParticipants, 'Error')
def ParticipantsError(interface, command, data):
    gl.logEvent('Error: {} | {} | {}'.format(interface, command, data))
    AnswerEvent(command, data, None)

gl.portParticipants.SubscribeStatus('Participants', None, ParticipantsStatus)
gl.portParticipants.SubscribeStatus('RequestEvent', None, RequestEvent)
gl.portParticipants.SubscribeStatus('AnswerEvent', None, AnswerEvent)

@event(gl.portJazzParticipants, 'Log')
def JazzParticipantsLog(interface, command, data):
    if 'jazz' in gl.dctLogLevel and gl.dctLogLevel['jazz'] == 'on':
        gl.MessagingSystem.Send('Log: {} | {} | {}'.format(interface, command, data))
    elif 'jazz' in gl.dctLogLevel and gl.dctLogLevel['jazz'] == 'write':
        gl.logEvent('Log: {} | {} | {}'.format(interface, command, data))

@event(gl.portJazzParticipants, 'Error')
def JazzParticipantsError(interface, command, data):
    gl.logEvent('Error: {} | {} | {}'.format(interface, command, data))
    AnswerEvent(command, data, None)
    if command == 'Participants':
        if data[:3] == '401' or data == '_jazzToken=None':
            Wait(0.5, GetJazzToken)

def TokenEvent(command, value, qualifier):
    gl.logEvent('portJazzParticipants', command, value, qualifier)

gl.portJazzParticipants.SubscribeStatus('Participants', None, ParticipantsStatus)
gl.portJazzParticipants.SubscribeStatus('RequestEvent', None, RequestEvent)
gl.portJazzParticipants.SubscribeStatus('AnswerEvent', None, AnswerEvent)
gl.portJazzParticipants.SubscribeStatus('RequestToken', None, TokenEvent)

def GetReqToken():
    msg = ''
    try:
        with File('token.txt', 'r') as f:
            gl.token = f.readline()
        msg = 'ReqToken: {}...{}'.format(gl.token[:3], gl.token[-3:])
    except Exception as e:
        msg = 'File "token.txt" failed to read: {}'.format(e)
        token = None
    gl.logEvent(msg)

def GetJazzToken():
    gl.portJazzParticipants.Set('RequestToken', gl.token)

def Initialize():
    GetReqToken()

gl.GetJazzToken = GetJazzToken

Initialize()

gl.logEvent('*** deviceParticipants ***')
