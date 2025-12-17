# does not work currently
from urllib.parse import urlparse
import time

def getIdentifierFromResourceUri(resourceUri):
    parseResult = urlparse(resourceUri)
    pathParts = parseResult.path.split("/")
    identifier = pathParts[len(pathParts)-1]
    return identifier

def getHostUriFromResourceUri(resourceUri):
    parseResult = urlparse(resourceUri)
    hostUri = parseResult.scheme + "://" + parseResult.netloc
    return hostUri

def normalizePvName(pvName):
    if (pvName != None):
        pvName = str(pvName)
        pvName = pvName.replace(" ","_")
        pvName = pvName.replace("-","_")
        pvName = pvName.replace("!","_")
        pvName = pvName.replace(".","_")
        pvName = pvName.replace("(","_")
        pvName = pvName.replace(")","_")
        pvName = pvName.replace("[","_")
        pvName = pvName.replace("]","_")
        pvName = pvName.replace("{","_")
        pvName = pvName.replace("}","_")
        pvName = pvName.replace(":","_")
        pvName = pvName.replace(".","_")
        pvName = pvName.replace("%","_")
        pvName = pvName.replace("/","_")
        pvName = pvName.replace("&","_")
        pvName = pvName.replace("§","_")
        pvName = pvName.replace("$","_")
        pvName = pvName.replace("?","_")
        pvName = pvName.replace("+","_")
        #print(newPvName)
        return pvName
    
    
class ELMUtilities:
    def __init__(self):
        pass
        
class ResourceRequestResult:
    def __init__(self):
        self.success = False
        #self.prompt = None
        self.status = 0
        self.text = ""
        self.formCheck = False
        self.startTimeSeconds = time.time()
        self.endTimeSeconds = 0
        self.runTimeSeconds = 0
        self.authCheckRequired = False
        self.response= None

        
    def appendText(self, message):
        self.text = self.text + f"{str(message)}\r\n"
        
    def startRecording(self):
        self.startTimeSeconds = time.time()
        
    def stopRecording(self):
        self.endTimeSeconds = time.time()
        self.runTimeSeconds = self.endTimeSeconds - self.startTimeSeconds
        
    def getlapTime(self):
        myTime = time.time()
        self.runTimeSeconds = myTime - self.startTimeSeconds
        
    def getRunTime(self):
        return self.runTimeSeconds
    
    def getRecordedStartTime(self):
        localStartTime = time.ctime(self.startTimeSeconds)
        
    def getRecordedEndTime(self):
        localEndTime = time.ctime(self.endTimeSeconds)
        
        
        
       
