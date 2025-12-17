#from _GCMConnection import GCMConnection
#from _GCMProjectArea import GCMProjectArea

from elm_tools.RMUtilities import primaryTextXML2FormatedText
from elm_tools.RMUtilities import buildModuleQueryString
from elm_tools.RMUtilities import fetchRMModulesFromOslcArtifactQuery
from elm_tools.RMUtilities import RMArtifactNode

from elm_tools.ELMUtilities import ResourceRequestResult,normalizePvName
from elm_tools._RMConnection import RMConnection
from elm_tools._RMComponent import RMComponent, QueryCapability
from elm_tools._RMConfiguration import RMConfiguration
from elm_tools._RMArtifact import RMResource, RMRequirement, RMModule, RMFolder, RMViewDefinition, RMReqIFDefinition, RMViewDefinition
#from elm_tools._RMApp import AnalysisTool
#from elm_tools._ProductItem import VDMStructure
#from elm_tools._ProductItem import VDMStructureMemberNode
from elm_tools._RDFDefinitions import *
from urllib.parse import urlparse
#
from anytree import Node, AnyNode, RenderTree
from anytree import NodeMixin

from lxml import etree
import lxml as ET

import openpyxl as xl
from openpyxl import Workbook
 
import time
#start Logging
import logging
import sys
 
from requests.exceptions import ConnectTimeout
 
logger = logging.getLogger()
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s', 
                              '%m-%d-%Y %H:%M:%S')
#stdout_handler = logging.StreamHandler(sys.stdout)
#stdout_handler.setLevel(logging.DEBUG)
#stdout_handler.setFormatter(formatter)
file_handler = logging.FileHandler('./logs/RMTools.log')
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)
#logger.addHandler(stdout_handler)
class RMTool:
    def __init__(self, RMConnection, projectAreaName=None,componentName=None,configurationContext=None):
        self.RMConnection = RMConnection
        self.requestResponse = None
        self.response = None
        self.lastResponseText = None
        self.serviceProviders = {}
        self.serviceProviderLookup = {}
        self.projectAreasLookup = {}
        self.folderLookup = {}
        self.moduleLookup = {}
        self.projectAreaName = projectAreaName
        self.componentName = componentName
        self.projectAreaUri = None
        self.projectArea = None
        
        self.componentContainers = {} # one container for each project area, uri, RMComponent
        self.componentLookup = {} # uri, name
        self.activeProjectArea = projectAreaName
        self.activeComponent = None # component in work
        self.activeComponentName = componentName # component in work
        self.activeLocalConfigurationContext = configurationContext
        #self.RMComponentServiceProviderXML = None 
        #self.RMComponentConfigurationsUri = None # uri to query for configurations for RMComponent
        #self.initialStreamUri = None # the initial stream of RMComponent
        self.configurationContextUri = configurationContext # the configurationContextUri for RMComponent
        self.sourceUriForTypeSystemImport = None
        
        self.oslcFolderQueryBase = None
        self.oslcArtifactQueryBase = None
        self.oslcViewDefinitionQueryBase = None
        self.oslcReqIFDefinitionQueryBase = None
        self.navFolders = {}
        self.requirementResources = {}
        self.requirementModuleCollections = {}
        self.requirementViewCollections = {}
        self.requirementReqIFCollections = {}
        self.rawArtifactCollection = {}
        
        #from Connection, we can get all all providers
        # looking for "rm:projectAreas"
        #for label, rootservice in self.RMConnection.rootServices.items():
        #    print(label, rootservice)
        
        # fetch serviceproviders/projectareas
        #self.RMConnection.fetchServiceProviders()
        self.serviceProviderLookup = self.RMConnection.serviceProviderLookup
        self.projectAreasLookup = self.RMConnection.projectAreas
        myProjectAreaLookupResponse = ResourceRequestResult()
        # for current projectarea, get all (disconnected) RMComponents
        myProjectAreaLookupResponse = self._initializeProjectAreaLookup()
        #print(myProjectAreaLookupResponse.status)
        #print(myProjectAreaLookupResponse.success)
        # debug
        #myProjectAreaLookupResponse.success = True
        self.requestResponse = myProjectAreaLookupResponse
        print(f"ProjectAreaLookup: { myProjectAreaLookupResponse.success}")
        if myProjectAreaLookupResponse.success:
            myComponentLookupResponse = ResourceRequestResult()
            myComponentLookupResponse = self._initializeComponentLookup()
            self.requestResponse = myComponentLookupResponse
            print(f"ComponentLookUp: { myComponentLookupResponse.success}")
            if myComponentLookupResponse.success:
                if self.RMComponent.configurationsUri == None:
                    logger.error(f"No configurationsUri found for {self.componentName}")
                else:
                    self.RMComponentConfigurationsUri = self.RMComponent.configurationsUri
                    # fetch all configurations for component
                    # or
                    # set a specific configuration in configurationContext
                    if self.configurationContextUri == None:
                        print("Do not have a configuration context set")
                        myConnectResponse = ResourceRequestResult()
                        myConnectResponse = self.RMComponent.connect(self.RMConnection)
                        
                        print(myConnectResponse.success)
                        print(myConnectResponse.status)
                        print(myConnectResponse.text)
                        if myConnectResponse.success:
                            myFetchResponse = ResourceRequestResult()
                            myFetchResponse = self.RMComponent.fetchShallowRMComponentConfigurations()
                        
                        """
                        logger.info(f"Component {str(self.RMComponent.title)} has baselines:")
                        for u,b in self.RMComponent.baselines.items():
                            print(b.title, u)
                            logger.info(f"{b.title} {u}")
                        logger.info(f"Component {str(self.RMComponent.title)} has streams:")
                        for u,s in self.RMComponent.streams.items():
                            print(s.title, u)
                            logger.info(f"{s.title} {u}")
                        raise SystemExit(f"Error: Empty ConfigurationContext for {self.componentName} in {self.projectAreaName}")
                        """
                    else:
                        try:
                            self.requestResponse = self.RMComponent.connect(self.RMConnection, self.configurationContextUri )
                        except ConnectTimeout:
                            print('Request has timed out')
                        print(self.requestResponse.status)
                        #print(self.requestResponse.success)
                        #print(self.requestResponse.text)
                        self.projectArea.connect(self.RMConnection, self.configurationContextUri)
                        # TBD for each projectArea
                        self.componentContainers = self.projectArea.componentContainers
                        #print(f"Project area has {len(self.projectArea.componentContainers)} component containers")
                        logger.info(f"RMTools is set to use Component {str(self.RMComponent.title)}")
                        logger.info(f"RMTools is set to use ConfigurationContext {str(self.configurationContextUri)}")
                        myRMContextConfiguration = RMConfiguration(self.configurationContextUri,self.RMConnection)
                        myRMContextConfiguration.connect(self.RMConnection,self.configurationContextUri,)
                        self.RMComponent.queryCapabilitiesByConfiguration.update({str(self.configurationContextUri): myRMContextConfiguration.queryCapabilities })
                        myConfigurationQueryCapabilities = self.RMComponent.queryCapabilitiesByConfiguration
                        logger.info(f"QueryCapabilities for component {self.RMComponent.title}: {len(myConfigurationQueryCapabilities)}")
                        if len(myConfigurationQueryCapabilities) > 0:
                            for conf, capabilities in myConfigurationQueryCapabilities.items():
                                if conf == self.configurationContextUri:
                                    for t, qc in capabilities.items():
                                        #print(t, qc.title, qc.queryBase)
                                        if (t == "http://jazz.net/ns/rm/navigation#folder"):
                                            self.oslcFolderQueryBase = qc.queryBase
                                        if (t == "http://open-services.net/ns/rm#Requirement"): # same s for RequirementCollections
                                            self.oslcArtifactQueryBase = qc.queryBase   
                                        if (t == "http://jazz.net/ns/rm/dng/view#View"):
                                            self.oslcViewDefinitionQueryBase = qc.queryBase 
                                        if (t == "http://jazz.net/ns/rm/dng/reqif#ReqIFDefinition"):
                                            self.oslcReqIFDefinitionQueryBase = qc.queryBase 
                        
                        logger.info(f"RMTool: Current FolderQueryBase for component ({self.RMComponent.title}): {self.oslcFolderQueryBase}")
                        logger.info(f"RMTool: Current ArtifactQueryBase for component ({self.RMComponent.title}): {self.oslcArtifactQueryBase}")
                        logger.info(f"RMTool: Current ViewDefinitionQueryBase for component ({self.RMComponent.title}): {self.oslcViewDefinitionQueryBase}")
                        logger.info(f"RMTool: Current ReqIFDefinitionQueryBase for component ({self.RMComponent.title}): {self.oslcReqIFDefinitionQueryBase}")
                        logger.info(f"RMTool: ConfigurationContext for component ({self.RMComponent.title}): {self.configurationContextUri}")
                        #print(f"RMTool: Current FolderQueryBase for component ({self.RMComponent.title}): {self.oslcFolderQueryBase}")
                        #print(f"RMTool: Current ArtifactQueryBase for component ({self.RMComponent.title}): {self.oslcArtifactQueryBase}")
                        #print(f"RMTool: Current ViewDefinitionQueryBase for component ({self.RMComponent.title}): {self.oslcViewDefinitionQueryBase}")
                        #print(f"RMTool: Current ReqIFDefinitionQueryBase for component ({self.RMComponent.title}): {self.oslcReqIFDefinitionQueryBase}")
                        #print(f"RMTool: ConfigurationContext for component ({self.RMComponent.title}): {self.configurationContextUri}")
                        
                        myAnalysisTool = AnalysisTool(self.oslcFolderQueryBase, self.configurationContextUri, self.RMComponent, self.RMConnection)
                        myAnalysisTool.getFolders()
                        myAnalysisTool.renderFolderTree()
                        myAnalysisTool.renderFolderTree("resourceUri")
                        myFolderLookup = myAnalysisTool.lookupFolders
                        for k,i in myFolderLookup.items():
                            self.folderLookup.update({k:i})
        if self.RMConnection is None:
            pass
            print(f"No RMConnection ProjectArea: {self.RMConnection.projectAreaName}")
        else:
            print(f"Connection ProjectArea: {self.RMConnection.projectAreaName}")
            #self.activeProjectArea = self.RMConnection.projectArea
        """        
        if self.componentName == None:
            raise SystemExit(f"Please provide a component name for {self.projectAreaName}!")
        else:
            # Add components to RMTools components
            for u,t in self.projectArea.componentLookup.items():
                #print(u,t)
                self.componentLookup.update({u:t})
            for ct,cmp in self.projectArea.componentContainers.items():
                #print(type(ct),type(cmp))
                self.componentContainers.update({ct:cmp})
                
            # myContainers = myProjectArea.componentContainers
            for ldpContainer, components in self.componentContainers.items():
                print(ldpContainer)
                logger.info(f"Components found: {len(components)}")
                for u, c in components.items():
                    logger.info(f"Uri: {u} Title: {c.title} serviceProviderXML: {c.serviceProviderXML}")
                    if (str(c.title) == str(self.componentName)):
                        self.RMComponent = c
                        logger.info(f"RMTool is set to work on Component: ({self.RMComponent.title})")
            
            
            for cUri, cName in self.componentLookup.items():
                print(cUri, type(cUri),type(cName), cName, self.componentName)
                if str(self.componentName) == str(cName):
                    logger.info(f"Using component {self.componentName}")
                    self.RMComponent = RMComponent(str(cUri),self.RMConnection)
                    #self.RMComponent.connect(self.RMConnection)
            if self.RMComponent == None:
                raise SystemExit(f"Error: Component name {self.componentName} not found in component list for {self.projectAreaName}") 
            """    
 
 
 
        
        """                     
        #self.projectArea.fetchComponents()
        
        # Add components to RMTools components
        for u,t in self.projectArea.componentLookup.items():
            #print(u,t)
            self.componentLookup.update({u:t})
        for ct,cmp in self.projectArea.componentContainers.items():
            #print(type(ct),type(cmp))
            self.componentContainers.update({ct:cmp})
        
        if self.componentName == None:
            logger.error(f"Error: RMTool is missing componentName")
            raise SystemExit
        else:
            #myContainers = myProjectArea.componentContainers
            for ldpContainer, components in self.componentContainers.items():
                #print(ldpContainer)
                logger.info(f"Components found: {len(components)}")
                for u, c in components.items():
                    logger.info(f"Uri: {u} Title: {c.title} serviceProviderXML: {c.serviceProviderXML}")
                    if (str(c.title) == str(self.componentName)):
                        self.RMComponent = c
                        logger.info(f"RMTool is set to work on Component: ({self.RMComponent.title})")
        
        """                     
                             

        
        #self.RMComponent.connect(self.RMConnection, self.configurationContextUri)
        
        """
        for u,conf in self.RMComponent.allConfigurations.items():
            #print(u, conf.title, conf.type, conf.wasDerivedFrom, conf.created)
            #print(conf.serviceProviderXML)
            if(conf.wasDerivedFrom == "None"):
                self.initialStreamUri = u
                logger.info(f"RMTool is set to use Initial Stream: {self.initialStreamUri}")
                if self.configurationContextUri == None:
                    self.configurationContextUri = self.initialStreamUri
        """
 
                            
 
        
 
    
    
    def _initializeComponentLookup(self):
        myResponse = ResourceRequestResult()
        myCResponse = ResourceRequestResult()
        if self.componentName == None:
            myResponse.success = False
            myResponse.text = f"Please provide a component name for {self.RMConnection.hostUri}!"
            #logger.info(f"No component name provided for { logger.info} {self.RMConnection.hostUri} !")
            #raise SystemExit(f"Please provide a project area name for {self.RMConnection.hostUri}!")
            return myResponse
        else: # component name provided, check validity
            myResponse.text = f"Fetching RMComponents: {self.RMConnection.hostUri}!\n\r"
            for cUri, cName in self.projectArea.componentLookup.items():
                #print(f"Component {cName}  Component uri: {cUri}")
                #logger.info(f"Component {cName}  Component uri: {cUri}")
                #print(paUri, pa.title)
                myResponse.text = f"Connecting Components: \n\r"
                if str(cName) == str(self.componentName):
                    self.RMComponent = RMComponent(str(cUri), self.RMConnection)
                    myCResponse = self.RMComponent.connect(self.RMConnection)
                    myResponse.text = myResponse.text + f"Component {cName} {str(myCResponse.status)} {str(myCResponse.success)} \n\r"
                    #print(str(self.RMComponent.configurationsUri))
            if self.RMComponent == None:
                myResponse.success = False
                myResponse.text = myResponse.text + f"Error: Invalid component name {self.componentName} provided, no matching component found in project area {self.projectAreaName} found!"
                return myResponse
            else:
                myResponse.success = True
                #print(f"RMTool is set to use RMComponent: {self.componentName}")
                myResponse.text = myResponse.text + f"RMTool is set to use RMComponent: {self.componentName}\r\n"
                return myResponse
        
    def _initializeProjectAreaLookup(self):
        myResponse = ResourceRequestResult()
        if self.projectAreaName == None:
            for pa, name in self.RMConnection.projectAreas.items():
                myResponse.text = f"Please provide a project area name for {self.RMConnection.hostUri}!\r\n"
                myResponse.text = myResponse.text + f"Project area {name} {pa}\r\n"
                #print(pa,name)
                #logger.error("Error: Missing projectAreaName!!")
                #logger.error(f"Please provide a project area name for {self.RMConnection.hostUri}!")
            #raise SystemExit(f"Please provide a project area name for {self.RMConnection.hostUri}!")
            myResponse.success = False
            return myResponse
        
        else: # project are name provided, check validity
            for paUri, pa in self.projectAreasLookup.items():
                #print(paUri, pa.title)
                if str(pa.title) == str(self.projectAreaName):
                    #self.projectArea = self.projectAreasLookup[paUri]
                    self.projectArea = pa
                    self.projectAreaUri = paUri
                    
            if (self.projectArea == None): # invalid projectArea name provided
                #logger.error(f"Error: Invalid project area name {self.projectAreaName} provided, no matching project area was found!")
                myResponse.success = False
                myResponse.text = f"Error: Invalid project area name {self.projectAreaName} provided, no matching project area was found!"
                return myResponse
                #raise SystemExit(f"Please provide a valid project area name for {self.RMConnection.hostUri}!")
            else:
                myResponse.success = True
                myResponse.text = f"RMTool is set to use project area: {self.projectArea.title} {type(self.projectArea)}\n\r"
                #logger.info(f"RMTool is set to use project area: {self.projectAreaName}")
                self.projectArea.fetchDisconnetedComponents()
                myResponse.text = myResponse.text + f"Fetching componentList for {self.projectAreaName}"
                for cUri, cName in self.projectArea.componentLookup.items():
                    #print(f"Component {cName}  Component uri: {cUri}")
                    #logger.info(f"Component {cName}  Component uri: {cUri}")
                    myResponse.text = myResponse.text + f"LookupItem: Component {cName}  Component uri: {cUri}\r\n"
                return myResponse

    def fetchSimpleOSLCQueryResources(self, oslcQuery, contextConfiguationUri=None,):
        seconds_start = time.time()
        local_start_time = time.ctime(seconds_start)
        #logger.info(f"Started at {local_start_time}")
        #logger.info(len(requirementResources))
        print(f"Started at {local_start_time}")
        myResponse = ResourceRequestResult()
        myResponse.text = f"RMTool: Fetching raw resources (resourceUris only) from { oslcQuery }\r\n"
        myResponse.text = myResponse.text + f"ConfigurationContext: { str(contextConfiguationUri) }\r\n"

        self.RMConnection.setConfigurationContextHeader(contextConfiguationUri)
        # clear existing data
        self.requirementResources = {}
        self.requirementViewCollections = {}
        self.requirementModuleCollections = {}

        try:
            self.response = self.RMConnection.session.get(oslcQuery,allow_redirects=True,
                                                          verify=False,
                                                          cookies=self.RMConnection.session.cookies,timeout=(3,120)) 
        except ConnectTimeout:
            print('Request has timed out fetching raw resources')

        myResponse.status = self.response.status_code
        myResponse.text = myResponse.text + self.response.text
        if self.response.status_code == 200:
            myResponse.success = True
            myResponse.response = self.response

            g = rdflib.Graph()
            g.parse(data=self.response.text,format='application/rdf+xml')

            for responseInfo, p, info in g.triples((None,  None, OSLC.ResponseInfo)):
                #print(responseInfo)
                resultString = str(g.value(URIRef(responseInfo),DCTERMS.title))
                nextPageUri = str(g.value(URIRef(responseInfo),OSLC.nextPage))
                #results = resultString.split(":")
                #result = results[1].strip()
                myResponse.text = myResponse.text + f"Items found: {resultString}"
                print(f"Items found: {resultString}")
                myResponse.text = myResponse.text +f"Next page: {nextPageUri}"

            for resource, p, member in g.triples((None,  None, OSLC_RM.Requirement)):
                #print(f"{s} {p} {member}")
                r = RMResource(str(resource))
                self.requirementResources.update({str(resource):r})

            for resource, p, member in g.triples((None,  None, OSLC_RM.RequirementCollection )):
                #logger.info(f"{resource} {p} {member}")
                o = urlparse(resource)
                #print(o.path)
                if ("materializedviews") in o.path:
                    myResponse.text = myResponse.text + f"oslcCollection is a View {resource}\r\n"
                    myView = RMViewDefinition(str(resource))
                    self.requirementViewCollections.update({str(resource):myView})
                else:
                    myResponse.text = myResponse.text + f"oslcCollection {resource} is a Module\rr\n"
                    rc = RMModule(str(resource))
                    self.requirementModuleCollections.update({str(resource):rc})


                    
        seconds_end = time.time()
        seconds_running = seconds_end - seconds_start
        #logger.info(f"Running for {seconds_running} seconds")
        local_end_time = time.ctime(seconds_end)
        #logger.info(f"Finished at {local_end_time}")
        print("100%")
        print(f"Running for {seconds_running} seconds")
        print(f"Finished at {local_end_time}")
        return myResponse
    
    def fetchPagedOSLCQueryResources(self, oslcQuery, contextConfiguationUri=None,):
        seconds_start = time.time()
        local_start_time = time.ctime(seconds_start)
        #logger.info(f"Started at {local_start_time}")
        #logger.info(len(requirementResources))
        print(f"Started at {local_start_time}")
        myResponse = ResourceRequestResult()
        myResponse.text = f"RMTool: Fetching raw resources (resourceUris only) from { oslcQuery }\r\n"
        myResponse.text = myResponse.text + f"ConfigurationContext: { str(contextConfiguationUri) }\r\n"
        
        if self.oslcArtifactQueryBase == None:
            #logger.error(f"oslcArtifactQueryBase is empty")
            myResponse.sucess = False
            myResponse.text = myResponse.text +  f"oslcArtifactQueryBase is empty\r\n"
        else:
            if contextConfiguationUri == None:
                contextConfiguationUri = self.configurationContextUri
                if contextConfiguationUri == None:
                    myResponse.text = myResponse.text + f"No configuration context"
                    return myResponse
   
            self.RMConnection.setConfigurationContextHeader(contextConfiguationUri)
            # clear existing data
            self.requirementResources = {}
            self.requirementViewCollections = {}
            self.requirementModuleCollections = {}
            
            #self.response = myConnection.session.get(oslcArtifactQueryBase,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies)
            pagesize = 100
            paging = "&oslc.paging=true&oslc.pageSize=" + str(pagesize) + "&pageno="
            page = 1
            pagedUrl = oslcQuery + paging + str(page)
            myResponse.text = myResponse.text +  f"paging oslcArtifactQueryBase {pagedUrl}\r\n"
            try:
                self.response = self.RMConnection.session.get(pagedUrl,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies,timeout=(3,120)) 
            except ConnectTimeout:
                print('Request has timed out fetching raw resources')
            
            myResponse.status = self.response.status_code
            myResponse.text = myResponse.text + self.response.text
            if self.response.status_code == 200:
                myResponse.success = True
 
                g = rdflib.Graph()
                g.parse(data=self.response.text,format='application/rdf+xml')
 
                for responseInfo, p, info in g.triples((None,  None, OSLC.ResponseInfo)):
                    #print(responseInfo)
                    resultString = str(g.value(URIRef(responseInfo),DCTERMS.title))
                    nextPageUri = str(g.value(URIRef(responseInfo),OSLC.nextPage))
                    #results = resultString.split(":")
                    #result = results[1].strip()
                    myResponse.text = myResponse.text + f"Items found: {resultString}"
                    print(f"Items found: {resultString}")
                    myResponse.text = myResponse.text +f"Next page: {nextPageUri}"
                    
                for resource, p, member in g.triples((None,  None, OSLC_RM.Requirement)):
                    #print(f"{s} {p} {member}")
                    r = RMResource(str(resource))
                    self.requirementResources.update({str(resource):r})
 
                for resource, p, member in g.triples((None,  None, OSLC_RM.RequirementCollection )):
                    #logger.info(f"{resource} {p} {member}")
                    o = urlparse(resource)
                    #print(o.path)
                    if ("materializedviews") in o.path:
                        myResponse.text = myResponse.text + f"oslcCollection is a View {resource}\r\n"
                        myView = RMViewDefinition(str(resource))
                        self.requirementViewCollections.update({str(resource):myView})
                    else:
                        myResponse.text = myResponse.text + f"oslcCollection {resource} is a Module\rr\n"
                        rc = RMModule(str(resource))
                        self.requirementModuleCollections.update({str(resource):rc})
 
                np = self._getNextPageUrl(g)
                print("New pages:")
                print(np)
                if (np != None): # We have a next page
                    while (np != None):
                        page = page + 1
                        myResponse.text = myResponse.text + f"Next page: {page}\r\n"
                        pagedUrl = oslcQuery + paging + str(page)  # the next page to fetch
                        try:
                            self.response = self.RMConnection.session.get(pagedUrl,
                                                                          allow_redirects=True,
                                                                          verify=False,
                                                                          cookies=self.RMConnection.session.cookies,
                                                                          timeout=(3,30))
                        except ConnectTimeout:
                            print('Request has timed out fetching raw resources')
                        
                        g = rdflib.Graph()
                        g.parse(data=self.response.text,format='application/rdf+xml')
                        np = self._getNextPageUrl(g)
                        print(np)
                        for resource, p, member in g.triples((None,  None, OSLC_RM.Requirement)):
                            #print(f"{s} {p} {member}")
                            r = RMResource(str(resource))
                            self.requirementResources.update({str(resource):r})
                        for resource, p, member in g.triples((None,  None, OSLC_RM.RequirementCollection )):
                            myResponse.text = myResponse.text + f"{resource} {p} {member}\r\n"
                            o = urlparse(resource)
                            #print(o.path)
                            if ("materializedviews") in o.path:
                                myResponse.text = myResponse.text + f"oslcCollection is a View {resource}\r\n"
                                mv = RMViewDefinition(str(resource))
                                self.requirementViewCollections.update({str(resource):mv})
                            else:
                                myResponse.text = myResponse.text + f"oslcCollection {resource} is a Module\r\n"
                                rc = RMModule(str(resource))
                                self.requirementModuleCollections.update({str(resource):rc})
                    #print(np)
                    
        seconds_end = time.time()
        seconds_running = seconds_end - seconds_start
        #logger.info(f"Running for {seconds_running} seconds")
        local_end_time = time.ctime(seconds_end)
        #logger.info(f"Finished at {local_end_time}")
        print("100%")
        print(f"Running for {seconds_running} seconds")
        print(f"Finished at {local_end_time}")
        return myResponse

    def fetchRawResources(self, oslcArtifactQueryBase, contextConfiguationUri=None,):
        seconds_start = time.time()
        local_start_time = time.ctime(seconds_start)
        #logger.info(f"Started at {local_start_time}")
        #logger.info(len(requirementResources))
        print(f"Started at {local_start_time}")
        myResponse = ResourceRequestResult()
        myResponse.text = f"RMTool: Fetching raw resources (resourceUris only) from { oslcArtifactQueryBase }\r\n"
        myResponse.text = myResponse.text + f"ConfigurationContext: { str(contextConfiguationUri) }\r\n"
        
        if self.oslcArtifactQueryBase == None:
            #logger.error(f"oslcArtifactQueryBase is empty")
            myResponse.sucess = False
            myResponse.text = myResponse.text +  f"oslcArtifactQueryBase is empty\r\n"
        else:
            if contextConfiguationUri == None:
                contextConfiguationUri = self.configurationContextUri
                if contextConfiguationUri == None:
                    myResponse.text = myResponse.text + f"No configuration context"
                    return myResponse
   
            self.RMConnection.setConfigurationContextHeader(contextConfiguationUri)
            
            #self.response = myConnection.session.get(oslcArtifactQueryBase,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies)
            pagesize = 100
            paging = "&oslc.paging=true&oslc.pageSize=" + str(pagesize) + "&pageno="
            page = 1
            pagedUrl = oslcArtifactQueryBase + paging + str(page)
            myResponse.text = myResponse.text +  f"paging oslcArtifactQueryBase {pagedUrl}\r\n"
            try:
                self.response = self.RMConnection.session.get(pagedUrl,
                                                              allow_redirects=True,
                                                              verify=False,
                                                              cookies=self.
                                                              RMConnection.session.cookies,
                                                              timeout=(3,120)) 
                #myResponse.response = self.RMConnection.getAuthCheck(pagedUrl,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies,timeout=(3,120)) 
            except ConnectTimeout:
                print('Request has timed out fetching raw resources')
            
            myResponse.status = self.response.status_code
            myResponse.text = myResponse.text + self.response.text
            if self.response.status_code == 200:
                myResponse.success = True
 
                g = rdflib.Graph()
                g.parse(data=self.response.text,format='application/rdf+xml')
 
                for responseInfo, p, info in g.triples((None,  None, OSLC.ResponseInfo)):
                    #print(responseInfo)
                    resultString = str(g.value(URIRef(responseInfo),DCTERMS.title))
                    nextPageUri = str(g.value(URIRef(responseInfo),OSLC.nextPage))
                    #results = resultString.split(":")
                    #result = results[1].strip()
                    myResponse.text = myResponse.text + f"Items found: {resultString}"
                    print(f"Items found: {resultString}")
                    myResponse.text = myResponse.text +f"Next page: {nextPageUri}"
                    
                for resource, p, member in g.triples((None,  None, OSLC_RM.Requirement)):
                    #print(f"{s} {p} {member}")
                    r = RMResource(str(resource))
                    self.requirementResources.update({str(resource):r})
 
                for resource, p, member in g.triples((None,  None, OSLC_RM.RequirementCollection )):
                    #logger.info(f"{resource} {p} {member}")
                    o = urlparse(resource)
                    #print(o.path)
                    if ("materializedviews") in o.path:
                        myResponse.text = myResponse.text + f"oslcCollection is a View {resource}\r\n"
                        myView = RMViewDefinition(str(resource))
                        self.requirementViewCollections.update({str(resource):myView})
                    else:
                        myResponse.text = myResponse.text + f"oslcCollection {resource} is a Module\rr\n"
                        rc = RMModule(str(resource))
                        self.requirementModuleCollections.update({str(resource):rc})
 
                np = self._getNextPageUrl(g)
                print("New pages:")
                print(np)
                if (np != None): # We have a next page
                    while (np != None):
                        page = page + 1
                        myResponse.text = myResponse.text + f"Next page: {page}\r\n"
                        pagedUrl = oslcArtifactQueryBase + paging + str(page)  # the next page to fetch
                        try:
                            self.response = self.RMConnection.session.get(pagedUrl,
                                                                          allow_redirects=True,
                                                                          verify=False,
                                                                          cookies=self.RMConnection.session.cookies,
                                                                          timeout=(3,30))
                        except ConnectTimeout:
                            print('Request has timed out fetching raw resources')
                        
                        g = rdflib.Graph()
                        g.parse(data=self.response.text,format='application/rdf+xml')
                        np = self._getNextPageUrl(g)
                        print(np)
                        for resource, p, member in g.triples((None,  None, OSLC_RM.Requirement)):
                            #print(f"{s} {p} {member}")
                            r = RMResource(str(resource))
                            self.requirementResources.update({str(resource):r})
                        for resource, p, member in g.triples((None,  None, OSLC_RM.RequirementCollection )):
                            myResponse.text = myResponse.text + f"{resource} {p} {member}\r\n"
                            o = urlparse(resource)
                            #print(o.path)
                            if ("materializedviews") in o.path:
                                myResponse.text = myResponse.text + f"oslcCollection is a View {resource}\r\n"
                                mv = RMViewDefinition(str(resource))
                                self.requirementViewCollections.update({str(resource):mv})
                            else:
                                myResponse.text = myResponse.text + f"oslcCollection {resource} is a Module\r\n"
                                rc = RMModule(str(resource))
                                self.requirementModuleCollections.update({str(resource):rc})
                    #print(np)
            else:
                print()
        seconds_end = time.time()
        seconds_running = seconds_end - seconds_start
        #logger.info(f"Running for {seconds_running} seconds")
        local_end_time = time.ctime(seconds_end)
        #logger.info(f"Finished at {local_end_time}")
        print("100%")
        print(f"Running for {seconds_running} seconds")
        print(f"Finished at {local_end_time}")
        return myResponse
        
    # outdated -> transferred to RMUtilities
    def _fetchRMModulesFromOslcArtifactQuery(self, oslcQueryString, localConfiguration):

        # set context
        self.RMConnection.setConfigurationContextHeader(localConfiguration)
        # clear target dictionary
        self.requirementModuleCollections = {}

        try:
            self.response = self.RMConnection.session.get(oslcQueryString,
                                                          allow_redirects=True,
                                                          verify=False,
                                                          cookies=self.RMConnection.session.cookies,
                                                          timeout=(3,120)) 
        except ConnectTimeout:
            print('Request has timed out fetching raw resources')
        
        myResponse = ResourceRequestResult()
        #print(r.response.text)
        if self.response.status_code == 200:
            myResponse.success = True
            g = rdflib.Graph()
            g.parse(data=self.response.text,format='application/rdf+xml')
            #print(len(g))
            
            members=[]
            moduleList=[]
            for memberResourceUri, p, o in g.triples((None, None, OSLC_RM.RequirementCollection)):
                #print(f"{s} {p} {o}")
                #print()
                #print(f"{s} ")
                members.append(memberResourceUri)
            for m in members:
                #print(m)
                title = str(g.value(URIRef(m),DCTERMS.title))
                rmType = str(g.value(URIRef(m),RMTYPES.ArtifactFormat ))
                componentUri = str(g.value(URIRef(m),OSLC_CONFIG.component ))
                instanceShape = str(g.value(URIRef(m),OSLC.instanceShape))
                contributor = str(g.value(URIRef(m),DCTERMS.contributor))
                identifier = str(g.value(URIRef(m),DCTERMS.identifier))
                navParent = str(g.value(URIRef(m),NAV.parent))
                accessControl = str(g.value(URIRef(m),ACP.accessControl))
                #print(title, viewType)
                #print(componentUri)
                if rmType == "http://jazz.net/ns/rm#Module":
                    myRMModule = RMModule(m)
                    myRMModule.identifier = identifier
                    myRMModule.title = title
                    myRMModule.component = componentUri
                    myRMModule.artifactFormat = rmType
                    myRMModule.instanceShape = instanceShape
                    myRMModule.navParent = navParent
                    myRMModule.accessControl = accessControl
                    myRMModule.contributor= contributor
                    moduleList.append(myRMModule)
                    self.requirementModuleCollections.update({m:myRMModule})
        return myRMModule, #moduleList,myResponse
        
    def printHeaders(self):
        if self.RMConnection.connected:
            #print(self.session.cookies)
            for h in self.RMConnection.session.headers:
                print(h,self.RMConnection.session.headers[h])
        else:
            print("No headers to print")
            
    def fetchRequirementResource_(self,resourceUri, contextConfiguationUri=None):
        
        # Note: Thisis hardcoded, must be changed: xmlns:j.0="http://addemonstrator.com/"
        #This is the user defined RDF uri for the satiesfied Link type
        J_0 = rdflib.Namespace("http://addemonstrator.com/")
    
        headers_oslc_2_0 = {'Accept': 'application/xml',
                    'OSLC-Core-Version': '2.0',
                    'Content-Type': 'application/xml; charset=utf-8',
                    #'Configuration-Context': str(contextConfiguationUri)
                   }
        print("fetchRequirementResource")
        print(resourceUri)
    
        if (contextConfiguationUri != None):
            self.RMConnection.setConfigurationContextHeader(contextConfiguationUri)
            headers_oslc_2_0 = {'Accept': 'application/xml',
                    'OSLC-Core-Version': '2.0',
                    'Content-Type': 'application/xml; charset=utf-8',
                    'Configuration-Context': str(contextConfiguationUri)
                   }
        response = self.RMConnection.session.get(resourceUri,
                                              allow_redirects=True,
                                              headers=headers_oslc_2_0,
                                              verify=False,
                                              cookies=self.RMConnection.session.cookies,
                                              timeout=(3,30))
        #self.RMConnection.printResponseHeaders()
        # Maintenance
        lastResponseText = response.text
        print(response.text)
        
        
        g = rdflib.Graph()
        g.parse(data=response.text,format='application/rdf+xml')
        #print(len(g))
        #self.RMResource = RMResource(str(resourceUri))
        self.RMResource = RMResource(str(resourceUri))
        rmTypes = {}
    
        # Multiple Instances possible
        types = []
        for t in g.objects(None,RDF.type):
            #print(t)
            types.append(str(t))
        for t in types:
            #print(t)
            if t == "http://open-services.net/ns/rm#Requirement":
                #print("rm found")
                self.RMResource.oslcType = "http://open-services.net/ns/rm#Requirement"
            if t == "http://jazz.net/ns/rm#Text":
                #print("text found")
                self.RMResource.dngSubType = "text" # should evaluate instance shape
            if t == "http://www.w3.org/1999/02/22-rdf-syntax-ns#Statement":
                #print("link found")
                pass
            if t == "http://jazz.net/ns/rm#WrapperResource": # oslc or dng type? - should evaluate instance shape
                #print("file(image) found")
                self.RMResource.dngSubType = "file"
                #self.RMResource.dngType = 
        titles = []
        for t in g.objects(None,DCTERMS.title):
            #print(str(t))
            titles.append(str(t))
            if len(titles) == 1:
                pass
            else:
                myTitle = ""
                for t in titles:
                    myTitle = myTitle + t
                    
        # satisfies Links
        
        #print("Process Links:")
        #print("Satisfies Links:")
        satisfiesLinks = {}
        for link in g.objects(None, J_0.satisfies):
            #print(link)
            satisfiesLinks.update({str(link) : str(J_0.satisfies) })
        self.RMResource.links.update({"satisfies" : satisfiesLinks })
        #print()
        #for resourceUri, p, o in g.triples((None,  None, None)):
        #for resourceUri, p, o in g.triples((None,  J_0.satisfies, None)):
            #print(f"{resourceUri} {p} {o}")
            #pass
        
        #for resourceUri, p, o in g.triples((resourceUri,  None, None)):
            #print(f"{resourceUri} {p} {o}")
        self.RMResource.identifier = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
        self.RMResource.instanceShape = str(g.value(URIRef(resourceUri),OSLC.instanceShape))
        self.RMResource.serviceProvider = str(g.value(URIRef(resourceUri),OSLC.serviceProvider))
        self.RMResource.title = str(g.value(URIRef(resourceUri),DCTERMS.title))
        self.RMResource.navParent = str(g.value(URIRef(resourceUri),NAV.parent))
        self.RMResource.creator = str(g.value(URIRef(resourceUri),DCTERMS.creator))
        self.RMResource.contributor = str(g.value(URIRef(resourceUri),DCTERMS.contributor))
        self.RMResource.created = str(g.value(URIRef(resourceUri),DCTERMS.created))
        self.RMResource.modified = str(g.value(URIRef(resourceUri),DCTERMS.modified))
        self.RMResource.description = str(g.value(URIRef(resourceUri),DCTERMS.description))
        self.RMResource.component = str(g.value(URIRef(resourceUri),OSLC_CONFIG.component))
        self.RMResource.projectArea = str(g.value(URIRef(resourceUri),PROCESS.projectArea))
        self.RMResource.accessControl = str(g.value(URIRef(resourceUri),ACP.accessControl))
        self.RMResource.primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))
    
        self.RMResource.responseText = response.text
    
        return self.RMResource
    
    def fetchRequirementResource(self, resourceUri, contextConfiguationUri=None):
        
        headers_oslc_2_0 = {'Accept': 'application/xml',
                    'OSLC-Core-Version': '2.0',
                    'Content-Type': 'application/xml; charset=utf-8',
                    #'Configuration-Context': str(contextConfiguationUri)
                   }
        
        #print("fetchRequirementResource....")
        #print(resourceUri)

        if (contextConfiguationUri != None):
            self.RMConnection.setConfigurationContextHeader(contextConfiguationUri)
            headers_oslc_2_0 = {'Accept': 'application/xml',
                    'OSLC-Core-Version': '2.0',
                    'Content-Type': 'application/xml; charset=utf-8',
                    'Configuration-Context': str(contextConfiguationUri)
                   }
        try:
            self.response = self.RMConnection.session.get(resourceUri,
                                                          allow_redirects=True,
                                                          headers=headers_oslc_2_0,
                                                          verify=False,
                                                          cookies=self.RMConnection.session.cookies,
                                                          timeout=(3,30))
            #self.RMConnection.printResponseHeaders()
            # Maintenance
            self.lastResponseText = self.response.text
            #print(self.response.status_code)
            #print(self.response.text)
        except ConnectTimeout:
            print('Request has timed out fetching all resources')
            self.printHeaders()
        
        g = rdflib.Graph()
        g.parse(data=self.response.text,format='application/rdf+xml')
        print(len(g))
        #self.RMResource = RMResource(str(resourceUri))
        self.RMResource = RMResource(str(resourceUri))
        rmTypes = {}

        # Multiple Instances possible
        types = []
        for t in g.objects(None,RDF.type):
            #print(t)
            types.append(str(t))
        for t in types:
            #print(t)
            if t == "http://open-services.net/ns/rm#Requirement":
                print("rm found")
                self.RMResource.oslcType = "http://open-services.net/ns/rm#Requirement"
            if t == "http://jazz.net/ns/rm#Text":
                print("text found")
                self.RMResource.dngSubType = "text" # should evaluate instance shape
            if t == "http://www.w3.org/1999/02/22-rdf-syntax-ns#Statement":
                print("link found")
                pass
            if t == "http://jazz.net/ns/rm#WrapperResource": # oslc or dng type? - should evaluate instance shape
                print("file(image) found")
                self.RMResource.dngSubType = "file"
                #self.RMResource.dngType = 
        titles = []
        for t in g.objects(None,DCTERMS.title):
            #print(str(t))
            self.RMResource.title = str(t)
            titles.append(str(t))
            if len(titles) == 1:
                pass
            else:
                myTitle = ""
                for t in titles:
                    myTitle = myTitle + t
                    
        for t in g.objects(None,DCTERMS.identifier):
            #print(str(t))
            self.RMResource.identifier = str(t)
            
        for t in g.objects(None, JAZZ_RM.primaryText):
            #print(str(t))
            self.RMResource.primaryText = str(t)
            
        #for resourceUri, p, o in g.triples((resourceUri,  None, None)):
            #print(f"{resourceUri} {p} {o}")
            #self.RMResource.identifier = str(g.value(URIRef(resourceUri),DCTERMS.identifier))

        self.RMResource.instanceShape = str(g.value(URIRef(resourceUri),OSLC.instanceShape))
        self.RMResource.serviceProvider = str(g.value(URIRef(resourceUri),OSLC.serviceProvider))
        #self.RMResource.title = str(g.value(URIRef(resourceUri),DCTERMS.title))
        self.RMResource.navParent = str(g.value(URIRef(resourceUri),NAV.parent))
        self.RMResource.creator = str(g.value(URIRef(resourceUri),DCTERMS.creator))
        self.RMResource.contributor = str(g.value(URIRef(resourceUri),DCTERMS.contributor))
        self.RMResource.created = str(g.value(URIRef(resourceUri),DCTERMS.created))
        self.RMResource.modified = str(g.value(URIRef(resourceUri),DCTERMS.modified))
        self.RMResource.description = str(g.value(URIRef(resourceUri),DCTERMS.description))
        self.RMResource.component = str(g.value(URIRef(resourceUri),OSLC_CONFIG.component))
        self.RMResource.projectArea = str(g.value(URIRef(resourceUri),PROCESS.projectArea))
        self.RMResource.accessControl = str(g.value(URIRef(resourceUri),ACP.accessControl))
        self.RMResource.primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))


        print(f"Title: {self.RMResource.title}")
        return self.RMResource

    def fetchAllRequirementResources(self, contextConfiguationUri=None):
        
        myComponentName = normalizePvName(self.RMComponent.title)
        filename ="rm-" + myComponentName + "-all-resources.xlsx"
 
        wb = xl.Workbook()
        ws1 = wb.worksheets[0]
        # grab the active worksheet
        ws1 = wb.active
        
        requirementResources = self.requirementResources
        myRMResources = {}
        seconds_start = time.time()
        local_start_time = time.ctime(seconds_start)
        logger.info(f"Started at {local_start_time}")
        logger.info(len(requirementResources))
        print(len(requirementResources))
        print(f"Started at {local_start_time}")
        progessStep = int(len(requirementResources) / 10)
        percentage = 0
        progress = 0
        for resourceUri in requirementResources: # Requirements
            progress = progress + 1
            if progress > progessStep:
                percentage = percentage + 10
                progress = 0
                seconds_now = time.time()
                seconds_running = seconds_now - seconds_start
                logger.info(f"Running for {seconds_running} seconds, finished {percentage} %")
                print(f"Running for {seconds_running} seconds, finished {percentage} %")
                #print(percentage, "%")
            #print(resourceUri)
            # Get component configurations
            if (contextConfiguationUri != None):
                self.RMConnection.setConfigurationContextHeader(contextConfiguationUri)
            try:
                self.response = self.RMConnection.session.get(resourceUri,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies, timeout=(3,30))
                #self.RMConnection.printResponseHeaders()
            except ConnectTimeout:
                print('Request has timed out fetching all resources')
                self.printHeaders()
            
            g = rdflib.Graph()
            g.parse(data=self.response.text,format='application/rdf+xml')
            #print(len(g))
            self.RMResource = RMResource(str(resourceUri))
            for resourceUri, p, o in g.triples((None,  None, None)):
                #print(f"{resourceUri} {p} {o}")
                self.RMResource.identifier = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
                self.RMResource.instanceShape = str(g.value(URIRef(resourceUri),OSLC.instanceShape))
                self.RMResource.serviceProvider = str(g.value(URIRef(resourceUri),OSLC.serviceProvider))
                self.RMResource.title = str(g.value(URIRef(resourceUri),DCTERMS.title))
                self.RMResource.navParent = str(g.value(URIRef(resourceUri),NAV.parent))
                self.RMResource.creator = str(g.value(URIRef(resourceUri),DCTERMS.creator))
                self.RMResource.contributor = str(g.value(URIRef(resourceUri),DCTERMS.contributor))
                self.RMResource.created = str(g.value(URIRef(resourceUri),DCTERMS.created))
                self.RMResource.modified = str(g.value(URIRef(resourceUri),DCTERMS.modified))
                self.RMResource.description = str(g.value(URIRef(resourceUri),DCTERMS.description))
                self.RMResource.component = str(g.value(URIRef(resourceUri),OSLC_CONFIG.component))
                self.RMResource.projectArea = str(g.value(URIRef(resourceUri),PROCESS.projectArea))
                self.RMResource.accessControl = str(g.value(URIRef(resourceUri),ACP.accessControl))
                self.RMResource.oslctypes = str(g.value(URIRef(resourceUri),RDF.type)) # TBD, There are several types defined, 
            myRMResources.update({str(resourceUri):self.RMResource})
        
        logger.info("100%")
        seconds_end = time.time()
        seconds_running = seconds_end - seconds_start
        logger.info(f"Running for {seconds_running} seconds")
        local_end_time = time.ctime(seconds_end)
        logger.info(f"Finished at {local_end_time}")
        
        self.rawArtifactCollection = myRMResources
        
        print("100%")
        print(f"Running for {seconds_running} seconds")
        print(f"Finished at {local_end_time}")
        
        return myRMResources
    
    def _getNextPageUrl(self,g):
        for resource, p, member in g.triples((None, None,OSLC.ResponseInfo)):
            #print(f"{resource} {p} {member}")
            queryTitle = str(g.value(URIRef(resource),DCTERMS.title))
            #print(queryTitle)
            nextPageUrl = g.value(URIRef(resource),OSLC.nextPage)
            #print(nextPageUrl, type(nextPageUrl))
            return nextPageUrl

    def fetchRMModule(self, resourceUri, contextConfiguationUri=None):
        
        headers_oslc_2_0 = {'Accept': 'application/xml',
                    'OSLC-Core-Version': '2.0',
                    'Content-Type': 'application/xml; charset=utf-8',
                    #'Configuration-Context': str(contextConfiguationUri)
                   }
        if (contextConfiguationUri != None):
            #self.RMConnection.setConfigurationContextHeader(contextConfiguationUri)
            headers_oslc_2_0 = {'Accept': 'application/xml',
                    'OSLC-Core-Version': '2.0',
                    'Content-Type': 'application/xml; charset=utf-8',
                    'Configuration-Context': str(contextConfiguationUri)
                   }
        try:
            self.response = self.RMConnection.session.get(resourceUri,
                                                          allow_redirects=True,
                                                          headers=headers_oslc_2_0,
                                                          verify=False,
                                                          cookies=self.RMConnection.session.cookies,
                                                          timeout=(3,30))
            #self.RMConnection.printResponseHeaders()
            # Maintenance
            self.lastResponseText = self.response.text
        except ConnectTimeout:
            print('Request has timed out fetching all resources')
            self.printHeaders()
        
        g = rdflib.Graph()
        g.parse(data=self.response.text,format='application/rdf+xml')
        #print(len(g))
        myRMModule = RMModule(str(resourceUri))
        rmTypes = {}

        # Multiple Instances possible
        types = []
        for t in g.objects(None,RDF.type):
            #print(t)
            types.append(str(t))
        for t in types:
            #print(t)
            if t == "http://open-services.net/ns/rm#Requirement":
                #print("rm found")
                self.RMResource.oslcType = "http://open-services.net/ns/rm#Requirement"
            if t == "http://jazz.net/ns/rm#Text":
                #print("text found")
                self.RMResource.dngSubType = "text" # should evaluate instance shape
            if t == "http://www.w3.org/1999/02/22-rdf-syntax-ns#Statement":
                #print("link found")
                pass
            if t == "http://jazz.net/ns/rm#WrapperResource": # oslc or dng type? - should evaluate instance shape
                #print("file(image) found")
                self.RMResource.dngSubType = "file"
                #self.RMResource.dngType = 
        titles = []
        for t in g.objects(None,DCTERMS.title):
            #print(str(t))
            titles.append(str(t))
            if len(titles) == 1:
                pass
            else:
                myTitle = ""
                for t in titles:
                    myTitle = myTitle + t
                    
        
        for resourceUri, p, o in g.triples((resourceUri,  None, None)):
            #print(f"{resourceUri} {p} {o}")
            self.RMResource.identifier = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
            self.RMResource.instanceShape = str(g.value(URIRef(resourceUri),OSLC.instanceShape))
            self.RMResource.serviceProvider = str(g.value(URIRef(resourceUri),OSLC.serviceProvider))
            self.RMResource.title = str(g.value(URIRef(resourceUri),DCTERMS.title))
            self.RMResource.navParent = str(g.value(URIRef(resourceUri),NAV.parent))
            self.RMResource.creator = str(g.value(URIRef(resourceUri),DCTERMS.creator))
            self.RMResource.contributor = str(g.value(URIRef(resourceUri),DCTERMS.contributor))
            self.RMResource.created = str(g.value(URIRef(resourceUri),DCTERMS.created))
            self.RMResource.modified = str(g.value(URIRef(resourceUri),DCTERMS.modified))
            self.RMResource.description = str(g.value(URIRef(resourceUri),DCTERMS.description))
            self.RMResource.component = str(g.value(URIRef(resourceUri),OSLC_CONFIG.component))
            self.RMResource.projectArea = str(g.value(URIRef(resourceUri),PROCESS.projectArea))
            self.RMResource.accessControl = str(g.value(URIRef(resourceUri),ACP.accessControl))

            self.RMResource.primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))
            
            self.RMResource.oslctypes = str(g.value(URIRef(resourceUri),RDF.type)) # TBD, There are several types defined, 
            # temp

            """
            myOslcType = "http://open-services.net/ns/rm#Requirement" # default OSLC type
            self.RMResource.artifactType = str(g.value(URIRef(myOslcType),RDF.type)) # TBD, There are several types defined, 
            for resourceUri, p, rmType in g.triples((resourceUri,  RDF.type, None)):
                    #print(f"{resourceUri} {p} {rmType}")
                    rmTypes.update({resourceUri:rmType})
                    if str(rmType) == "http://open-services.net/ns/rm#Requirement":
                        #print("is OSLC requirement type")
                        #myOslcType = str(rmType)
                        myOslcType = "http://open-services.net/ns/rm#Requirement" # default OSLC type
                    else:
                        if str(rmType) == "http://jazz.net/ns/rm#Text":
                            #print("is Text type")
                            myDNGSubType = str(rmType)
                            self.RMResource.artifactType = myDNGSubType
                        else:
                            #print(str(rmType))
                            myDNGType = str(rmType)
            self.RMResource.oslcType = myOslcType
            self.RMResource.dngType = myDNGType
            self.RMResource.dngSubType = myDNGSubType
            """

        return myRMModule




    
    # to be modified!
    def _createBaseArtifactOnHost(self,
                                  myProjectAreaUri,
                                  myComponentUri,
                                  myFolderUri,
                                  myDNGTypeUri,
                                  myTitle,
                                  myInstancenstanceShape,
                                  myPrimaryTextXml=None,
                                  myDescription=None):

        myArtifactCreationFactoryUri = self.RMConnection.hostUri + "/rm/requirementFactory?project=" + myProjectAreaUri
        
        #print(f"ProjectAreaName: {self.projectAreaName}")
        #print(f"ComponentName: {self.componentName}")
        #print(f"ConfigurationContext: {self.RMConnection.configurationContextUri}")
        #print(f"CreationFactory: {myArtifactCreationFactoryUri}")
        
        # should get creation factory from rootservices!
        # myArtifactCreationFactoryUri = self.RMConnection.hostUri + "/rm/requirementFactory?project=" + self.projectArea.projectAreaId
        #myArtifactCreationFactoryUri = self.RMConnection.hostUri + "/rm/requirementFactory?project=" + myProjectAreaUri
        #print(myArtifactCreationFactoryUri)
        myNewRMArtifact = RMRequirement(None,self.RMConnection)
        
        #self.RMConnection.setConfigurationContextHeader(CONFIGURATION_URI)
    
        rag = Graph()
        rag.bind('oslc',OSLC, override=True)
        rag.bind('oslc_acc',RM_ACC, override=True)
        rag.bind('oslc_config', OSLC_CONFIG, override=True)
        rag.bind('oslc_auto',OSLC_AUTO, override=True)
        rag.bind('process',PROCESS, override=True)
        rag.bind('rdf',RDF, override=True)
        rag.bind('xsd',XSD, override=True)
        rag.bind('dcterms',DCTERMS, override=True)
        rag.bind('foaf',FOAF, override=True)
        rag.bind('nav',NAV, override=True)
        rag.bind('jazz_rm',JAZZ_RM, override=True)
        
        if myDescription == None:
            myDescription = "Automatically  Created using Python script"
        else:
            myDescription = str(myDescription) # should be rdflib.term
        newRequirementCreationUri = URIRef(myArtifactCreationFactoryUri)
        title = Literal(myTitle, datatype= RDF.XMLLiteral)
        description = Literal(myDescription, datatype= RDF.XMLLiteral)
        navParentUri = URIRef(myFolderUri) # parent folder
        instanceShapeURI = URIRef(myInstancenstanceShape)
        componentURI = URIRef(myComponentUri)
        requirementTypeURI = URIRef(myDNGTypeUri)
        #primaryTextString = "Simple Information Base Requirement Primary Text"
        if myPrimaryTextXml is None:
            primaryTextXml = "<div><p>" + myTitle + "</p></div>"
            pt = etree.fromstring(primaryTextXml)
            pt.set("xmlns","http://www.w3.org/1999/xhtml")
            primaryTextLiteral = Literal(etree.tostring(pt,encoding='UTF-8').decode(), datatype= RDF.XMLLiteral)
        else:
            pt = etree.fromstring(myPrimaryTextXml)
            pt.set("xmlns","http://www.w3.org/1999/xhtml")
            # do some additional mxl stuff here
            primaryTextLiteral = Literal(etree.tostring(pt,encoding='UTF-8').decode(), datatype= RDF.XMLLiteral)
            
    
        rag.add((newRequirementCreationUri,RDF.type,OSLC_RM.Requirement))
        rag.add((newRequirementCreationUri,OSLC.instanceShape, instanceShapeURI))
        rag.add((newRequirementCreationUri, NAV.parent, navParentUri))
        rag.add((newRequirementCreationUri,DCTERMS.title, title))
        #
        rag.add((newRequirementCreationUri, JAZZ_RM.primaryText, primaryTextLiteral))
        rag.add((newRequirementCreationUri,DCTERMS.description, description))
        rag.add((newRequirementCreationUri, OSLC_CONFIG.Component, componentURI))
        rag.add((newRequirementCreationUri,RDF.type,requirementTypeURI))
        #rag.print(format='turtle',encoding='utf-8')
    
        #self.RMConnection.talkRDF()
    
        for c in self.RMConnection.session.cookies:
            if c.name == "JSESSIONID":
                #print(f"JSESSIONID: {c.value}")
                self.RMConnection.session.jsessionid=c.value
                self.RMConnection.session.headers.update({'X-Jazz-CSRF-Prevent':self.RMConnection.session.jsessionid})
                
        headers_oslc_2_0 = {'Accept': 'application/xml',
                            'OSLC-Core-Version': '2.0',
                            'Content-Type': 'application/rdf+xml; charset=utf-8',
                            'X-com-ibm-team-repository-web-auth-msg':'authrequired'}
    
        credentials = {"j_username": self.RMConnection.uid, "j_password": self.RMConnection.pw}
        self.RMConnection.session.auth=(self.RMConnection.uid, self.RMConnection.pw)
    
        #print(f"JSessionId: {jsessionid}")
        #print(rag.serialize(format="application/rdf+xml"))
        post_response = self.RMConnection.session.post(newRequirementCreationUri,
                                                  headers=headers_oslc_2_0,
                                                  data=rag.serialize(format="application/rdf+xml"),
                                                  allow_redirects=True,
                                                  verify=False,
                                                  cookies=self.RMConnection.session.cookies)
        #print(post_response.status_code)
        #print(post_response.text)
        #print(type(post_response))
    
        if post_response.status_code == 201:
            
            #print(post_response.status_code)
            for h in post_response.headers:
                #print(h, post_response.headers[h] )
                if h == "Content-Location":
                    newRMResourceRevisionUri = post_response.headers[h]
                if h == "ETAG":
                    etag = post_response.headers[h]
                if h == "Location":
                    resourceUri = post_response.headers[h]
                    myNewRMArtifact.resourceUri = resourceUri
                if h == "X-Component":
                    component = post_response.headers[h]
                    myNewRMArtifact.component = component
                if h == "X-Jazz-Owning-Context":
                    projectArea = post_response.headers[h]
                    myNewRMArtifact.projectArea = projectArea
    
        #print(myNewRMArtifact.resourceUri)
        return myNewRMArtifact, post_response.status_code



    def modifyPrimaryTextBaseArtifact(self, requirementResourceUri,newPrimaryText):
        
        artifactTypes = {} 
        # to do check contextConfiguationUri, should be a changeset
        
    
        self.RMConnection.response = self.RMConnection.session.get(requirementResourceUri,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies)
        
       
        if self.RMConnection.response.status_code == 200:
            g = rdflib.Graph()
            g.parse(data=self.RMConnection.response.text,format='application/rdf+xml')
            
            for resourceUri, p, o in g.triples((None,  None, None)):
                #rawPrimaryText = g.value(URIRef(resourceUri),JAZZ_RM.primaryText)
                primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))
                parentFolder = str(g.value(URIRef(resourceUri),NAV.parent))
                id = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
                title = str(g.value(URIRef(resourceUri),DCTERMS.title))
                artifactSubType =str(g.value(URIRef(resourceUri), RDF.type))
                artifactTypes.update({artifactSubType:0})
                wrappedResource = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.WrapperResource))
                contentType = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.wrappedResourceContentType))
            
            if contentType != "image/png": # Assuming text type for artifact
                text2translate = primaryText
                # NoneType
                if type(primaryText) == "NoneType":
                    #print(len(text2translate))
                    logger.info(f"Warning: Nothing to translate!")
                    pass
                else:
                    #print(f"something else: {text2translate}")
                    #pass
                    if parentFolder == "None":
                        logger.info(parentFolder)
                        pass
                        #translator_de(text2translate)
                    else:
                        print("------ Modify - Primary Text ------")
                        #text2translate = primaryText
                        # Do translation
                        #translatedText = translateXMLFormatedText(translator,text2translate) # HuggingFace
                        #translatedText = translateXMLFormatedText1(translator,text2translate) # XML
                        #translatedText = translateXMLFormatedText2(translator,text2translate) # XML
                        targetRoot = etree.fromstring(newPrimaryText)
                        newPrimaryText = etree.tostring(targetRoot, encoding='unicode', method='xml', pretty_print=True) # return an XML string
                        LnewPrimaryText = Literal(newPrimaryText)
                        rawTranslatedText = targetRoot.xpath("string()")
    
                        g.set((URIRef(resourceUri),JAZZ_RM.title,Literal(None)))
                        g.set((URIRef(resourceUri),DCTERMS.description,Literal(rawTranslatedText)))
                        g.set((URIRef(resourceUri),JAZZ_RM.primaryText, LnewPrimaryText))
    
    
                        for h in self.RMConnection.response.headers:
                            pass
                            #print(h)
                            etag = self.RMConnection.response.headers['ETag']
                    
                        # Update artifact
                        logger.info(f"ID: {id} Title: {title}")
                        logger.info(f"ArtifactType: {artifactTypes}") #http://jazz.net/ns/rm#Text
                        logger.info(f"ArtifactType wrapped resource: {wrappedResource}") #http://jazz.net/ns/rm#Text
                        logger.info(f"Artifactype wrapperContentType: {contentType}") #http://jazz.net/ns/rm#Text
                        #print(f"Type Primarytext: {type(primaryText)}")
                        #print(f"Length Primarytext: {len(primaryText)}")
                        logger.info(newPrimaryText)
                        logger.info(primaryText)
                        logger.info(80*"-")
                        self.RMConnection.session.headers.update({'If-Match': etag})
                        self.RMConnection.session.headers.update({'Content-Type': 'application/rdf+xml'})
                        self.RMConnection.session.headers.update({'Accept':'application/rdf+xml'})
                        self.RMConnection.response = self.RMConnection.session.put(resourceUri, allow_redirects=True,
                                                                                auth=(self.RMConnection.uid,
                                                                                self.RMConnection.pw),
                                                                                data=g.serialize(format='application/rdf+xml',encoding='utf-8'),
                                                                                verify=False,
                                                                                cookies=self.RMConnection.session.cookies)
                        #myConnection.response = myConnection.session.put(resourceUri, allow_redirects=True, auth=(user,pw), data=g.serialize(format='application/rdf+xml',encoding='unicode'), verify=False, cookies=myConnection.session.cookies)
                        
                        logger.info(f"ETAG: {etag}")
                        logger.info(f"PUT Response Status Code: {self.RMConnection.response.status_code}")
                        logger.info(self.RMConnection.response.text)
            else:
                logger.info(f"Warning, not a text type: {requirementResourceUri}")
                logger.info(f"WrappedResource: {wrappedResource}")
                logger.info(f"Artifactype wrapperContentType: {contentType}")
        else: # response code != 200
            for h in self.RMConnection.response.headers:
                logger.info(h, self.RMConnection.response.headers[h])
                logger.info(self.RMConnection.response.text)
            
        return primaryText, self.RMConnection.response.status_code, self.RMConnection.response.text
    


    def modifyPrimaryTextModuleMemberArtifact(self, requirementResourceUri, newPrimaryText):
        
        self.RMConnection.response = self.RMConnection.session.get(requirementResourceUri,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies)
       
        if self.RMConnection.response.status_code == 200:
            for h, v in self.RMConnection.response.headers.items():
                if h == "ETag":
                    etag = v #myRMTool.RMConnection.response.headers['etag']
                    #print(f"ETag: {etag}")
            if etag:
                g = rdflib.Graph()
                g.parse(data=self.RMConnection.response.text,format='application/rdf+xml')
                
                primaryText = str(g.value(URIRef(requirementResourceUri),JAZZ_RM.primaryText))
                id = str(g.value(URIRef(requirementResourceUri),DCTERMS.identifier))
                title = str(g.value(URIRef(requirementResourceUri),DCTERMS.title))
                #artifactSubType =str(g.value(URIRef(resourceUri), RDF.type))
                #artifactTypes.update({artifactSubType:0})
                wrappedResource = str(g.value(URIRef(requirementResourceUri), PUBLIC_RM_10.WrapperResource))
                contentType = str(g.value(URIRef(requirementResourceUri), PUBLIC_RM_10.wrappedResourceContentType))
                
                if contentType != "image/png": # Assuming text type for artifact
                    # NoneType
                    if type(primaryText) == "NoneType":
                        logger.info(f"Warning: Nothing to translate!")
                        pass
                    else:
                        #print("------ Modify - Primary Text in Module Context ------")
    
                        # Reformat?
                        targetRoot = etree.fromstring(newPrimaryText)
                        newPrimaryText = etree.tostring(targetRoot, encoding='unicode', method='xml', pretty_print=True) # return an XML string
                        LnewPrimaryText = Literal(newPrimaryText)
                        rawTranslatedText = targetRoot.xpath("string()")
                        # Unset title, if exists
                        g.set((URIRef(requirementResourceUri),JAZZ_RM.title,Literal(None)))
                        g.set((URIRef(requirementResourceUri),DCTERMS.description,Literal(rawTranslatedText)))
                        g.set((URIRef(requirementResourceUri),JAZZ_RM.primaryText, LnewPrimaryText))
    
                        # Update artifact
                        logger.info(f"ID: {id} Title: {title}")
                        #logger.info(f"ArtifactType: {artifactTypes}") #http://jazz.net/ns/rm#Text
                        logger.info(f"ArtifactType wrapped resource: {wrappedResource}") #http://jazz.net/ns/rm#Text
                        logger.info(f"Artifactype wrapperContentType: {contentType}") #http://jazz.net/ns/rm#Text
                        logger.info(newPrimaryText)
                        logger.info(primaryText)
                        logger.info(80*"-")
                        self.RMConnection.session.headers.update({'If-Match': etag})
                        self.RMConnection.session.headers.update({'Content-Type': 'application/rdf+xml'})
                        self.RMConnection.session.headers.update({'Accept':'application/rdf+xml'})
                        self.RMConnection.response = self.RMConnection.session.put(requirementResourceUri, allow_redirects=True,
                                                                                auth=(self.RMConnection.uid,
                                                                                    self.RMConnection.pw),
                                                                                data=g.serialize(format='application/rdf+xml',encoding='utf-8'),
                                                                                verify=False,
                                                                                cookies=self.RMConnection.session.cookies)
                        logger.info(f"ETAG: {etag}")
                        logger.info(f"PUT Response Status Code: {self.RMConnection.response.status_code}")
                        logger.info(self.RMConnection.response.text)
                else:
                    logger.info(f"Warning, not a text type: {requirementResourceUri}")
                    logger.info(f"WrappedResource: {wrappedResource}")
                    logger.info(f"Artifactype wrapperContentType: {contentType}")
            else:
                logger.error(f"ETag not found: {self.RMConnection.response.headers}")
                logger.error(f"Respone Status_Code: {self.RMConnection.response.status_code}")
                logger.error(f"Respone Text: {self.RMConnection.response.text}")
        else: # response code != 200
            logger.error(self.RMConnection.response.status_code)
            logger.error(f"Respone Text: {self.RMConnection.response.text}")
            logger.error(f"Respone Headers: {self.RMConnection.response.headers}")
                
        return self.RMConnection.response.status_code

    # outdated!
    def updateArtifactDescrition(self, requirementResourceUri, newDescriptionString, changeSetConfigurationUri=None):
        
        artifactTypes = {}
        description = ""
        
        self.RMConnection.response = self.RMConnection.session.get(requirementResourceUri,
                                                                   allow_redirects=True,
                                                                   verify=False,
                                                                   cookies=self.RMConnection.session.cookies)
        
       
        if self.RMConnection.response.status_code == 200:
            g = rdflib.Graph()
            g.parse(data=self.RMConnection.response.text,format='application/rdf+xml')
            
            for resourceUri, p, o in g.triples((None,  None, None)):
                #rawPrimaryText = g.value(URIRef(resourceUri),JAZZ_RM.primaryText)
                oldDescription = g.value(URIRef(resourceUri),DCTERMS.description)
                primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))
                parentFolder = str(g.value(URIRef(resourceUri),NAV.parent))
                id = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
                title = str(g.value(URIRef(resourceUri),DCTERMS.title))
                artifactSubType =str(g.value(URIRef(resourceUri), RDF.type))
                artifactTypes.update({artifactSubType:0})
                wrappedResource = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.WrapperResource))
                contentType = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.wrappedResourceContentType))
            
            if contentType != "image/png": # Assuming text type for artifact
                text2translate = newDescriptionString
                # NoneType
                if type(primaryText) == "NoneType":
                    #print(len(text2translate))
                    logger.info(f"Warning: Nothing to translate!")
                    pass
                else:
                    #print(f"something else: {text2translate}")
                    #pass
                    if parentFolder == "None":
                        logger.info(parentFolder)
                        pass
                        #translator_de(text2translate)
                    else:
                        #print("------ Modify - Append newDescriptionString ------")
                        description = str(oldDescription) + "\n" + newDescriptionString
                        #g.set((URIRef(resourceUri),JAZZ_RM.title,Literal(None)))
                        g.set((URIRef(resourceUri),DCTERMS.description,Literal(description)))
                        #g.set((URIRef(resourceUri),JAZZ_RM.primaryText, LnewPrimaryText))
    
    
                        for h in self.RMConnection.response.headers:
                            pass
                            #print(h)
                            etag = self.RMConnection.response.headers['ETag']
                    
                        # Update artifact
                        #logger.info(f"ID: {id} Title: {title}")
                        #logger.info(f"ArtifactType: {artifactTypes}") #http://jazz.net/ns/rm#Text
                        #logger.info(f"ArtifactType wrapped resource: {wrappedResource}") #http://jazz.net/ns/rm#Text
                        #logger.info(f"Artifactype wrapperContentType: {contentType}") #http://jazz.net/ns/rm#Text
                        #print(f"Type Primarytext: {type(primaryText)}")
                        #print(f"Length Primarytext: {len(primaryText)}")
                        logger.info(str(oldDescription))
                        logger.info(description)
                        logger.info(80*"-")
                        self.RMConnection.session.headers.update({'If-Match': etag})
                        self.RMConnection.session.headers.update({'Content-Type': 'application/rdf+xml'})
                        self.RMConnection.session.headers.update({'Accept':'application/rdf+xml'})
                        self.RMConnection.response = self.RMConnection.session.put(resourceUri, allow_redirects=True,
                                                                                auth=(self.RMConnection.uid,
                                                                                self.RMConnection.pw),
                                                                                data=g.serialize(format='application/rdf+xml',encoding='utf-8'),
                                                                                verify=False,
                                                                                cookies=self.RMConnection.session.cookies)
                        #myConnection.response = myConnection.session.put(resourceUri, allow_redirects=True, auth=(user,pw), data=g.serialize(format='application/rdf+xml',encoding='unicode'), verify=False, cookies=myConnection.session.cookies)
                        
                        logger.info(f"ETAG: {etag}")
                        logger.info(f"PUT Response Status Code: {self.RMConnection.response.status_code}")
                        logger.info(self.RMConnection.response.text)
            else:
                logger.info(f"Warning, not a text type: {requirementResourceUri}")
                logger.info(f"WrappedResource: {wrappedResource}")
                logger.info(f"Artifactype wrapperContentType: {contentType}")
        else: # response code != 200
            for h in self.RMConnection.response.headers:
                logger.info(h, self.RMConnection.response.headers[h])
                logger.info(self.RMConnection.response.text)
            
        return description, self.RMConnection.response.status_code, self.RMConnection.response.text

    def updateModuleMemberArtifactDescrition(self, requirementResourceUri, newDescriptionString, changeSetConfigurationUri=None):
        
        self.RMConnection.response = self.RMConnection.session.get(requirementResourceUri,
                                                                   allow_redirects=True,
                                                                   verify=False,
                                                                   cookies=self.RMConnection.session.cookies)
        
        if self.RMConnection.response.status_code == 200:
            for h, v in self.RMConnection.response.headers.items():
                if h == "ETag":
                    etag = v #myRMTool.RMConnection.response.headers['etag']
                    #print(f"ETag: {etag}")
            if etag:
                g = rdflib.Graph()
                g.parse(data=self.RMConnection.response.text,format='application/rdf+xml')

                #rawPrimaryText = g.value(URIRef(resourceUri),JAZZ_RM.primaryText)
                oldDescription = g.value(URIRef(requirementResourceUri),DCTERMS.description)
                primaryText = str(g.value(URIRef(requirementResourceUri),JAZZ_RM.primaryText))
                id = str(g.value(URIRef(requirementResourceUri),DCTERMS.identifier))
                title = str(g.value(URIRef(requirementResourceUri),DCTERMS.title))
                #wrappedResource = str(g.value(URIRef(requirementResourceUri), PUBLIC_RM_10.WrapperResource))
                #contentType = str(g.value(URIRef(requirementResourceUri), PUBLIC_RM_10.wrappedResourceContentType))
                
                #description = str(oldDescription) + "\n" + newDescriptionString
                description = newDescriptionString
                #g.set((URIRef(resourceUri),JAZZ_RM.title,Literal(None)))
                g.set((URIRef(requirementResourceUri),DCTERMS.description,Literal(description)))
                #g.set((URIRef(requirementResourceUri),JAZZ_RM.primaryText, LnewPrimaryText))
                self.RMConnection.session.headers.update({'If-Match': etag})
                self.RMConnection.session.headers.update({'Content-Type': 'application/rdf+xml'})
                self.RMConnection.session.headers.update({'Accept':'application/rdf+xml'})
                self.RMConnection.response = self.RMConnection.session.put(requirementResourceUri, allow_redirects=True,
                                                                            auth=(self.RMConnection.uid,
                                                                            self.RMConnection.pw),
                                                                            data=g.serialize(format='application/rdf+xml',encoding='utf-8'),
                                                                            verify=False,
                                                                            cookies=self.RMConnection.session.cookies)
            else:
                print(f"No ETag found {RMConnection.response.headers}")
        else: # response code != 200
            logger.error(self.RMConnection.response.status_code)
            logger.error(self.RMConnection.response.text)
            
        return self.RMConnection.response.status_code, self.RMConnection.response.text


    
    def dumpPrimaryTextAsXML(self, requirementResourceUri):
        
        artifactTypes = {}
        dumpPrimaryText = ""
        self.RMConnection.response = self.RMConnection.session.get(requirementResourceUri,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies)
       
        if self.RMConnection.response.status_code == 200:
            g = rdflib.Graph()
            g.parse(data=self.RMConnection.response.text,format='application/rdf+xml')
            
            for resourceUri, p, o in g.triples((None,  None, None)):
                #rawPrimaryText = g.value(URIRef(resourceUri),JAZZ_RM.primaryText)
                primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))
                parentFolder = str(g.value(URIRef(resourceUri),NAV.parent))
                id = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
                title = str(g.value(URIRef(resourceUri),DCTERMS.title))
                artifactSubType =str(g.value(URIRef(resourceUri), RDF.type))
                artifactTypes.update({artifactSubType:0})
                wrappedResource = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.WrapperResource))
                contentType = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.wrappedResourceContentType))
            
            if contentType != "image/png": # Assuming text type for artifact
                # NoneType
                if type(primaryText) == "NoneType":
                    #print(len(text2translate))
                    logger.info(f"Warning: Nothing to dump!")
                    pass
                else:
                    if parentFolder == "None":
                        logger.info(parentFolder)
                        pass
                    else:
                        print("------ Dump - Primary Text  ------")
                        targetRoot = etree.fromstring(primaryText)
                        dumpPrimaryText = etree.tostring(targetRoot, encoding='unicode', method='xml', pretty_print=True) # return an XML string
                        rawPrimaryText = targetRoot.xpath("string()")

                        logger.info(dumpPrimaryText)
                        logger.info(primaryText)
                        logger.info(rawPrimaryText)
                        logger.info(80*"-")

            else:
                logger.info(f"Warning, not a text type: {requirementResourceUri}")
                logger.info(f"WrappedResource: {wrappedResource}")
                logger.info(f"Artifactype wrapperContentType: {contentType}")
        else: # response code != 200
            logger.info(f"StatusCode: {self.RMConnection.response.status_code}")
            logger.info(f"Response Text: {self.RMConnection.response.text}")
            
            
        return dumpPrimaryText

    def fetchPlainPrimaryText(self, requirementResourceUri):
        
        artifactTypes = {}
        dumpPrimaryText = ""
        rawPrimaryText = ""
        self.RMConnection.response = self.RMConnection.session.get(requirementResourceUri,
                                                                   allow_redirects=True,
                                                                   verify=False,
                                                                   cookies=self.RMConnection.session.cookies
                                                                  )
       
        if self.RMConnection.response.status_code == 200:
            g = rdflib.Graph()
            g.parse(data=self.RMConnection.response.text,format='application/rdf+xml')
            
            for resourceUri, p, o in g.triples((None,  None, None)):
                #rawPrimaryText = g.value(URIRef(resourceUri),JAZZ_RM.primaryText)
                primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))
                parentFolder = str(g.value(URIRef(resourceUri),NAV.parent))
                id = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
                title = str(g.value(URIRef(resourceUri),DCTERMS.title))
                artifactSubType =str(g.value(URIRef(resourceUri), RDF.type))
                artifactTypes.update({artifactSubType:0})
                wrappedResource = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.WrapperResource))
                contentType = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.wrappedResourceContentType))
            logger.info(f"--------------------------- {id}")
            logger.info(f"ID: {id}")
            logger.info(f"ParentFolder: {parentFolder}")
            logger.info(f"ContentType: {contentType}")
            logger.info(f"WrappedResource: {wrappedResource}")
            logger.info(f"ArtifactSubType: {artifactSubType}")
            logger.info(f"PrimaryTextLength: {len(primaryText)}")
            logger.info(f"PrimaryText: {primaryText}")
            
            if contentType != "image/png": # Assuming text type for artifact
                # NoneType
                if type(primaryText) == "NoneType":
                    #print(len(text2translate))
                    logger.info(f"Warning: Nothing to dump!")
                    pass
                else:
                    if parentFolder == "None":
                        logger.info(parentFolder)
                        pass
                    else:
                        #print("------ Dump - Primary Text  ------")
                        if primaryText is None:
                            primaryText = ""
                            rawPrimaryText = ""
                        else:
                            if len(primaryText) > 5:
                                targetRoot = etree.fromstring(primaryText)
                                dumpPrimaryText = etree.tostring(targetRoot, encoding='unicode', method='xml', pretty_print=True) # return an XML string
                                rawPrimaryText = targetRoot.xpath("string()")
                            else:
                                primaryText = "No Text Content"
                                rawPrimaryText = "No Text Content"

                        logger.info(dumpPrimaryText)
                        logger.info(primaryText)
                        logger.info(rawPrimaryText)
                        logger.info(80*"-")

            else:
                rawPrimaryText = "No Text Content"
                logger.info(f"Warning, not a text type: {requirementResourceUri}")
                logger.info(f"WrappedResource: {wrappedResource}")
                logger.info(f"Artifactype wrapperContentType: {contentType}")
        else: # response code != 200
            logger.info(f"StatusCode: {self.RMConnection.response.status_code}")
            logger.info(f"Response Text: {self.RMConnection.response.text}")
        # remove whitespaces
        rawPrimaryText = " ".join(rawPrimaryText.split())
        return rawPrimaryText

    def fetchSystemPrompt(self, requirementResourceUri, contextConfiguationUri):
        
        artifactTypes = {}
        systemPrompt = ""
        
        #self.RMConnection.setConfigurationContextHeader(contextConfiguationUri)
        headers_oslc_2_0 = {'Accept': 'application/xml',
                            'OSLC-Core-Version': '2.0',
                            'Content-Type': 'application/rdf+xml; charset=utf-8',
                            'X-com-ibm-team-repository-web-auth-msg':'authrequired',
                            'Configuration-Context': str(contextConfiguationUri)}
            
        try:
            self.RMConnection.response = self.RMConnection.session.get(requirementResourceUri,
                                                                       allow_redirects=True,
                                                                       verify=False,
                                                                       headers=headers_oslc_2_0,
                                                                       cookies=self.RMConnection.session.cookies, timeout=(3,30))
            #self.RMConnection.printResponseHeaders()
        except ConnectTimeout:
            print('Request has timed out fetching all resources')
            self.printHeaders()
            print()
            print(requirementResourceUri,contextConfiguationUri)
        #self.printHeaders()
        #print()
        #print(self.RMConnection.response.text)
        #print()


        
        #self.RMConnection.response = self.RMConnection.session.get(requirementResourceUri,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies)
        #print(self.RMConnection.response.text)
        if self.RMConnection.response.status_code == 200:
            g = rdflib.Graph()
            g.parse(data=self.RMConnection.response.text,format='application/rdf+xml')
            
            for resourceUri, p, o in g.triples((None,  None, None)):
                #rawPrimaryText = g.value(URIRef(resourceUri),JAZZ_RM.primaryText)
                primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))
                parentFolder = str(g.value(URIRef(resourceUri),NAV.parent))
                id = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
                title = str(g.value(URIRef(resourceUri),DCTERMS.title))
                artifactSubType =str(g.value(URIRef(resourceUri), RDF.type))
                artifactTypes.update({artifactSubType:0})
                wrappedResource = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.WrapperResource))
                contentType = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.wrappedResourceContentType))
            #print(contentType)
            #print(primaryText,contentType)
            #print("------ Dump - Primary Text  ------")
            targetRoot = etree.fromstring(primaryText)
            systemPromptXML = etree.tostring(targetRoot, encoding='unicode', method='xml', pretty_print=True) # return an XML string
            systemPrompt = targetRoot.xpath("string()")
            #print(systemPromptXML)
            #print()
            #print(systemPrompt)
            #print()
            logger.info(systemPromptXML)
            logger.info(primaryText)
            logger.info(systemPrompt)
            logger.info(80*"-")

        else: # response code != 200
            logger.info(f"StatusCode: {self.RMConnection.response.status_code}")
            logger.info(f"Response Text: {self.RMConnection.response.text}")
            
            
        return systemPrompt

    def generateArtifactNodesFromRMModuleBindings(self, moduleName, bindings):
        ################
        # First Run
        ################
        
        # Fetch root Node
        RMArtifactNodes = {} # index is 0..n, bookOrderList 
        structureIndexLookup = {} # {k:uri}, uris may occorr several times
        reverseStructureIndexLookup = {} # uri,k
        baseArtifactUriLookup={} #{uri:[k]} - ReverseLookup
        parentIndex={} #{k:parentBUri}
        
        artifactDuplicatesLookup = {} # index: unique uri, occurrence
        flatModuleNodesUriLookup = {} # index: unique uri, occurrence
        moduleNodeList = []
        #moduleName = selectedModuleName
        mylocalConfigurationUri = self.activeLocalConfigurationContext
        
        k=0
        NodeList=[]
        baseArtifactList=[]
        k=0
        verbose=False
        for b in bindings:
            if verbose:
                print(f"Position: {k}")
                #print(b)
                print(f"bUri: {b['uri']}")
                #print(f"isHeading: {b['isHeading']}")
                #print(b['boundArtifact'])
                print(f"BaseArtifactUri (BoundArtifact): {b['boundArtifact']}")
                #print(f"ChildBindings: {b["childBindings"]}")
            myUri = b['uri']
            if myUri in reverseStructureIndexLookup.keys():
                print(f"Warning, duplicate item found: {myUri}") # Should not happen for module artifacts
            else:
                reverseStructureIndexLookup.update({myUri:k})
            moduleNodeList.append(myUri)
            structureIndexLookup.update({k:myUri})
            moduleUri = b['module']
            
            # Duplicate Artifacts: base artifact uris
            baseUri = b['boundArtifact']
            baseArtifactList.append(baseUri)
            if baseUri in artifactDuplicatesLookup.keys():
                n = artifactDuplicatesLookup[baseUri] + 1
                artifactDuplicatesLookup.update({baseUri:n})
                print(f"Warning, duplicate Reference detected: {n-1} for Base {baseUri}")
            else:
                n = 1 # new
                artifactDuplicatesLookup.update({baseUri:n})
                if verbose:
                    print(f"Reference Count: 1 for Base {baseUri}")
            
            # must be updated in second run!
            parentIndex.update({k:myUri})     
        
            if k > 0 :
                
                #artifact = myRMTool.fetchRequirementResource(myUri, str(mylocalConfigurationUri))
                artifact = self.fetchRequirementResource(myUri, str(mylocalConfigurationUri))
                artifactNode = RMArtifactNode(myUri) # new Node
                #print(f"Title: {artifactNode.title}")
                artifactNode.id = artifact.identifier
                artifactNode.title = artifact.title
                if artifact.oslcType:
                    artifactNode.type = artifact.oslcType
                if artifact.artifactFormat:
                    artifactNode.format = artifact.artifactFormat
                if isHeading:
                    artifactNode.isHeading = isHeading
                if artifact.primaryText:
                    if artifact.primaryText == "None":
                        artifactNode.primaryText = artifact.title
                        artifactNode.plainPrimaryText = artifact.title
                    else:
                        artifactNode.primaryText = artifact.primaryText
                        plainText = primaryTextXML2FormatedText(artifact.primaryText)
                        if len(plainText) > 5:
                            artifactNode.plainPrimaryText = plainText.strip()
                        else:
                            artifactNode.plainPrimaryText = artifact.title
                            
                else:
                    artifactNode.primaryText = artifact.title
                    artifactNode.plainPrimaryText = artifact.title
            else: # k == 0
                # Module settings
                artifact = self.fetchRequirementResource(moduleUri, str(mylocalConfigurationUri))
                #artifact = fetchRequirementResource(myRMConnection, myUri, str(mylocalConfigurationUri))
                artifactNode = RMArtifactNode(moduleUri) # new Node
                # To the first node, the module itself, add somee meta data
                artifactNode.isHeading = True
                artifactNode.title = "Module: " + moduleName
                artifactNode.plainPrimaryText = "Module: " + moduleName
                
            artifactNode.orderId = k
            artifactNode.parentOrderId = 0
            artifactNode.baseArtfactUri = baseUri
            isHeading = b['isHeading']
        
            
            RMArtifactNodes.update({k:artifactNode})
                
            if 'isStructureRoot' in b.keys(): # RootNode
                if verbose:
                    print("RootNode")
                    print(f"myModuleUri: {b['module']}")
                    print(80*"=")
                    
            else: # normal Node, k > 0
                if verbose:
                    print(f"isHeading: {b['isHeading']}")
                    print(f"ArtifactID: {artifactNode.id}")
                    print(f"Title: {artifactNode.title}")
            
                    #RMArtifactNodes.update({k:artifactNode}) # Module Structure Artifact
                    #print(RMArtifactNodes[k].parent)
                    #print(RMArtifactNodes[k].id)
            
                    print(80*"-")
            
            
            k = k+1    
        
        print(len(RMArtifactNodes))
        #numDuplicates = len(RMArtifactNodes) - len(artifactDuplicatesLookup)
        numDuplicates = len(structureIndexLookup) - len(baseArtifactList)
            
        print(f"Duplicates: {numDuplicates}" )
        for u, d in artifactDuplicatesLookup.items():
            if d > 1:
                print(f"artifact {u} has {d} references")
        
        #########################
        # Second Run - Build tree
        #########################
        nodeList = []
        nodeIndex=[]
        parentBookOrderLevel = 0
        for k, n in RMArtifactNodes.items():
            b = bindings[k]
            #print(80*"-")
            artifactId = RMArtifactNodes[k].id
            isHeading = RMArtifactNodes[k].isHeading
            title = RMArtifactNodes[k].title
            if k==0:
                RMArtifactNodes[k].parent = None
                RMArtifactNodes[k].bookOrderLevel = 0
                parentBookOrderLevel = 0
                #parentNode=None
                parentId = RMArtifactNodes[k].id # moduleId
            else:
                pass
                # For next k
                # Note: List is ordered!
            parentNode = RMArtifactNodes[k] # For childs    
            parentId = RMArtifactNodes[k].id #For next iteration
            #parentBookOrderLevel = RMArtifactNodes[k].bookOrderLevel
        
            if len(b["childBindings"]) == 0: # no children
                RMArtifactNodes[k].isLeaf = True
            
            
            
            for c in b["childBindings"]:
                #print(c)
                ck = reverseStructureIndexLookup[c]
                RMArtifactNodes[ck].parentOrderId = k
                RMArtifactNodes[ck].parent = parentNode
                RMArtifactNodes[ck].bookOrderLevel = RMArtifactNodes[k].bookOrderLevel + 1
                
        
            #parentNode=nodeList[k] # for next iteration

        return RMArtifactNodes

# =====================================================================================================================




class AnalysisTool:
    def __init__(self, oslcFolderQueryBase=None, configurationContextUri=None,myRMComponent=None,myRMConnection=None):
        self.RMComponent = myRMComponent
        self.RMConnection = myRMConnection
        self.RMFolder = None
        self.response = None
        self.navFolders = {}
        self.configurationContextUri = configurationContextUri
        self.oslcFolderQueryBase = oslcFolderQueryBase
        self.lookupFolders = {}
        if self.configurationContextUri == None:
            #self.RMConnection.removeConfigurationContextHeader()
            pass
        else:
            self.RMConnection.setConfigurationContextHeader(self.configurationContextUri)
            
            
    def getFolders(self):
        lookupNavFolders = {}
        # Get component configurations
        if (self.configurationContextUri != None):
            self.RMConnection.setConfigurationContextHeader(self.configurationContextUri)
        try:
            self.response = self.RMConnection.session.get(self.oslcFolderQueryBase,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies, timeout=(3,20))
        except ConnectTimeout:
            print('Request has timed out fetching all resources')
        
        g = rdflib.Graph()
        g.parse(data=self.response.text,format='application/rdf+xml')
        for folder, p, o in g.triples((None,  None, NAV.folder)):
            folderTitle = g.value(URIRef(folder),DCTERMS.title)
            folderSubFolderQuery = g.value(URIRef(folder),NAV.subfolders)
            print(f"{folder} {folderTitle} {folderSubFolderQuery}")
            myRootFolder = RMFolder(str(folder))
            myRootFolder.parent = None
            myRootFolder.parentFolderUri = None
            myRootFolder.title = str(folderTitle)
            myRootFolder.subFolderQuery = str(folderSubFolderQuery)
        if (myRootFolder != None):
            print("Rootfolder: ")
            print(myRootFolder.resourceUri)
            print(myRootFolder.parent)
            print(myRootFolder.parentFolderUri)
            print(myRootFolder.title)
            print(myRootFolder.subFolderQuery)
            print()
            folderUri = myRootFolder.resourceUri
            if (folderUri != None):
                self.navFolders = self._getNavFolders(str(folderUri), myRootFolder)
                
    def renderFolderTree(self,folderAttribute=None):
        if folderAttribute == None:
            folderAttribute = 'title'
        for folderUri, myFolder in self.navFolders.items():
            if (myFolder.title == "root"):
                rootFolder = myFolder
                rootFolder.parent = None
            #print(myFolder.title, myFolder.resourceUri, myFolder.parent , type(myFolder))
            #self.lookupFolders.update({myFolder.resourceUri:myFolder.title})
        print(80*"-") 
        print(RenderTree(rootFolder).by_attr(folderAttribute))
        print(80*"-") 
        return
        
    def _getNavFolders(self,folderQuery, parentFolder):
    
        navFolders = {}
        childFolders = {}
        resourceUri = parentFolder.resourceUri
        myParentFolderUri = parentFolder.parentFolderUri
        try:
            self.response = self.RMConnection.session.get(folderQuery,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies, timeout=(3,20))
        except ConnectTimeout:
            print('Request has timed out fetching folders')
        g = rdflib.Graph()
        g.parse(data=self.response.text,format='application/rdf+xml')
        for resourceInfo, p, member in g.triples((None, None,OSLC.ResponseInfo)):
            queryTitle = str(g.value(URIRef(resourceInfo),DCTERMS.title))
        for folder, p, o in g.triples((None,  None, NAV.folder)):
            folderTitle = str(g.value(URIRef(folder),DCTERMS.title))
            folderSubFolders = str(g.value(URIRef(folder),NAV.subfolders))
            #print(f"{folder} {folderTitle} {folderSubFolders}")
            self.lookupFolders.update({str(folder):str(folderTitle)})
            myFolder = RMFolder(folder)
            myFolder.title = str(folderTitle)
            if (folderSubFolders != "None"):
                myFolder.subFolderQuery = str(folderSubFolders)
            myFolder.parent = parentFolder
            myFolder.parentFolderUri = myParentFolderUri
            navFolders.update({str(folder):myFolder})    
 
            myNewParentFolder = myFolder
            myNewFolderQuery = myFolder.subFolderQuery
            if (myNewParentFolder != None):
                if (myNewFolderQuery != None):
                    childFolders = self._getNavFolders(myNewFolderQuery,myNewParentFolder)
                   #print("ChildFolders: ", len(childFolders))
                    if (len(childFolders) > 0):
                        for childUri,childFolder in childFolders.items():
                            navFolders.update({str(childUri):childFolder})
        return navFolders    

class RMComponentCreationApp:
    def __init__(self, myRMConnection, projectAreaName, newComponentName=None):
        self.newRMComponentName = newComponentName
        self.projectAreaName = projectAreaName
        self.projectArea = None
        self.RMConnection = myRMConnection
        self.RMComponent = None
        self.AppInfo = None
        self.RMConnection.fetchServiceProviders()
        self.projectAreasLookup = self.RMConnection.projectAreas
        self.response = None
        
        for pa, name in self.RMConnection.projectAreas.items():
            if str(name) == str(projectAreaName):
                print(pa,name)
                self.projectArea = pa
        
        self.AppInfo = ResourceRequestResult()
        if self.projectAreaName == None:
            for pa, name in self.RMConnection.projectAreas.items():
                self.AppInfo.text = f"Please provide a project area name for {self.RMConnection.hostUri}!\r\n"
                self.AppInfo.text = self.response.text + f"Project area {name} {pa}\r\n"
            self.AppInfo.success = False
            
        
        else: # project are name provided, check validity
            for paUri, pa in self.projectAreasLookup.items():
                #print(paUri, pa.title)
                if str(pa.title) == str(self.projectAreaName):
                    #self.projectArea = self.projectAreasLookup[paUri]
                    self.projectArea = pa
                    self.projectAreaUri = paUri
                    
            if (self.projectArea == None): # invalid projectArea name provided
                self.AppInfo.success = False
                self.AppInfo.text = f"Error: Invalid project area name {self.projectAreaName} provided, no matching project area was found!"
            else:
                self.AppInfo.success = True
                self.AppInfo.text = f"RMTool is set to use project area: {self.projectArea.title} {self.projectArea.projectAreaId}\n\r"
                
        
        
            
        
    def _createComponentOnHost(self,myNewComponentName, componentDescription=None):
        # should get creation factory from rootservices!
        print(f"hosturi: {self.RMConnection.hostUri}")
        print(f"projectAreaId: {self.projectArea.projectAreaId}")
        myComponentCreationFactoryUri = self.RMConnection.hostUri + "/rm/cm/component/ldpc?project=" + self.projectArea.projectAreaId
        RM_CONTEXT_ROOT = self.RMConnection.hostUri + '/rm'
        aNewComponent = RM_CONTEXT_ROOT + "/cm/component"
        aNewnewComponentUri = URIRef(aNewComponent)

        print(f"ComponentCreationFactory: {myComponentCreationFactoryUri}")
        print(f"NewComponentUri: {aNewComponent}")

        myNewRMComponent = None
        rmg = Graph()
        rmg.bind('oslc',OSLC, override=True)
        rmg.bind('oslc_acc',RM_ACC, override=True)
        rmg.bind('oslc_config', OSLC_CONFIG, override=True)
        rmg.bind('oslc_auto',OSLC_AUTO, override=True)
        rmg.bind('process',PROCESS, override=True)
        rmg.bind('rdf',RDF, override=True)
        rmg.bind('xsd',XSD, override=True)
        rmg.bind('dcterms',DCTERMS, override=True)
        rmg.bind('foaf',FOAF, override=True)
        #print(OSLC_CONFIG.Component)
        
        if componentDescription == None:
            componentDescription = "Automatically  Created using Python script"
        else:
            componentDescription = str(componentDescription) # should be rdflib.term
        newComponentCreationUri = URIRef(myComponentCreationFactoryUri)
        title = Literal(myNewComponentName, datatype= RDF.XMLLiteral)
        description = Literal(componentDescription, datatype= RDF.XMLLiteral)
        rmg.add((aNewnewComponentUri,RDF.type,OSLC_CONFIG.Component))
        rmg.add((aNewnewComponentUri,DCTERMS.title, title))
        rmg.add((aNewnewComponentUri,DCTERMS.description, description))
        #rmg.print(format='turtle',encoding='utf-8')

        self.graph = rmg
        thisUser = self.RMConnection.whoami()
        print(f"ThisUser: {thisUser}")
        
        self.RMConnection.talkRDF()
        headers = {}
        #self.RMConnection.session.headers.update({'Accept': 'application/turtle'})
        headers.update({'Accept': 'application/xml'})
        headers.update({'OSLC-Core-Version':'2.0'})
        headers.update({'Content-Type':'application/rdf+xml;charset=UTF-8'}) # ;charset=UTF-8
        headers.update({'Authorization':'Basic'})
        headers.update({'X-com-ibm-team-repository-web-auth-msg':'authrequired'})

        for c in self.RMConnection.session.cookies:
            #print(type(c),c.name, c.value)
            if c.name == 'JSESSIONID':
                jsessionid = c.value
                print(jsessionid)
        headers.update({'X-Jazz-CSRF-Prevent':jsessionid})
        #headers.update({'x-gc-project-id': self.projectAreaId})

        self.RMConnection.session.auth=(self.RMConnection.uid,self.RMConnection.pw)
        self.RMConnection.session.verify=False
    
        print(f"ProjectAreaID: {self.projectArea.projectAreaId}")
        print(f"JSessionId: {jsessionid}")
        print(rmg.serialize(format="application/rdf+xml"))
        #logger.info({projectArea.componentCreationFactoryUri})
        #logger.info(f"Component: {self.title }")
        #logger.info(f"JsessionId: {jsessionid}")
        #for h in myConnection.session.headers:
        #    logger.info({h})
        #for c in myConnection.session.cookies:
        #    logger.info({c})

        #self.response = self.RMConnection.session.post(self.projectArea.rmProjectAreaComponentsURL, allow_redirects=True, data=rmg.serialize(format="application/rdf+xml"), verify=False, cookies=self.RMConnection.session.cookies)
        response = self.RMConnection.session.post(myComponentCreationFactoryUri,
                                                       allow_redirects=True,
                                                       data=rmg.serialize(format="application/rdf+xml"),
                                                       verify=False,
                                                       cookies=self.RMConnection.session.cookies,
                                                       headers=headers)
        self.response = response
        print(response.status_code)
        if response.status_code == 201: 
            
            #self.exists = True
            # location has new component uri
            for header in response.headers:
                #logger.info(header,res.headers[header])
                if (header == "Location"):
                    componentUri = response.headers[header]
                    print(f"New component uri: {componentUri}")
                    myNewRMComponent = RMComponent(componentUri,self.RMConnection)
                    myNewRMComponent.projectAreaUri = self.projectArea.projectAreaUri
                    #myNewRMComponent.serviceProvider = self.projectArea.serviceProviderUri
                    myNewRMComponent.projectAreaName = self.projectAreaName
                    myNewRMComponent.connect(self.RMConnection, componentUri)
                    myConnectResult = ResourceRequestResult()

                    
                    myConnectResult = myNewRMComponent.fetchRMComponentConfigurations()
                    if (len(myNewRMComponent.allConfigurationsLookup) == 1):
                        for k,v in myNewRMComponent.allConfigurationsLookup.items():
                            print(k,v)
                            myNewRMComponent.initialStreamUri = k
                    #myNewRMComponent.about()
                    #myNewRMComponent._fetchRMComponentFromUri(componentUri)
                    
                    #myNewRMComponent.uri = componentUri
                    splitTokens = componentUri.split("/")
                    #print(len(splitTokens))
                    myNewRMComponent.identifier = splitTokens[len(splitTokens)-1]
                    # InitialStreamId is typically identical to componentId?
                    ## Error, must fetch initial stream from component!!!!
                    print(f"host uri {self.projectArea.hostUri}")
                    print(f"component identifier: {myNewRMComponent.identifier }")
                    #myInitialStreamUri = self.projectArea.hostUri + '/rm/cm/stream/' + initialStreamId
                    print(f"NewComponent Initial Stream: {myNewRMComponent.initialStreamUri}")
                    #self.RMComponent.initialStreamUri = self.projectArea.hostUri + '/rm/cm/stream/' + initialStreamId
                    #myNewRMComponent.initializeTypeSystem()
                    myNewRMComponent.initialized = False
                    
        #logger.info(f"Status code: {res.status_code}")
        #logger.info(f"Status Message: {res.text}")
        #print(res.text)
        #myRequestResponse = ResourceRequestResult()
        #myRequestResponse= self.RMComponent.connect(self.RMConnection)
        
        
        #self.initializeTypeSystem()
        return myNewRMComponent
        
    