from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions
from selenium.common.exceptions import NoSuchWindowException,TimeoutException,NoSuchElementException
from PyQt6.QtWidgets import QWidget,QLabel,QVBoxLayout,QApplication,QLineEdit,QPushButton,QProgressDialog,QHBoxLayout,QFrame,QGraphicsOpacityEffect,QSizePolicy
from PyQt6.QtCore import Qt,QObject,pyqtSignal,QPropertyAnimation,QSize
from sys import argv
from time import sleep,perf_counter
from re import search
from os import _exit,path
from localstorage import CreateLocalstorageFile,getItem,load,LocalstorageFileExists,setItem,clear
from threading import Thread
from qframelesswindow import AcrylicWindow,WindowEffect
from pynput import keyboard

if not LocalstorageFileExists('storage.storage'):
   CreateLocalstorageFile('storage.storage','tromosm.gt.tc','tromosm7@gmail.com','tromosm.asx.ls')
load('storage.storage')

if not getItem('history'):
   setItem('history',['']*10)

if not getItem('firefoxpath'):
   print('Firefox profile is required to use this. Creating a new one is recommended. The profile must be unused when the app is active. Enter the profile path below.')
   print(fr'Eg: C:\Users\username\AppData\Roaming\Mozilla\Firefox\Profiles\7pyq6w2a.test_profile')
   while True:
      fpath=input('Firefox path : ')
      if path.exists(fpath):
         setItem('firefoxpath',fpath)
         break
      else:
         print('path is not valid')

FIREFOXPATH=getItem('firefoxpath')

app=QApplication(argv)

class Elements:
   simple="div.n6owBd.awi2gc"
   summary="div.n6owBd:nth-child(2)"
   captchafinder='[id="captcha-form"]'
class UIText:
   submitButton='submit'
class Window:
   width=0
   height=0
   
INNTRCAPTCHA=False
BROWSER=None
STATEIND=None
INNERDEBUG=False
TOTALCHARS=0
TOTALTASKS=7
CURRENTTASK=0
EVENCAPTURE_SEE=False
EVENTCAPTURE_FOCUS=False
EVENTCAPTURE_FOCUSLOOK=False
PROGRESSBAR=None
PROGRESSCURRENT=0
LASTPROGRESS=0
MAINSTATE='hidden'
KEYSTATE=0

def setTask(val):
   global CURRENTTASK,PROGRESSCURRENT,LASTPROGRESS
   if PROGRESSBAR:
       CURRENTTASK=val
       perc=(CURRENTTASK/TOTALTASKS)*100
       PROGRESSCURRENT=perc
       px=round(Window.width*(perc/100))
       if perc==100:
          perc=99
       if px>=Window.width-30:
          px=Window.width-30
       print(px)   
       print(perc)
       print(f'progress set to {perc} and {px}px | recieved {val} | window {Window.width}')
       if PROGRESSBAR.objectName()!='progress':
          PROGRESSBAR.setObjectName('progress')
       while PROGRESSBAR.width()<px:
          PROGRESSBAR.setFixedWidth(PROGRESSBAR.width()+1)
          sleep(0.005)
       LASTPROGRESS=px
   else:
      print('no progress bar to paint value')

class innrdebug(QWidget):
    def __init__(self,parent=None):
        super().__init__(parent)
        self.heading=QLabel()
        self.heading.setObjectName('heading')
        self.heading.setText('Debug panel')
        self.setMinimumHeight(300)
        self.mainlayout=QVBoxLayout(self)
        self.mainlayout.addWidget(self.heading)
        self.label=QLabel(self)

    def insert(self,text):
        self.label.setText(self.label.text()+'\n'+text)
        self.mainlayout.addWidget(self.label)

INNERDEBUGPANEL=innrdebug()

def printx(text):
   try:
       if INNERDEBUG and INNERDEBUGPANEL:
          INNERDEBUGPANEL.insert(str(text))
   except Exception as er:
      print(er)
   print(text)

class updateUI(QObject):
   setText=pyqtSignal(object,str)
   setWidth=pyqtSignal(object,str)
   setId=pyqtSignal(object,str)
   setOpacity=pyqtSignal(object,float)
   focus=pyqtSignal(object)
   activateWindow=pyqtSignal(object)

uiupdater=updateUI()
uiupdater.setText.connect(lambda widget,text: widget.setText(text))
uiupdater.setWidth.connect(lambda widget,width: widget.setFixedWidth(width))
uiupdater.setId.connect(lambda widget,name: widget.setObjectName(name))
uiupdater.setOpacity.connect(lambda widget,opacity: widget.setWindowOpacity(opacity))
uiupdater.focus.connect(lambda widget:widget.setFocus())

def activateWindow(widget:QWidget):
   widget.setParent(None)
   widget.showNormal()
   widget.raise_()
   widget.activateWindow()

uiupdater.activateWindow.connect(activateWindow)
def setState(state='nothing'):
    if STATEIND:
        uiupdater.setText.emit(STATEIND,f'state : {state}')
        printx(f'state set to : "{state}"')

def getBrowser(requestfor='<not found>'):
    global BROWSER,EVENCAPTURE_SEE
    if not BROWSER:
      setState('opening browser')
      printx(f'requested browser for {requestfor} is being opened...')
      SUCCESS=False
      main=None
      while not SUCCESS:
        try:
            options=webdriver.FirefoxOptions()
            # options.add_argument('-headless')
            options.add_argument('-profile')
            options.add_argument(FIREFOXPATH)
            options.set_preference('dom.webdriver.enabled',False)
            options.set_preference('useAutomationExtension',False)

            options.set_preference('dom.min_background_timeout_value',4)
            options.set_preference('dom.timeout.enable_budget_timer_throttling',False)
            options.set_preference('widget.windows.window_occlusion_tracking.enabled',False)
            options.set_preference('widget.windows.windows_occlusion_tracking.enabled',False)
            options.set_preference('widget.macos.native-context-menus',False)

            main=webdriver.Firefox(options=options)
            printx(f'requested browser for {requestfor} is ready for requests')
            main.minimize_window()
            BROWSER=main
            SUCCESS=True
        except NoSuchWindowException as er:

           setState('opening browser failed; retrying in 2s')
           printx(er)
           printx(f'error when opening browser for {requestfor} : retrying again in 2s')
           try:
              for window in BROWSER.window_handles:
                 main.switch_to(window)
                 main.close()
           except Exception as er:
               try:
                   BROWSER.close()
               except Exception as _:
                pass
               print(er)
               print('couldnt close all unresponsive windows.')
            
           sleep(2)
      if EVENCAPTURE_SEE:
         try:
             main.maximize_window()
         except Exception as er:
            pass
         EVENCAPTURE_SEE=False
      return main
    else:
      printx(f'requested browser for {requestfor} is already opened...')
      return BROWSER 


def getanswers(text,anwerbox,submitbutton,fullanswerbox):
    current=getItem('history')
    list(current).append(text)
    current=current[-10:]
    setItem('history',current)

    recieved=perf_counter()
    global INNTRCAPTCHA,TOTALCHARS,CURRENTTASK
    SUCCESSFUL=False
    TRY=0
    STATE='not started'

    while not SUCCESSFUL:
     TRY+=1
     try:
        setTask(1)
        setState(f'creating request (t{TRY})')
        getBrowser('search').get(f"https://www.google.com/search?udm=50&q={text}")
        getBrowser('focustrap').execute_script("""
// Source - https://stackoverflow.com/a/78864449
// Posted by woxxom
// Retrieved 2026-12-05, License - CC BY-SA 4.0

(() => {
  Object.defineProperty(Document.prototype, 'hidden', {get: () => false});
  
  for (const n of ['visibilitychange', 'webkitvisibilitychange', 'blur']) {
    window.addEventListener(n, stopEvent, true);
  }

  function stopEvent(evt) {
    evt.stopImmediatePropagation();
    evt.stopPropagation();
  }
})();

""")
        setTask(2)
        SUCCESSFUL=True
        
        ANSWERED=False
        while not ANSWERED:
            try:
               try:
                  captcha=getBrowser().find_element(by=By.CSS_SELECTOR,value=Elements.captchafinder)
                  if captcha:
                      if PROGRESSBAR:
                         PROGRESSBAR.setObjectName('progressstop')
                         PROGRESSBAR.update()
                      else:
                        print('no progress bar to paint red')
                      setState('waiting for captcha to be resolved by user')
                      INNTRCAPTCHA=True
                      printx('A captcha is blocking the request to google')
                      uiupdater.setText.emit(anwerbox,'A capcha is blocking the request to google. Please resolve the captcha to continue.')
                      uiupdater.setText.emit(submitbutton,'Resolve captcha')
                      return 
               except NoSuchElementException:
                   pass
               setState('waiting for reply')
               stillWaitin=True
               setTask(3)
               def updateTime():
                 seconds=30
                 while stillWaitin and seconds>0:
                    setState(f'waiting for reply (max:{seconds})')
                    seconds-=1
                    sleep(1)
               Thread(target=updateTime).start()
               if EVENTCAPTURE_FOCUS:
                  if EVENTCAPTURE_FOCUSLOOK:
                     getBrowser('manuallook').execute_script('document.documentElement.style.opacity=0')
                  getBrowser('manualfocus').maximize_window()
               simpleanswer=WebDriverWait(getBrowser('checkforresult'),30).until(
                expected_conditions.presence_of_all_elements_located((By.CSS_SELECTOR,Elements.simple))
               )
               if EVENTCAPTURE_FOCUS:
                  getBrowser('manualblur').minimize_window()
               
               setTask(5)
               stillWaitin=False
               if simpleanswer:
                   line=0
                #    for i in simpleanswer:
                    #   printx(i.text)
                    #   printx('\n')
                   ANSWERCHARS=0
                   FULL=''
                   ittr=0
                   ANSWERED=False
                   for answer in simpleanswer:#[0:2]:
                       ittr+=1
                       original=len(answer.text)
                       TOTALCHARS+=original
                       line+=1
                       final='.'.join(str(answer.text).split('.')[:-1])
                       hightlighted=search(r'\[Highlight start\](.*?)\[Highlight end\]',final)
                       if hightlighted:
                          printx(f'oneword : {hightlighted.group(0)}')
                       final=final.replace('[Highlight start]','<span style="background:#290080ff;border-radius:10px;">&nbsp;').replace('[Highlight end]','&nbsp;</span>')
                       final=final.strip().replace('\n',' ')
                       ANSWERCHARS+=len(final)
                       if not ANSWERED and ANSWERCHARS!=0:
                           setTask(6)
                           print(f'line:{line} set as short answer.{" answer may not be short." if line!=1 else ""}')
                           uiupdater.setText.emit(anwerbox,final)
                           ANSWERED=True
                    #    if line==1 and len(final)!=0:
                        #   anwerbox.setText(final)
                       printx(f'final ({line} [{original}=>{len(final)}]) : {final}')
                       FULL=FULL+final
                   uiupdater.setText.emit(fullanswerbox,FULL if FULL!='' else '<empty>')
                   printx('found')
                   if ANSWERCHARS!=0:
                       setState(f'reply was recieved (took {round(perf_counter()-recieved)} seconds | c{ANSWERCHARS})')               
                       printx(f'request was completed with {ANSWERCHARS} characters of answers')
                       ANSWERED=True 
                   else:
                      ANSWERED=False
                      setState(f'reply was empty; retrying. if this issue keeps repeating, try using "/focus" with the input. (c{ANSWERCHARS})')        
                      sleep(1)       
               else:
                  setState('no reply found (el)')
                  printx('no element found : waiting 1s')
                  
            except NoSuchElementException as er:
               printx(er)
               printx('couldnt find answer : waiting 2s')
               setState(f'no reply found (elr)')
               getBrowser('waitforanswerafterfail').implicitly_wait(2)

     except (NoSuchWindowException,TimeoutException):
        setState('error when reaching request (sel/webreq)')
        printx(f'error when reaching request : retrying ({TRY})')
     except Exception as er:
        printx(er)
        setState(f'unexpected error when reaching request. see logs (t{TRY})')
        printx(f'unexpected error when reaching chatgpt : retrying ({TRY})')
        if TRY>2:
            break
    done=perf_counter()
    printx(f'answer process took {round(done-recieved)} seconds.')
    setTask(7)

LASTCURRENTHISTORY=None
class maininput(QLineEdit):
   def __init__(self,parent=None):
      super().__init__(parent)
   def keyPressEvent(self,ev):
      global KEYSTATE,LASTCURRENTHISTORY
      key=ev.key()
      if key not in (Qt.Key.Key_Up,Qt.Key.Key_Down):
         LASTCURRENTHISTORY=self.parent().inputb.text()+ev.text()
         print(LASTCURRENTHISTORY)
      history=list(getItem('history'))
      if key==Qt.Key.Key_Up:
         if 1==1:
            localkeystate=KEYSTATE-1
            print(localkeystate)
            try:
               if history[-abs(localkeystate)]:
                  print(f'{repr(history[-abs(localkeystate)])} position : -{localkeystate}')
                  self.parent().inputb.setText(history[-abs(localkeystate)])
               else:
                  print(f'none {-abs(localkeystate)}')
               KEYSTATE-=1
            except IndexError:
               pass
      elif key==Qt.Key.Key_Down:
         localkeystate=KEYSTATE+1
         print(localkeystate)
         try:
            if localkeystate==0:
                  print(f'set : {LASTCURRENTHISTORY} ')
                  self.parent().inputb.setText(LASTCURRENTHISTORY)
            elif localkeystate<=10 and history[-abs(localkeystate)]:
                  print(f'{repr(history[-abs(localkeystate)])} position : -{localkeystate}')
                  self.parent().inputb.setText(history[-abs(localkeystate)])
            else:
               print('none')
            KEYSTATE+=1
         except IndexError:
            pass
      return super().keyPressEvent(ev)


class mainwidget(AcrylicWindow):#QWidget):
    def __init__(self,parent=None):
        super().__init__(parent)
        global STATEIND,PROGRESSBAR,MAINSTATE
        self.setWindowOpacity(0.0)
        MAINSTATE='hidden'
        self.setWindowTitle('ASX - Search assistant')
      #   self.windowEffect=WindowEffect(self)
        self.windowEffect.setAcrylicEffect(self.winId(),'00000010')
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.resize(self.width(),0)

        self.inputb=maininput()
        self.inputb.setFocus()
        self.inputb.setPlaceholderText('test....')
        self.submit=QPushButton(self)
        self.submit.setText(UIText.submitButton)
        self.submit.clicked.connect(self.onsubmit)
        self.inputb.returnPressed.connect(self.onsubmit)
        self.current=QLabel()
        self.current.setText('state : none')
        self.current.setObjectName('current')
        STATEIND=self.current
        
        #https://www.pythonguis.com/tutorials/pyqt6-animated-widgets/ 
      #   self.anim = QPropertyAnimation(self.submit, b"size")
      #   self.anim.setStartValue(self.submit.size())
      #   self.anim.setEndValue(QSize(250,180))
      #   self.anim.setDuration(1500)
      #   self.anim.start()
     
        self.answerlayout=QVBoxLayout()
        self.answer=QLabel()
        self.answer.setWordWrap(True)
        self.answer.setSizePolicy(QSizePolicy.Policy.Preferred,QSizePolicy.Policy.MinimumExpanding)
        self.resize(self.size())
        self.answerlayout.addWidget(self.answer)
        self.longanswer=QLabel()
        self.longanswer.setObjectName('fullanswer')
        self.longanswer.setMaximumWidth(300)
        self.longanswer.setWordWrap(True)
        self.longanswer.hide()
        self.answerlayout.addWidget(self.longanswer)
        layout=QVBoxLayout(self)
        self.inputlayout=QHBoxLayout()
        layout.addLayout(self.answerlayout)
        layout.addLayout(self.inputlayout)

        self.progress=QFrame()
        self.progress.setFixedWidth(1)
        self.progress.setFixedHeight(2)
        self.progress.setObjectName('progress')
        # self.progress=QProgressDialog()
        # self.progress.setRange(0,100)
        # self.progress.setValue(0)
        # self.progress.setCancelButton(None)
        PROGRESSBAR=self.progress

        self.longansweract=QPushButton()
        self.longansweract.setText('LONG')
        self.longansweract.setToolTip('toggle visibility of full answer')
        self.longansweract.setCheckable(True)
        self.longansweract.toggled.connect(self.longornot)
        layout.addWidget(self.longansweract)
        self.inputlayout.addWidget(self.inputb)
        self.inputlayout.addWidget(self.submit)
       
        layout.addWidget(self.current)
        layout.addWidget(self.progress)

    def keyPressEvent(self,ev):
       global MAINSTATE
       if ev.key()==Qt.Key.Key_Escape:
          self.hide()
          MAINSTATE='hidden'
          print('hidden by escape')
       return super().keyPressEvent(ev)
    
    def center(self):
      widg=self.frameGeometry()
      center=self.screen().availableGeometry().center()
      widg.moveCenter(center)
      self.move(widg.topLeft())

    def longornot(self,on):
       if on:
          self.longanswer.show()
       else:
          self.longanswer.hide()
       self.refreshSizes()

    def refreshSizes(self):
       if not hasattr(self,'longanswer') and not hasattr(self,'progress'):
          print('windows is not ready to redraw dynamic elements')
          return
       if hasattr(self,'longanswer'):
          self.longanswer.setMaximumWidth(self.contentsRect().width())
       if hasattr(self,'progress'):
          self.progress.setMaximumWidth(self.contentsRect().width()-1)
       val=PROGRESSCURRENT
       if PROGRESSCURRENT==100:
          val=99
       px=round(Window.width*(val/100))
       if px>=self.contentsRect().width()-30:
          px=self.contentsRect().width()-30
       if hasattr(self,'progress'):
          self.progress.setFixedWidth(px)
          print(f'progress was redrawn to {PROGRESSCURRENT}%=>{val}%  {px}px while window was {self.contentsRect().width()}')
        
       Window.width=self.contentsRect().width()
       Window.height=self.contentsRect().height()
       printx('dynamic sizes were redrawn')
        
    def resizeEvent(self, a0):
        super().resizeEvent(a0)
        self.refreshSizes()

    def onsubmit(self):
        global INNTRCAPTCHA,INNERDEBUG,EVENCAPTURE_SEE,EVENTCAPTURE_FOCUS,EVENTCAPTURE_FOCUSLOOK,MAINSTATE
        if INNTRCAPTCHA:
            printx('prompt clicked by user to solve captcha')
            getBrowser().maximize_window()
            self.submit.setText(UIText.submitButton)
            INNTRCAPTCHA=False
        else:
            orgreq=self.inputb.text()
            req=self.inputb.text()
            req=req.lower().strip()

            #nonblocking
            if '/see' in req:
                # getBrowser('command:see').maximize_window()
                EVENCAPTURE_SEE=True
                orgreq=orgreq.replace('/see','')
            if '/breakpanel' in req:
               INNERDEBUG=not INNERDEBUG
               if INNERDEBUGPANEL:
                  INNERDEBUGPANEL.show()
               orgreq=orgreq.replace('/breakpanel','')
               printx(f'inner_debug was set to {INNERDEBUG} ')
            if '/focus' in req or '/rfocus' in req:
               EVENTCAPTURE_FOCUS=True
               if '/focus' in req:
                  # EVENTCAPTURE_FOCUSLOOK=True
                  pass
               else:
                  EVENTCAPTURE_FOCUSLOOK=False
               orgreq=orgreq.replace('/focus','').replace('/rfocus','')
               print('command:focus set to True. Browser will flash everytime getanswer is called.')
            else:
               EVENTCAPTURE_FOCUS=False
            #blocking
            if req=='/sleep':
               if BROWSER:
                  getBrowser('command:close').close()
               self.setWindowOpacity(0.0)
               MAINSTATE='hidden'
            elif req in ('/close','/hide'):
               self.setWindowOpacity(0.0)
               MAINSTATE='hidden'
            elif req=='/forceclose':
               _exit(0)
            elif req=='/restartbrowser':
               if BROWSER:
                  getBrowser('command:restartbrowser|close').close()
               getBrowser('command:restartbrowser|open')
            elif req=='/clear':
               clear()
               setState('localstorage was cleared. restart app to take effect')
            else:
                if not '/mainthread' in req:
                    def __():
                        getanswers(orgreq,self.answer,self.submit,self.longanswer)
                    Thread(target=__).start()
                else:
                    printx('command:mainthread is active. running getanswers in main thread UI may become unresponsive.')
                    getanswers(orgreq,self.answer,self.submit,self.longanswer)

class alert(AcrylicWindow):
    def __init__(self,parent=None):
        super().__init__(parent)
        self.setObjectName('alert')
        self.windowEffect.setAcrylicEffect(self.winId(),'00000010')
        self.setMinimumWidth(self.height())
        self.resize(self.width(),0)
        self.heading=QLabel(self)
        self.heading.setText('<<heading>>')
        self.heading.setObjectName('heading')
        self.heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.text=QLabel(self)
        self.text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.text.setText('<<no text provided>>')
        self.ok=QPushButton(self)
        self.ok.setText('OK')
        self.ok.clicked.connect(self.closex)
        layout=QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addWidget(self.text)
        layout.addWidget(self.ok,alignment=Qt.AlignmentFlag.AlignRight)

        frame=self.frameGeometry()
        centr=self.screen().availableGeometry().center()
        frame.moveCenter(centr)
        self.move(frame.topLeft())

    def closex(self):
        self.close()

with open('styles.qss','r') as styles:
   app.setStyleSheet(styles.read())

widget=mainwidget()
widget.refreshSizes()
widget.show()
widget.center()
alertx=alert()
getBrowser('startup').minimize_window()
if not getItem('agree'):
    alertx.heading.setText('Google search history')
    alertx.text.setText('Search history will be tied to your google account because Google AI Search is being used.')
    alertx.ok.setText('understood')
    def agree():
        setItem('agree',True)
        printx(f'user understood the statement "{alertx.text.text()}".')
    alertx.ok.clicked.connect(agree)
    alertx.show()
 

def handlepress(key):
   global MAINSTATE
   if key==keyboard.Key.scroll_lock:
      if MAINSTATE=='hidden':
         print('showing widget')
         uiupdater.setOpacity.emit(widget,1.0)
         if not widget.inputb.hasFocus():
            uiupdater.focus.emit(widget.inputb)
         uiupdater.activateWindow.emit(widget)
         MAINSTATE='shown'
      else:
         print('hiding widget')
         uiupdater.setOpacity.emit(widget,0.0)
         MAINSTATE='hidden'
   else:
      print('no')
listener=keyboard.Listener(on_release=handlepress)
def startinthread():
   listener.start()
Thread(target=startinthread).start()
input('')