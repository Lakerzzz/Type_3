from extronlib import Version
from extronlib.system import Wait

@Wait(40)
def Start():
    import globals as gl
    import messagingSystem
    import config
    import clientGVE
    import gui
    import adminGUI
    import deviceTLP
    import deviceMatrix
    import deviceSwitcher
    import deviceDSP
    import deviceMonitor
    import deviceCodec
    import deviceMic
    import deviceParticipants
    @Wait(30)
    def startQR():
        import deviceQRCode
    for i in gl.LstTLP: gui.setSystemMenu(i, 'PageStart')

    gl.logEvent(Version())

