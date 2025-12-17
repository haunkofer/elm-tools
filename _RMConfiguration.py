from urllib.parse import urlparse
from elm_tools._RDFDefinitions import *
from elm_tools.ELMUtilities import getIdentifierFromResourceUri,getHostUriFromResourceUri,normalizePvName,ResourceRequestResult
 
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
 
file_handler = logging.FileHandler('RMConfiguration.log')
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)
 
logger.addHandler(file_handler)
#logger.addHandler(stdout_handler)
 
 
 
class RMConfiguration:
    def __init__(self,resourceUri=None, myRMConnection=None):
        self.resourceUri = resourceUri
        self.RMConnection = myRMConnection
        self.connected = False
        self.domain =  "RM"
        self.uri = resourceUri # https://rb-alm-02-t3.de.bosch.com/gc/stream/4608, should be mandatory
        self.resourceUri = resourceUri # https://rb-alm-02-t3.de.bosch.com/gc/stream/4608, should be mandatory
        self.identifier = None # e.g. 4608, should be mandatory
        self.mutable = None # Default value, indicates a stream configuration, baselines are unmutable
        self.archived = None # Default value
        self.type = None # http://open-services.net/ns/config#Stream # Defaults to (local) Stream'
        self.wasDerivedFrom = None # baselineuri, should be mandatory
        self.baselineOfStream = None # only for baselines
        self.previousBaseline = None
        self.selections = None
        self.overrides = None
        self.acceptedBy = None
        #self.instanceShape = None
        self.title = None # "sample configuration (stream or baseline) 001", must be unique within a projectarea, should be mandatory
        #self.globalUri = None # globally unique uri, without any server or tool dependency, currently not used
        #self.componentId = None # the id of the component belongs to e.g. 4607, helper attribute, should be mandatory
        self.component = None # https://rb-alm-02-t3.de.bosch.com/gc/component/4607, should be mandatory
        self.componentName = None # currently not used
        self.description = None # a meaningful optional description
        self.projectAreaName = None
        self.projectArea = None # projetareauri, should be mandatory
        self.accessContext = None
        self.created = None # creation date
        self.creator = None 
        self.modified = None
        self.serviceProviderXML = None
        #self.tags = [] # "tag1, tag2, tag3, tags/tag1, tags/tag2", all in lowercases, no spaces allowed
        # custom attributes
        #self.pvName = None # pure::variants unique name
        #self.pvRestriction = None # pure::variants restrition expression in pvScl
        #self.pvConstraints = None
        #self.pvVariants = None
        # custom links
        #self.links = []
        #self.partContributions = [] # still needed?
        self.RMCollections = {}
        self.RMBaseArtifactsOnly = {}
        self.RMArtifactsInCollections = {}
        self.queryCapabilities = {}
        #self.childProxyComponentStructure = {}
        
        # maintenance
        self.rawGraph = None
        self.response = None
        
    def about(self):
        print("domain: ", self.domain, type(self.domain))
        print("identifier: ", self.identifier, type(self.identifier))
        print("uri: ", self.uri, type(self.uri))
        print("resourceUri: ", self.resourceUri, type(self.resourceUri))
        print("mutable: ", self.mutable , type(self.mutable))
        print("archived: ", self.archived, type(self.archived))
        print("wasDerivedFrom: ", self.wasDerivedFrom , type(self.wasDerivedFrom))
        print("previousBaseline: ", self.previousBaseline , type(self.previousBaseline))
        print("baselineOfStream: ", self.baselineOfStream , type(self.baselineOfStream))
        print("overrides: ", self.overrides , type(self.overrides))
        print("acceptedBy: ", self.acceptedBy , type(self.acceptedBy))
        print("title: ", self.title , type(self.title))
        print("type: ", self.type, type(self.type))
        print("serviceProviderXML: ", self.serviceProviderXML, type(self.serviceProviderXML))
        print("selections: ", self.selections , type(self.selections))
        print("component: ", self.component , type(self.component ))
        print("componentName: ", self.componentName , type(self.componentName ))
        
        #print("branch: ", self.branch , type(self.branch))
        print("description: ", self.description , type(self.description))
        print("projectAreaName: ", self.projectAreaName , type(self.projectAreaName))
        print("projectArea", self.projectArea , type(self.projectArea))
        #print("teamArea: ", self.teamArea , type(self.teamArea))
        print("accessContext: ", self.accessContext , type(self.accessContext))
        print("created: ", self.created , type(self.created))
        print("creator: ", self.creator , type(self.creator))
        print("modified: ", self.modified, type(self.modified))
        #print("tags: ", self.tags , type(self.tags))
        #print("-   custom attributes -")
        #print("pvName: ", self.pvName , type(self.pvName))
        #print("pvRestriction: ", self.pvRestriction , type( self.pvRestriction))
        #print("pvConstraints: ", self.pvConstraints , type(self.pvConstraints))
        #print("pvVariants: ", self.pvVariants , type(self.pvVariants))
        # custom links
        #print("links: ", self.links, type(self.links))
        # configurations
        #print("baselines: ", self.baselines , type(self.baselines))
        #print("personalStreams: ", self.personalStreams , type(self.personalStreams))
        #print("partContributions: ", self.partContributions , type(self.partContributions))
        #self.childProxyComponentStructure = {}
        #self.rawGraph = ""        
#    def __str__(self):
#        # do some useful things with label
#        return self.title
#    def fillValuesFromRaw(self):
#        print(self.rawGraph)
    def getProperties(self):
        p = {}
        p.update({"domain" : str(self.domain)})
        p.update({"identifier": str(self.identifier)})
        p.update({"uri": str(self.uri)})
        p.update({"title": str(self.title) })
        p.update({"mutable": str(self.mutable)})
        p.update({"archived": str(self.archived)})
        p.update({"wasDerivedFrom": str(self.wasDerivedFrom )})
        p.update({"previousBaseline": str(self.previousBaseline) })
        p.update({"baselineOfStream": str(self.baselineOfStream) })
        p.update({"overrides": str(self.overrides )})
        p.update({"acceptedBy": str(self.acceptedBy)})
        p.update({"type":str(self.type) })
        p.update({"serviceProviderXML": str(self.serviceProviderXML)})
        p.update({"selections": str(self.selections )})
        p.update({"component": str(self.component)})
        p.update({"componentName": str(self.componentName) })
        #p.update({"branch: ": self.branch , type(self.branch))
        p.update({"description": str(self.description )})
        p.update({"projectAreaName": str(self.projectAreaName)})
        p.update({"projectArea": str(self.projectArea) })
        #p.update({"teamArea: ", self.teamArea , type(self.teamArea))
        p.update({"accessContext": str(self.accessContext) })
        p.update({"created": str(self.created)})
        p.update({"creator": str(self.creator) })
        p.update({"modified": str(self.modified)})
        return p
 
    def connect(self, myRMConnection, resourceUri=None):
        if self.connected:
            pass
        else:
            self.RMConnection = myRMConnection
            self.connected = True
        
        myConnectConfigurationResponse = ResourceRequestResult()
        myConnectResponse = ResourceRequestResult()
        myConnectConfigurationResponse = self.fetchRMConfigurationFromUri(resourceUri)
        myConnectResponse = self.fetchQueryCapabilities()
        return myConnectConfigurationResponse
    

        #myFetchResponse = ResourceRequestResult()
        #myRMConfiguration = RMConfiguration()
        #myRMConfiguration.connect(str(configurationUri))
        """
        response = self.RMConnection.session.get(
            self.resourceUri,
            allow_redirects=True,
            verify=False,
            cookies=myRMConnection.session.cookies
        )
        
        #myFetchResponse.status = response.status_code
        #myFetchResponse.text = response.text
        if (response.status_code == 200):
            #myFetchResponse.success = True
            # ComponentConfiguration Info
            g = Graph()
            g.parse(data=response.text,format='application/rdf+xml')
            #print(len(g))
            #RMConfiguration.uri = configurationUri
            myRMConfiguration.identifier = str(g.value(URIRef(configurationUri),DCTERMS.identifier))
            myRMConfiguration.title = str(g.value(URIRef(configurationUri),DCTERMS.title))
            myRMConfiguration.projectArea = str(g.value(URIRef(configurationUri),PROCESS.projectArea))
            myRMConfiguration.type = str(g.value(URIRef(configurationUri),RDF.type))
            myRMConfiguration.wasDerivedFrom = str(g.value(URIRef(configurationUri),PROV.wasDerivedFrom))
            myRMConfiguration.previousBaseline = str(g.value(URIRef(configurationUri),OSLC_CONFIG.previousBaseline))
            myRMConfiguration.baselineOfStream = str(g.value(URIRef(configurationUri),OSLC_CONFIG.baselineOfStream))
            myRMConfiguration.streams = str(g.value(URIRef(configurationUri),OSLC_CONFIG.streams))
            myRMConfiguration.selections = str(g.value(URIRef(configurationUri),OSLC_CONFIG.selections))
            myRMConfiguration.acceptedBy = g.value(URIRef(configurationUri),OSLC_CONFIG.acceptedBy)
            myRMConfiguration.overrides = str(g.value(URIRef(configurationUri),OSLC_CONFIG.overrides))
            myRMConfiguration.created = str(g.value(URIRef(configurationUri),DCTERMS.created))
            myRMConfiguration.creator = str(g.value(URIRef(configurationUri),DCTERMS.creator))
            myRMConfiguration.accessContext = str(g.value(URIRef(configurationUri),ACC.accessContext))
            myRMConfiguration.serviceProviderXML = str(g.value(URIRef(configurationUri),OSLC.serviceProvider))
            myRMConfiguration.component = g.value(URIRef(configurationUri),OSLC_CONFIG.component)
        else:
            pass
            #myFetchResponse.success = False

        #return myRMConfiguration, myFetchResponse
        """

        
    def fetchRMConfigurationFromUri(self, configurationUri):
        myFetchResponse = ResourceRequestResult()
        myFetchResponse.success = False
        if self.connected:
            #print("Connected...")
            #print(configurationUri)
            headers_oslc_2_0 = {'Accept': 'text/xml',
                                'OSLC-Core-Version': '2.0',
                                'Authorization':'Basic',
                                'Content-Type': 'application/x-www-form-urlencoded; charset=utf-8'}
            self.response = self.RMConnection.session.get(configurationUri,
                                                          allow_redirects=True,
                                                          verify=False,
                                                          headers=headers_oslc_2_0,
                                                          cookies=self.RMConnection.session.cookies)
            myFetchResponse.status = self.response.status_code
            myFetchResponse.text = self.response.text
            if (self.response.status_code == 200):
                myFetchResponse.success = True
                # ComponentConfiguration Info
                g = rdflib.Graph()
                g.parse(data=self.response.text,format='application/rdf+xml')
                #print(len(g))
                self.uri = configurationUri
                self.identifier = str(g.value(URIRef(configurationUri),DCTERMS.identifier))
                self.title = str(g.value(URIRef(configurationUri),DCTERMS.title))
                self.projectArea = str(g.value(URIRef(configurationUri),PROCESS.projectArea))
                self.type = str(g.value(URIRef(configurationUri),RDF.type))
                self.wasDerivedFrom = str(g.value(URIRef(configurationUri),PROV.wasDerivedFrom))
                self.previousBaseline = str(g.value(URIRef(configurationUri),OSLC_CONFIG.previousBaseline))
                self.baselineOfStream = str(g.value(URIRef(configurationUri),OSLC_CONFIG.baselineOfStream))
                self.streams = str(g.value(URIRef(configurationUri),OSLC_CONFIG.streams))
                self.selections = str(g.value(URIRef(configurationUri),OSLC_CONFIG.selections))
                self.acceptedBy = g.value(URIRef(configurationUri),OSLC_CONFIG.acceptedBy)
                self.overrides = str(g.value(URIRef(configurationUri),OSLC_CONFIG.overrides))
                self.created = str(g.value(URIRef(configurationUri),DCTERMS.created))
                self.creator = str(g.value(URIRef(configurationUri),DCTERMS.creator))
                #self.accessContext = str(g.value(URIRef(configurationUri),ACC.accessContext))
                self.accessContext = str(g.value(URIRef(configurationUri),RM_ACC.accessContext))
                self.serviceProviderXML = str(g.value(URIRef(configurationUri),OSLC.serviceProvider))
                self.component = g.value(URIRef(configurationUri),OSLC_CONFIG.component)
            else:
                myFetchResponse.success = False
                
        return myFetchResponse
 
    def fetchRMConfiguration(self):
        myFetchResponse = ResourceRequestResult()
        if self.connected:
            #print("Connected...")
            #print(configurationUri)
            configurationUri = self.uri
            headers_oslc_2_0 = {'Accept': 'text/xml',
                                'OSLC-Core-Version': '2.0',
                                'Authorization':'Basic',
                                'Content-Type': 'application/x-www-form-urlencoded; charset=utf-8'}
            self.response = self.RMConnection.session.get(configurationUri,
                                                          allow_redirects=True,
                                                          verify=False,
                                                          headers=headers_oslc_2_0,
                                                          cookies=self.RMConnection.session.cookies)
            myFetchResponse.status = self.response.status_code
            myFetchResponse.text = self.response.text
            if (self.response.status_code == 200):
                myFetchResponse.success = True
                self.rawGraph = self.response.text
                # ComponentConfiguration Info
                g = rdflib.Graph()
                g.parse(data=self.response.text,format='application/rdf+xml')
                #print(len(g))
                self.identifier = str(g.value(URIRef(configurationUri),DCTERMS.identifier))
                self.title = str(g.value(URIRef(configurationUri),DCTERMS.title))
                self.projectArea = str(g.value(URIRef(configurationUri),PROCESS.projectArea))
                self.type = str(g.value(URIRef(configurationUri),RDF.type))
                self.wasDerivedFrom = str(g.value(URIRef(configurationUri),PROV.wasDerivedFrom))
                self.previousBaseline = str(g.value(URIRef(configurationUri),OSLC_CONFIG.previousBaseline))
                self.baselineOfStream = str(g.value(URIRef(configurationUri),OSLC_CONFIG.baselineOfStream))
                self.streams = str(g.value(URIRef(configurationUri),OSLC_CONFIG.streams))
                self.selections = str(g.value(URIRef(configurationUri),OSLC_CONFIG.selections))
                self.acceptedBy = g.value(URIRef(configurationUri),OSLC_CONFIG.acceptedBy)
                self.overrides = str(g.value(URIRef(configurationUri),OSLC_CONFIG.overrides))
                self.created = str(g.value(URIRef(configurationUri),DCTERMS.created))
                self.creator = str(g.value(URIRef(configurationUri),DCTERMS.creator))
                self.accessContext = str(g.value(URIRef(configurationUri),ACC.accessContext))
                self.serviceProviderXML = str(g.value(URIRef(configurationUri),OSLC.serviceProvider))
                self.component = g.value(URIRef(configurationUri),OSLC_CONFIG.component)
            else:
                myFetchResponse.success = False
                
        return myFetchResponse
    
    
    def fetchQueryCapabilities(self):
        headers_oslc_2_0 = {'Accept': 'text/xml',
                                'OSLC-Core-Version': '2.0',
                                'Authorization':'Basic',
                                'Content-Type': 'application/x-www-form-urlencoded; charset=utf-8'}
        myFetchResponse = ResourceRequestResult()
        myFetchResponse.success = False
        if (self.serviceProviderXML == None):
            # print(f"RMConfiguration: No serviceProviderXML found for configuration {str(self.uri)} of component {str(self.componentName)}")
            #logger.error(f"No serviceProviderXML found for configuration {str(self.uri)} of component {str(self.componentName)}")
            myFetchResponse.text = f"No serviceProviderXML found for configuration {str(self.uri)} of component {str(self.componentName)}"
        else:
            if (self.serviceProviderXML != "None"):
                configurationServiceProvider = self.serviceProviderXML
                myFetchResponse.text = f"RMConfiguration: ServiceProviderXML found for configuration {str(self.uri)} of component {str(self.componentName)}"
                #logger.info(f"RMConfiguration: Fetch QueryCapabilities for Configuration: {self.title} using ConfigurationContext {self.uri}")
                self.RMConnection.setConfigurationContextHeader(self.uri)
                self.response = self.RMConnection.session.get(configurationServiceProvider,
                                                              allow_redirects=True,
                                                              verify=False,
                                                              headers=headers_oslc_2_0,
                                                              cookies=self.RMConnection.session.cookies)
                myFetchResponse.status = self.response.status_code
                myFetchResponse.text = self.response.text
                if (self.response.status_code == 200):
                    myFetchResponse.success = True
                    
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
                            self.queryCapabilities.update({str(myType):myQC})
                else:
                    myFetchResponse.success = False
                    
        return myFetchResponse
    
class RMStream(RMConfiguration):
    def __init__(self):
        # configurations
        self.baselines = [] # only valid, if configuration is an open configuration (stream)
        self.personalStreams = [] # only valid, if configuration is an open configuration (stream)
        pass

class RMBaseline(RMConfiguration):
    def __init__(self):
        self.promotionLevel = 0 # 1:do not archive, .. 100: published for public
        pass
    
class LDPPart():
    def __init__(self,ldpPartUri):
        self.ldpPartUri = ldpPartUri
        self.memberConfigurationUri = None
        self.contributionOrder = None
        pass
    
class QueryCapability:
    def __init__(self):
        self.resource = None
        self.types = []
        self.title = None
        self.queryBase = None
