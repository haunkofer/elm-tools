from elm_tools.ELMUtilities import getIdentifierFromResourceUri,getHostUriFromResourceUri,normalizePvName,ResourceRequestResult
from elm_tools._RMComponent import RMComponent
from elm_tools._RDFDefinitions import *


#start Logging
import logging
import sys
logger = logging.getLogger()
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s', 
                              '%m-%d-%Y %H:%M:%S')

#stdout_handler = logging.StreamHandler(sys.stdout)
#stdout_handler.setLevel(logging.DEBUG)
#stdout_handler.setFormatter(formatter)

file_handler = logging.FileHandler('RMProjectArea.log')
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)

logger.addHandler(file_handler)
#logger.addHandler(stdout_handler)

class RMProjectArea:
    def __init__(self, projectAreaUri, RMConnection=None, title=None): # def __init__(self,name,hostUri,projectAreaId):
        self.projectAreaUri = str(projectAreaUri) # unique id
        self.resourceUriUri = str(projectAreaUri) # unique id
        self.hostUri = None # hostUri # "https://rb-alm-12-d.de.bosch.com"
        self.title = title #str(name)
        self.projectAreaName = title
        #self.projectAreaUri = hostUri + "/gc/process/project-areas/" + projectAreaId # e.g. "https://rb-alm-02-t3.de.bosch.com/gc/process/project-areas/_rYgwYKPmEemBOr27eOttwg"
        self.projectAreaId = None # projectAreaId # e.g. "_rYgwYKPmEemBOr27eOttwg"
        #self.RMComponentCreationFactoryUri = None
        self.rmProjectAreaComponentsURL = None
        self.serviceProviderXML = None #str(serviceProviderXML)
        self.componentContainers = {}
        self.componentLookup = {} # lookup title for component resurce uri
        self.RMConnection = RMConnection
        self.configurationContext = None
        self.response = None
        self.connectResult = None
        
    def connect(self,RMConnection, configurationContext= None):
        connectResult = ResourceRequestResult()
        self.RMConnection = RMConnection
        self.configurationContext = configurationContext
        self.RMConnection.configurationContextUri = configurationContext
        connectResult = self.fetchDisconnetedComponents()
        self.connectResult = connectResult
        return connectResult
        
    def fetchDisconnetedComponents(self):
        # fetch components and store them in component containers
        # store componentUri and title in componentLookup
        # Do NOT fetch the configurations for the component
        fetchResult = ResourceRequestResult()
        if (self.projectAreaUri == None):
            fetchResult.text = "Error, missing projectAreaUri"
            fetchResult.success = False
        else:
            logger.info(f"RMProjectArea: Fetching components for: {self.projectAreaUri}")
            self.projectAreaId = getIdentifierFromResourceUri(self.projectAreaUri)
            self.hostUri = getHostUriFromResourceUri(self.projectAreaUri)
            self.rmProjectAreaComponentsURL = self.hostUri + "/rm/cm/component/ldpc?project=" + self.projectAreaId # rootservice?
            #print(rmProjectAreaComponentsURL)
            #print(self.RMConnection.connected)
            if (self.RMConnection.connected == True):
                
                self.response = self.RMConnection.session.get(self.rmProjectAreaComponentsURL,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies)
                #print(self.response.status_code, self.response.text)
                if (self.response.status_code == 200):
                    fetchResult.status = self.response.status_code
                    fetchResult.success = True
                    fetchResult.text = self.response.text
                    
                    g = rdflib.Graph()
                    g.parse(data=self.response.text,format='application/rdf+xml')
                    #print(len(g))
                    #componentLookup={}
                    #componentContainers= {}
                    components = {}
                    #myComponent.Id = rawGraph.value(URIRef(componentUri),OSLC.shortId)
                    for container, p, ldpContainer in g.triples((None,  RDF.type, LDP.BasicContainer)):
                        #print(f"{container} is: {ldpContainer}")
                        for c, p, comp in g.triples((container,  LDP.contains, None)):
                            #print(f"Container {container} contains: {comp}")
                            for c, hasTitle, title in g.triples((comp,  DCTERMS.title, None)):
                                #print(f"Component {comp} has title: {title}")
                                self.componentLookup.update({str(comp):str(title)})
                                myRMComponent = RMComponent(str(comp),self.RMConnection)
                                myRMComponent.title = str(title)
                                #myRMComponent.connect(self.RMConnection,self.configurationContext)
                                #myRMComponent.fetchRMComponentConfigurations()
                                components.update({str(comp):myRMComponent})
                        self.componentContainers.update({str(container):components})
                else:
                    logger.error(self.response.status_code)
                    fetchResult.status = self.response.status_code
                    fetchResult.success = False
                    fetchResult.text = self.response.text
                    #print(self.response.status_code, self.response.text)
        
        return fetchResult
        
    def __str__(self):
        # do some useful things with label
        return self.title
    
    def about(self):
        print("title (deprecated): ", self.title, type(self.title))
        print("projectAreaName: ", self.projectAreaName, type(self.projectAreaName))
        print("hostUri: ",self.hostUri, type(self.hostUri))
        print(f"rmProjectAreaComponentsURL: {self.rmProjectAreaComponentsURL} { type(self.rmProjectAreaComponentsURL)}")
        print("serviceProviderXML: ", self.serviceProviderUri, type(self.serviceProviderUri))
        print("projectAreaUri: ", self.projectAreaUri, type(self.projectAreaUri))
        print("resourceUri: ", self.resourceUri, type(self.resourceUri))
        
    def connectAllComponents(self):
        # fetch components and store them in component containers
        # store componentUri and title in componentLookup
        myStatus_code = 200 # default for OK
        if (self.projectAreaUri == None):
            logger.error("Error, missing projectAreaUri")
        else:
            logger.info(f"RMProjectArea: Fetching and Connect components for: {self.projectAreaUri}")
            self.projectAreaId = getIdentifierFromResourceUri(self.projectAreaUri)
            print(self.projectAreaId)
            self.hostUri = getHostUriFromResourceUri(self.projectAreaUri)
            print(self.hostUri)
            self.rmProjectAreaComponentsURL = self.hostUri + "/rm/cm/component/ldpc?project=" + self.projectAreaId # rootservice?
            #print(rmProjectAreaComponentsURL)
            #print(self.RMConnection.connected)
            if (self.RMConnection.connected == True):
                self.response = self.RMConnection.session.get(self.rmProjectAreaComponentsURL,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies)
                #print(self.response.status_code, self.response.text)
                if (self.response.status_code == 200):
                    g = rdflib.Graph()
                    g.parse(data=self.response.text,format='application/rdf+xml')
                    #print(len(g))
                    #componentLookup={}
                    #componentContainers= {}
                    components = {}
                    #myComponent.Id = rawGraph.value(URIRef(componentUri),OSLC.shortId)
                    for container, p, ldpContainer in g.triples((None,  RDF.type, LDP.BasicContainer)):
                        #print(f"{container} is: {ldpContainer}")
                        for c, p, comp in g.triples((container,  LDP.contains, None)):
                            #print(f"Container {container} contains: {comp}")
                            for c, hasTitle, title in g.triples((comp,  DCTERMS.title, None)):
                                #print(f"Component {comp} has title: {title}")
                                self.componentLookup.update({str(comp):str(title)})
                                myRMComponent = RMComponent(str(comp),self.RMConnection)
                                myRMComponent.title = str(title)
                                myRMComponent.connect(self.RMConnection,self.configurationContext)
                                status = myRMComponent.fetchShallowRMComponentConfigurations()
                                components.update({str(comp):myRMComponent})
                        self.componentContainers.update({str(container):components})
                else:
                    logger.error(self.response.status_code)
                    myStatus_code = self.response.status_code
                        
                        

        
        
        #return self may be should return true for success
        
        