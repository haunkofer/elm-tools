#from _GCMConnection import GCMConnection
#from _GCMProjectArea import GCMProjectArea
from elm_tools._RMConfiguration import RMConfiguration
from elm_tools._RMArtifact import RMFolder
#from _ProductItem import VDMStructure
#from _ProductItem import VDMStructureMemberNode
from elm_tools._RDFDefinitions import *
from elm_tools.ELMUtilities import getIdentifierFromResourceUri,getHostUriFromResourceUri,normalizePvName,ResourceRequestResult
from urllib.parse import urlparse, unquote
from lxml import etree
 
from requests.exceptions import ConnectTimeout
 
#start Logging
#import logging
#import sys
#logger = logging.getLogger()
#logger.setLevel(logging.INFO)
#formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s', 
#                              '%m-%d-%Y %H:%M:%S')
#stdout_handler = logging.StreamHandler(sys.stdout)
#stdout_handler.setLevel(logging.DEBUG)
#stdout_handler.setFormatter(formatter)
#file_handler = logging.FileHandler('RMComponent.log')
#file_handler.setLevel(logging.INFO)
#file_handler.setFormatter(formatter)
#logger.addHandler(file_handler)
#logger.addHandler(stdout_handler)

#TBD move to RMConfiguration
class QueryCapability:
    def __init__(self):
        self.resource = None
        self.types = []
        self.title = None
        self.queryBase = None
 
 
class RMComponent:
    def __init__(self,componentUri=None, RMConnection=None):
        self.domain =  "RM"
        self.Id = None # e.g. 4607, should be mandatory
        self.identifier = None # internal identifier
        self.connected = False
        self.type = None
        self.title = None # "sample component 001", must be unique within a projectarea, should be mandatory
        self.uri = componentUri # https://rb-alm-02-t3.de.bosch.com/gc/component/4607, should be mandatory
        #self.globalUri = "" # globally unique uri, without any server or tool dependency, currently not used
        self.description = None # a meaningful optional description
        self.projectAreaName = None # Label
        self.projectAreaUri = None # projectareauri, should be mandatory
        self.serviceProviderXML = None # Describes (configuration dependant) serviceprovider: types, oslc query bases
        self.teamAreaUri = None
        self.accessContext = None
        self.archived = False
        self.creator = None # user uri
        self.created = None
        self.modified = None
        self.tags = [] # "tag1, tag2, tag3, tags/tag1, tags/tag2", all in lowercases, no spaces allowed
        # custom attributes
        self.pvName = None # pure::variants unique name
        self.pvRestriction = None # pure::variants restrition expression in pvScl
        self.pvConstraints = None
        self.pvVariants = None
        # custom links
        self.links = []
        # configurations
        self.configurationsUri = None # uri for fetching the componentsConfigurations
        self.configurationContextUri = None # context for searching queryBases and artifacts
        self.allConfigurations = {} # contains all configurations
        self.allConfigurationsLookup = {} # lookup name for resource uri
        self.configurationResources = [] # temp
        self.importantBaselineUriList = []
        self.latestBaselineUriList = []
        self.streams = {} # the components streams (variants and versions)
        self.baselines = {} # the components baselines (variants and versions)
        self.historyTreeRootNode = False
        self.queryCapabilitiesByConfiguration = {} # configurationUri : ConfigurationQueryCapabilities
        #self.personalStreams = []
        #self.orderedContributionList = [] # more a dictionary
        self.rawGraph = None
        self.initialized = False
        self.initialStreamUri = None
        self.RMConnection = RMConnection
        self.response = None # response from last server call
        
    def about(self):
        print("Id:", self.Id, type(self.Id))
        print("identifier:", self.identifier,type(self.identifier))
        print("title:",self.title,type(self.title))
        print("domain:", self.domain,type(self.domain))
        print("type:", self.type,type(self.type))
        print("uri:", self.uri,type(self.uri))
        print("initialized:", self.initialized, type(self.initialized))
        print("initialStreamUri:", self.initialStreamUri,type(self.initialStreamUri))
        print("configurationsUri:", self.configurationsUri,type(self.configurationsUri))
        print("allConfigurationsLookup:", len(self.allConfigurationsLookup), type(self.allConfigurationsLookup))
        print("allConfigurations:", len(self.allConfigurations), type(self.allConfigurations))
        print("configurationContextUri:", self.configurationContextUri, type(self.configurationContextUri))
        print("description:", self.description,type(self.description))
        print("projectAreaName:", self.projectAreaName,type(self.projectAreaName))
        print("projectAreaUri:", self.projectAreaUri,type(self.projectAreaUri))
        print("accessContext:", self.accessContext,type(self.accessContext))
        print("serviceProviderXML:", self.serviceProviderXML,type(self.serviceProviderXML))
        print("archived:", self.archived,type(self.archived))
        print("creator:", self.creator,type(self.identifier))
        print("created:", self.created,type(self.created))
        print("modified:", self.modified,type(self.modified))
        print("pvName:", self.pvName,type(self.pvName))
        print("pvRestriction:", self.pvRestriction,type(self.pvRestriction))
        print("pvConstraints:", self.pvConstraints,type(self.pvConstraints))
        print("pvVariants:", self.pvVariants,type(self.pvVariants))
        print("tags:", len(self.tags),type(self.tags))
        print("links:", len(self.links),type(self.links))
        print("streams:", len(self.streams),type(self.streams))
        print("baselines:", len(self.baselines),type(self.baselines))
        #print(self.personalStreams)
        #print(self.orderedContributionList)
        
    def getProperties(self):
        p = {}
        p.update({"domain" : str(self.domain)})
        #p.update({"resourceUri": str(self.resourceUri)})
        p.update({"Id": str(self.Id)})
        p.update({"identifier": str(self.identifier)})
        p.update({"title": str(self.title) })
        #p.update({"domain": str(self.domain) })
        p.update({"uri": str(self.uri) })
        p.update({"initialStreamUri": str(self.initialStreamUri) })
        p.update({"projectAreaUri": str(self.projectAreaUri)})
        p.update({"projectAreaName": str(self.projectAreaName) })
        #p.update({"accessControl": str(self.accessControl) })
        p.update({"creator": str(self.creator)})
        p.update({"created": str(self.created)})
        p.update({"modified": str(self.modified)})
        p.update({"initialized": str(self.initialized)})
        p.update({"connected": str(self.connected) })
        p.update({"streams": str(len(self.streams)) })
        p.update({"baselines": str(len(self.baselines)) })
        p.update({"serviceProviderXML": str(self.serviceProviderXML) })
        p.update({"archived": str(self.archived) })
        #p.update({"customUri": str(self.customUri) })
        return p
        
    def connect(self, RMConnection, configurationContextUri=None):
        myRequestResponse = ResourceRequestResult()
        self.RMConnection = RMConnection
        self.configurationContextUri = configurationContextUri
        if (self.uri != None):
            self.connected = True
            componentUri = str(self.uri)
            myRequestResponse.text = f"RMComponent: Connecting to: {componentUri}\r\n"
            myRequestResponse.text = f"RMComponent: ConfigurationContextUri: {self.configurationContextUri}\r\n"
            myFetchRequestResponse = self._fetchRMComponentFromUri(componentUri)
            if  myFetchRequestResponse.success:
                myRequestResponse.success = True
                myRequestResponse.text = myRequestResponse.text + myFetchRequestResponse.text
                myRequestResponse.status = myFetchRequestResponse.status
            else:
                myRequestResponse.success = False
                myRequestResponse.status = myFetchRequestResponse.status
                myRequestResponse.text = f"RMComponent: Error connecting component: {componentUri} : {myFetchRequestResponse.status}\r\n"
                myRequestResponse.text = myRequestResponse.text + myFetchRequestResponse.text
        return myRequestResponse
    
    def _fetchRMComponentFromUri(self,componentUri):
        # get cmponent, but do not colletct configurations
        myFetchResponse = ResourceRequestResult()
        if self.connected:
            myFetchResponse.success = False
            #print("Already Connected")
            #print(f"RMComponent: Fetching RM Component from Uri: {componentUri}")
            #logger.info(f"RMComponent: Fetching RM Component from Uri: {componentUri}")
            myFetchResponse.text = f"RMComponent: _fetchRMComponentFromUri: {componentUri}\r\n"
            try:
                self.response = self.RMConnection.session.get(componentUri,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies,timeout=(3,10))
            except ConnectTimeout:
                print("Timeout: fetching component from Uri")
            
            myFetchResponse.status = self.response.status_code
            #print(self.response.status_code) # Debug 
            #print(self.response.text) # Debug 
            if (self.response.status_code == 200):
                self.initialized = True
                myFetchResponse.success = True
                self.uri = str(componentUri)
                #print(self.res.text) # Debug'
                c = urlparse(componentUri)
                splittedPath = c.path.split('/')
                #print(splittedPath[1])
                self.domain = 'Unknown'
                domain = str(splittedPath[1])
                if (domain == 'gc'):
                    self.domain = "GCM"
                if (domain == 'rm'):
                    self.domain = 'RM'
                if (domain == 'qm'):
                    self.domain = 'QM'
                if (domain == 'am'):
                    self.domain = 'AM'
                if (domain == 'dm'):
                    self.domain = 'DM'
                if (domain == 'ccm'):
                    self.domain = 'CCM'
                g = rdflib.Graph()
                g = g.parse(data=self.response.text,format='application/rdf+xml')
                self.rawGraph = g
                self.Id = str(g.value(URIRef(componentUri),OSLC.shortId))
                #self.Id = rawGraph.value(URIRef(componentUri),OSLC.shortId).toPython()
                self.identifier = str(g.value(URIRef(componentUri),DCTERMS.identifier))
                self.title = g.value(URIRef(componentUri),DCTERMS.title)
                self.type = str(g.value(URIRef(componentUri),RDF.type))
                self.configurationsUri = str(g.value(URIRef(componentUri),OSLC_CONFIG.configurations))
                self.serviceProviderXML = g.value(URIRef(componentUri), OSLC.serviceProvider)
                self.projectAreaUri = str(g.value(URIRef(componentUri),PROCESS.projectArea))
                self.description = str(g.value(URIRef(componentUri),DCTERMS.description))
                self.modified = str(g.value(URIRef(componentUri),DCTERMS.modified))
                self.creator = str(g.value(URIRef(componentUri),DCTERMS.creator))
                self.created = str(g.value(URIRef(componentUri),DCTERMS.created))
                self.accessContext = str(g.value(URIRef(componentUri), OSLC_ACC.accessContext))
                if (self.domain == "RM"):
                    if (self.configurationsUri == None):
                        if(self.uri != None):
                            self.configurationsUri = self.uri + "/configurations"
                            myFetchResponse.text = myFetchResponse.text + f"Setting ConfigurationsUri: {self.configurationsUri}\r\n"
                    if (self.configurationsUri != None):
                        myFetchResponse.text = myFetchResponse.text + "Configurations Uri found: {self.configurationsUri}\r\n"
            else:
                myFetchResponse.text = f"Error connecting component: {componentUri} : {self.response.text}"
                myFetchResponse.success = False
        else:
            myFetchResponse.success = False
            myFetchResponse.text = "Not Connected"
            
        return myFetchResponse
    
    

    # fetch a list of all configuration uris and store them in
    # self.configurationResources list
    def fetchShallowRMComponentConfigurations(self):
        myFetchResponse = ResourceRequestResult()
        rmComponentConfigurations = self.configurationsUri
        try:
            self.response = self.RMConnection.session.get(rmComponentConfigurations,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies,timeout=(3,10))
        except ConnectTimeout:
            print("Timeout: fetching shallow component configurations")
        
        myFetchResponse.status = self.response.status_code
        if (self.response.status_code == 200):
            myFetchResponse.success = True
            myFetchResponse.text = self.response.text
            #print(self.response.status_code)
            #print(self.response.text)
            g = rdflib.Graph()
            g.parse(data=self.response.text,format='application/rdf+xml')
            #print(len(g))
            #componentConfigurations = {}
            myConfigurations= []
            for resourceUri, p, member in g.triples((None,  RDFS.member, None)):
                #print(f"{resourceUri} {p} {member}")
                #print(status)
                self.configurationResources.append(str(member))
            # quick and dirty
            #print(len(self.configurationResources))
            if (len(self.configurationResources) == 1):
                self.initialStreamUri = self.configurationResources[0]
                #print(self.initialStreamUri)
        return myFetchResponse

    def fetchRMStreamConfigurations(self):
        myFetchResponse = ResourceRequestResult()
        #fetch all configuration uris
        if len(self.configurationResources) == 0: # try to fetch all existing configurations for this component
            myFetchResponse = self.fetchShallowRMComponentConfigurations()
            print(f"Collected {len(self.configurationResources)} configuration uris")
        else:
            print(f"Component {self.title} already has {len(self.configurationResources)} configurations")
            
        # now there should be at least one configuration (initial stream)
        if len(self.configurationResources) > 0: # have at least one configuration
            #print(f"Component {self.title} has {len(self.configurationResources)} configurations")
            myFetchResponse.appendText(f"Component {self.title} has {len(self.configurationResources)} configurations")
            for configurationUri in self.configurationResources:
                #quick test
                parseResult = urlparse(configurationUri)
                pathParts = parseResult.path.split("/")
                configurationType = pathParts[len(pathParts)-2]
                if configurationType == "stream":
                    myFetchResponse.appendText(20*"-")
                    myStreamConfiguration = RMConfiguration(configurationUri,self.RMConnection)
                    #myStreamConfiguration.about()
                    myConnectResponse = ResourceRequestResult()
                    #myConnectResponse = myStreamConfiguration.connect(str(configurationUri),self.RMConnection)
                    myConnectResponse = myStreamConfiguration.connect()
                    #print(myConnectResponse.status)
                    if myConnectResponse.success:
                        myFetchConfigurationResponse = ResourceRequestResult()
                        myFetchConfigurationResponse = myStreamConfiguration.fetchRMConfiguration()
                        #print(myFetchConfigurationResponse.status)
                        #print(myFetchConfigurationResponse.text)
                        if myFetchConfigurationResponse.success:
                            #myStreamConfiguration.about()
                            if myStreamConfiguration.type == "http://open-services.net/ns/config#Stream": # just to be sure
                                message = f"Stream: {myStreamConfiguration.title}"
                                myFetchResponse.appendText(message)
                                if myStreamConfiguration.wasDerivedFrom == None: # Initial Stream, all other streams must have set this value
                                    self.initialStreamUri = str(configurationUri)
                                    message = f"InitialStreamUri: {self.initialStreamUri}"
                                    myFetchResponse.appendText(message)
                                else: # stream has a parent baseline
                                    self.importantBaselineUriList.append(str(myStreamConfiguration.wasDerivedFrom))
                                    message = f"Stream {configurationUri} wasDerivedFrom Baseline: {str(myStreamConfiguration.wasDerivedFrom)}"
                                    myFetchResponse.appendText(message)
                                
                            else:
                                # This should not happen! or its initial stream ??
                                #message = f"Error: Stream uri-type mismatch {configurationUri} {myStreamConfiguration.type}"
                                self.initialStreamUri = str(configurationUri)
                                message = f"InitialStreamUri: {self.initialStreamUri}"
                                myFetchResponse.appendText(message)
                                
                            self.streams.update({str(configurationUri):myStreamConfiguration})
                        else:
                            message = f"Error fetching stream configuration from {configurationUri}"
                            myFetchResponse.appendText(message)
                    else:
                        message = f"Error: connecting with {configurationUri}"
                        myFetchResponse.appendText(message)
                else:
                    pass # is baseline
                    #print(configurationType)
            
        return myFetchResponse

    def fetchRMBaselineConfigurations(self):
        myFetchResponse = ResourceRequestResult()
        if len(self.configurationResources) == 0: # try to fetch all configurations for this component
            myFetchResponse = self.fetchShallowRMComponentConfigurations()
            print(f"Collected {len(self.configurationResources)} configuration uris")
        else:
            print(f"Component {self.title} already has {len(self.configurationResources)} configurations")
            
        if len(self.configurationResources) > 0: # have at least one configuration
            #print(f"Component {self.title} has {len(self.configurationResources)} configurations")
            myFetchResponse.appendText(f"Component {self.title} has {len(self.configurationResources)} configurations")
            for configurationUri in self.configurationResources:
                #quick test
                parseResult = urlparse(configurationUri)
                pathParts = parseResult.path.split("/")
                configurationType = pathParts[len(pathParts)-2]
                if configurationType == "baseline":
                    myFetchResponse.appendText(20*"-")
                    myBaselineConfiguration = RMConfiguration(configurationUri,self.RMConnection)
                    #myBaselineConfiguration.about()
                    myConnectResponse = ResourceRequestResult()
                    #myConnectResponse = myBaselineConfiguration.connect(str(configurationUri),self.RMConnection)
                    myConnectResponse = myBaselineConfiguration.connect()
                    #print(myConnectResponse.status)
                    if myConnectResponse.success:
                        myFetchConfigurationResponse = ResourceRequestResult()
                        myFetchConfigurationResponse = myBaselineConfiguration.fetchRMConfiguration()
                        #print(myFetchConfigurationResponse.status)
                        if myFetchConfigurationResponse.success:
                            #myBaselineConfiguration.about()
                            if myBaselineConfiguration.type == "http://open-services.net/ns/config#Baseline": # just to be sure
                                message = f"Baseline: {myBaselineConfiguration.title}"
                                myFetchResponse.appendText(message)
                                if myBaselineConfiguration.wasDerivedFrom == None: # this should not happen for RM, but possible for GCM
                                    message = f"Error: Baseline {configurationUri} must have a stream where it wasDerivedFrom"
                                    myFetchResponse.appendText(message)
                                else: # baseline has a parent stream
                                    message = f"Baseline {configurationUri} wasDerivedFrom Stream: {str(myBaselineConfiguration.wasDerivedFrom)}"
                                    myFetchResponse.appendText(message)
                                
                            else:
                                # This should not happen!
                                message = f"Error: Baseline uri-type mismatch {configurationUri} {myBaselineConfiguration.type} {myBaselineConfiguration.title}"
                                myFetchResponse.appendText(message)
                            
                            self.baselines.update({str(configurationUri):myBaselineConfiguration})
                        else:
                            message = f"Error fetching baseline configuration from {configurationUri}"
                            myFetchResponse.appendText(message)
                    else:
                        message = f"Error: connecting with {configurationUri}"
                        myFetchResponse.appendText(message)
                else:
                    pass # is stream, ignore
                    #print(configurationType)
                    
        return myFetchResponse
    
    def fetchRMComponentConfigurations(self):
        myFetchResponse = ResourceRequestResult()
        myFetchResponse.startRecording()
        rmComponentConfigurations = self.configurationsUri
        try:
            self.response = self.RMConnection.session.get(rmComponentConfigurations,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies,timeout=(3,10))
        except ConnectTimeout:
            print("Timeout: fetching full component configurations")
        
        
        myFetchResponse.status = self.response.status_code
        myFetchResponse.text = self.response.text
        if (self.response.status_code == 200):
            myFetchResponse.success = True
            g = rdflib.Graph()
            g.parse(data=self.response.text,format='application/rdf+xml')
            #print(len(g))
            #componentConfigurations = {}
            myConfigurations = []
            for compConfgs, p, configuration in g.triples((None,  None, None)):
                #print(f"{compConfgs} has configuration {configuration}")
                myConfigurations.append(str(configuration))
                myConfiguration = RMConfiguration(str(configuration),self.RMConnection)
                #myConfiguration.connect(str(configuration), self.RMConnection) # connect and populate attributes
                myConfiguration.connect() # connect and populate attributes
                self.allConfigurations.update({str(configuration):myConfiguration})
                myQueryCapabilities = myConfiguration.queryCapabilities
                if myQueryCapabilities != None:
                    self.queryCapabilitiesByConfiguration.update({str(configuration):myQueryCapabilities})
                #myConfiguration.fetchRMConfiguration(str(configuration))
                # assuming success!
            #quick and dirty, tbd
            if (len(myConfigurations) == 1):
                self.initialStreamUri = myConfigurations[0]
                #print(self.initialStreamUri)
        else:
            myFetchResponse.success = False
            
            
        myFetchResponse.appendText(f"Component {self.title} has {len(self.allConfigurations)} configurations")
        if (len(self.allConfigurations) > 0):
            for uri, myRMConfiguration in self.allConfigurations.items():
                #print(uri, myRMConfiguration)
                myConfigurationTitle = myRMConfiguration.title
                if (myConfigurationTitle != None):
                    #print(myRMConfiguration.type)
                    self.allConfigurationsLookup.update({str(uri):str(myConfigurationTitle)})
                    # streams do not have a baselineOfStream value, only baselines do
                    if (str(myRMConfiguration.baselineOfStream) == "None"): # Note this is a string!
                        #print("Stream")
                        self.streams.update({str(uri):myRMConfiguration})
                    else:
                        #print("Baseline")
                        self.baselines.update({str(uri):myRMConfiguration})
        myFetchResponse.stopRecording()                
        return myFetchResponse

    
    def initializeTypeSystem(self, typeSystemSourceConfigurationUri):
        myInitResult = ResourceRequestResult()
        if self.initialized:
            myInitResult.appendText(f"Component is already initialized: {self.title}")
            #print(f"Component is already initialized: {self.title}")
        else:
            #typeSystemSourceConfigurationUri = self.sourceUriForTypeSystemImport
            typeSystemTargetConfigurationUri = self.initialStreamUri
            typeImportUri = self.RMConnection.hostUri + "/rm/type-import-sessions"
            myInitResult.appendText("Performing a type system import using:")
            myInitResult.appendText(f"SourceConfiguration: {typeSystemSourceConfigurationUri}")
            myInitResult.appendText(f"TargetConfiguration: {typeSystemTargetConfigurationUri}")
            myInitResult.appendText(f"TypeImportUri: {typeImportUri}")
            
            # create the RDF body with the source and target configurations
            content = f"""<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:types="http://www.ibm.com/xmlns/rdm/types/">
                            <types:TypeSystemCopySession>
                                <types:target rdf:resource="{typeSystemTargetConfigurationUri}"/>
                                <types:source rdf:resource="{typeSystemSourceConfigurationUri}"/>
                            </types:TypeSystemCopySession>
                        </rdf:RDF>"""
            myInitResult.appendText(f"Content: {content}")

            gImportTypeSystem = Graph()
            gImportTypeSystem.parse(data=content,format='application/rdf+xml')
            #gImportTypeSystem.serialize(format='application/rdf+xml')
            self.response = self.RMConnection.session.post(typeImportUri, allow_redirects=True, data=gImportTypeSystem.serialize(format='application/rdf+xml'), verify=False, cookies=self.RMConnection.session.cookies)
            if self.response.status_code == 202: 
                myInitResult.appendText(f"Successfully initialized: {self.title}")
                myInitResult.success = True
                self.initialized = True
            else:
                myInitResult.appendText(f"Failed to initialize RM Component: {self.title}")
                myInitResult.success = False
                self.initialized = False
            myInitResult.status = self.response.status_code
            myInitResult.appendText(f"Status code: {self.response.status_code}")
            myInitResult.appendText(f"Status Message: {self.response.text}")

        return myInitResult
    
    def showComponentBaselines(self):
        if self.baselines != None:
            for b in self.baselines:
                print(b.uri)
                b.about()
                #streamBaselines = []
                #baselineUri = streamUri + "/baselines"
                #print(baselineUri)
                #streamBaselines = self.fetchGCMComponentConfigurationsFromUri(baselineUri)
                #if streamBaselines != None:
                #    for b in streamBaselines:
                #        print(b.uri)
                #        self.baselines.append(b)
                
    def showComponentStreams(self):
        if self.streams != None:
            for s in self.streams:
                streamUri = s.uri
                print(s.uri)
                s.about()
                #streamBaselines = []
                #baselineUri = streamUri + "/baselines"
                #print(baselineUri)
                #streamBaselines = self.fetchGCMComponentConfigurationsFromUri(baselineUri)
                #if streamBaselines != None:
                #    for b in streamBaselines:
                #        print(b.uri)
                #        self.baselines.append(b)
    """
    # TBD    
    def fetchComponentHistory(self):
        myContributionsDict = self.allConfigurations
        ParentLookUp = {}
        componentUri = str(self.uri)
        for k,v in myContributionsDict.items(): # Must be sorted!
            if v.wasDerivedFrom == None:
                #print(k, type(k), v.wasDerivedFrom, type(v.wasDerivedFrom))
                rootMemberNode = VDMStructureMemberNode(str(k))
                rootMemberNode.productItemComponentUri = componentUri
                ParentLookUp.update({str(k):rootMemberNode})
            else:
                parentKey = str(v.wasDerivedFrom)
                childNodeKey = str(k)
                #print(k, type(k), parentKey, type(parentKey))
                parentNode = ParentLookUp[parentKey]
                myChildNode = VDMStructureMemberNode(childNodeKey,parentNode)
                myChildNode.productItemComponentUri = componentUri
                # Update lookupDict with new node item
                ParentLookUp.update({childNodeKey:myChildNode})
        self.historyTreeRootNode = rootMemberNode
        return
    # TBD move to RMConfiguration !
    def fetchQueryCapabilities_(self,configurationContext):
        if (self.serviceProviderXML == None):
            print("No serviceProviderXML")
        else:
            if (self.serviceProviderXML != "None"):
                componentServiceProvider = self.serviceProviderXML
                
                print(f"RMComponent: Fetch QueryCapabilities for Component: {self.title} uding ConfigurationContext {configurationContext}")
                self.RMConnection.setConfigurationContextHeader(configurationContext)
                self.response = self.RMConnection.session.get(componentServiceProvider,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies)
                g = rdflib.Graph()
                g.parse(data=self.response.text,format='application/rdf+xml')
                QCs = {}
                qc_titles={}
                qc_qeryBases = {}
                qc_types = {}
                qc_components = {}
                myQC = QueryCapability()
                for qc, p, o in g.triples((None,  None, OSLC.QueryCapability)):
                    for s, p, qcTitle in g.triples((qc,  DCTERMS.title, None)):
                        #print(f"{s} {p} {qcTitle}")
                        qc_titles.update({qc:str(qcTitle)})
                    myTypes = []
                    for s, p, qcType in g.triples((qc,  OSLC.resourceType, None)):
                        #print(f"{s} {p} {qcType}")
                        myTypes.append(str(qcType))
                        qc_types.update({qc:myTypes})
                    for s, p, qcQB in g.triples((qc,  OSLC.queryBase, None)):
                        #print(f"{s} {p} {qcQB}")
                        qc_qeryBases.update({qc:str(qcQB)})
                    for s, p, qcComponent in g.triples((qc,  OSLC_CONFIG.component, None)):
                        #print(f"{s} {p} {qcComponent}")
                        qc_components.update({qc:str(qcComponent)})
                        
                for k in qc_titles.keys():
                    for myType in qc_types[k]:
                        myQC = QueryCapability()
                        myQC.title = str(qc_titles[k])
                        myQC.queryBase = str(qc_qeryBases[k])
                        myQC.type = str(myType)
                        self.queryCapabilitiesByConfiguration.update({str(myType):myQC})
                
    def fetchQueryCapabilities__(self):
        if (self.serviceProviderXML == None):
            print("No serviceProviderXML")
        else:
            if (self.serviceProviderXML != "None"):
                componentServiceProvider = self.serviceProviderXML
                self.response = self.RMConnection.session.get(componentServiceProvider,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies)
                #g = rdflib.Graph()
                #g.parse(data=self.response.text,format='application/rdf+xml')
                xmlRoot = etree.fromstring(self.response.content)
                #queryBaseLookup= {}
                queryBase=None
                for el in xmlRoot.findall(".//{http://open-services.net/ns/core#}QueryCapability"):
                    if el.tag == '{http://open-services.net/ns/core#}QueryCapability':
                        for childElement in el.iter("*"):
                            qc = QueryCapability()
                            #for tags in el.tags:
                            #print(childElement, childElement.tag ,childElement.text)
                           if childElement.tag == "{http://purl.org/dc/terms/}title":
                                print(childElement.text)
                                qc.title = str(childElement.text)
                                #print(len(attributes),attributes[0])
                            if childElement.tag == "{http://open-services.net/ns/config#}component":
                                #print(childElement.tag,)
                                component=childElement.attrib.get("{http://www.w3.org/1999/02/22-rdf-syntax-ns#}resource")
                                print(childElement.attrib.get("{http://www.w3.org/1999/02/22-rdf-syntax-ns#}resource"))
                                qc.resource = str(component)
                            if childElement.tag == "{http://open-services.net/ns/core#}queryBase":
                                print(childElement.tag)
                                print(childElement.attrib.get("{http://www.w3.org/1999/02/22-rdf-syntax-ns#}resource"))
                                queryBase=childElement.attrib.get("{http://www.w3.org/1999/02/22-rdf-syntax-ns#}resource")
                                qc.queryBase = str(queryBase)
                            if childElement.tag == "{http://open-services.net/ns/core#}resourceType":
                                print(childElement.tag)
                                print(childElement.attrib.get("{http://www.w3.org/1999/02/22-rdf-syntax-ns#}resource"))
                                resourceType=childElement.attrib.get("{http://www.w3.org/1999/02/22-rdf-syntax-ns#}resource")
                                qc.type = str(resourceType)
                            if (queryBase != None):
                                queryBase = unquote(queryBase)
                                qc.queryBase = str(queryBase)
                                self.queryCapabilities.update({resourceType:qc})
        return self
    """
