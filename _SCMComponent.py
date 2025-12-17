# version 0.1
#from _GCMConnection import GCMConnection
#from _GCMProjectArea import GCMProjectArea
from _SCMConfiguration import SCMConfiguration
#from _ProductItem import VDMStructure
#from _ProductItem import VDMStructureMemberNode

from urllib.parse import urlparse

from _RDFDefinitions import *
from ELMUtilities import normalizePvName
from ELMUtilities import ResourceRequestResult

"""
import rdflib
from rdflib import Graph
from rdflib import Literal
from rdflib import RDF
from rdflib import RDFS
from rdflib import URIRef
from rdflib import  import *
"""

#from rdflib.namespace import FOAF, XSD, DC, DCTERMS, OWL, RDF, RDFS, TIME, XMLNS, XSD, PROV

"""
# Define Namespaces
OSLC = rdflib.Namespace('http://open-services.net/ns/core#')
OSLC_ACC = rdflib.Namespace('http://open-services.net/ns/acc#')
OSLC_CONFIG = rdflib.Namespace('http://open-services.net/ns/config#')
OSLC_CONFIG_EXT = rdflib.Namespace('http://open-services.net/ns/config_ext#')
PROCESS = rdflib.Namespace('http://jazz.net/ns/process#')
OSLC_AUTO = rdflib.Namespace('http://open-services.net/ns/auto#')
OSLC_DISC = rdflib.Namespace('http://open-services.net/xmlns/discovery/1.0/')
DCTERMS = rdflib.Namespace('http://purl.org/dc/terms/')
#
GC_PART =  rdflib.Namespace('https://rb-alm-02-t3.de.bosch.com/gc/part/')
"""


class SCMComponent:
    def __init__(self, GCMConnection=None):
        self.Id = None # e.g. 4607, should be mandatory
        self.identifier = None # internal identifier
        self.domain =  "SCM"
        self.type = None
        self.connected = False
        self.title = None # "sample component 001", must be unique within a projectarea, should be mandatory
        self.uri = None # https://rb-alm-02-t3.de.bosch.com/gc/component/4607, should be mandatory
        #self.globalUri = "" # globally unique uri, without any server or tool dependency, currently not used
        self.description = None # a meaningful optional description
        self.projectAreaName = None # Label
        self.projectAreaUri = None # projectareauri, should be mandatory
        self.serviceProvider = None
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
        self.allConfigurations = {} # contains all configurations
        self.configurations = None
        self.configurationUri = None # uri for fetching the componentsConfigurations
        self.streams = [] # the components streams (variants and versions)
        self.baselines = [] # the components baselines (variants and versions)
        self.historyTreeRootNode = False
        #self.personalStreams = []
        #self.orderedContributionList = [] # more a dictionary
        self.rawGraph = None
        self.initialized = False
        self.GCMConnection = GCMConnection
        self.SCMConnetion = None
        self.response = None

    def about(self):
        print("Connected:", self.connected, type(self.connected))
        print("Id:", self.Id, type(self.Id))
        print("identifier:", self.identifier,type(self.identifier))
        print("title:",self.title,type(self.title))
        print("domain:", self.domain,type(self.domain))
        print("type:", self.type,type(self.type))
        print("uri:", self.uri,type(self.uri))
        #print(self.globalUri,type(self.identifier))
        print("configurations:", self.configurations,type(self.configurations))
        print("description:", self.description,type(self.description))
        print("projectAreaName:", self.projectAreaName,type(self.projectAreaName))
        print("projectAreaUri:", self.projectAreaUri,type(self.projectAreaUri))
        print("accessContext:", self.accessContext,type(self.accessContext))
        print("serviceProvider:", self.serviceProvider,type(self.serviceProvider))
        print("archived:", self.archived,type(self.archived))
        print("creator:", self.creator,type(self.identifier))
        print("created:", self.created,type(self.created))
        print("modified:", self.modified,type(self.modified))
        print("pvName:", self.pvName,type(self.pvName))
        print("pvRestriction:", self.pvRestriction,type(self.pvRestriction))
        print("pvConstraints:", self.pvConstraints,type(self.pvConstraints))
        print("pvVariants:", self.pvVariants,type(self.pvVariants))
        print("tags:", self.tags,type(self.tags))
        print("links:", self.links,type(self.links))
        print("streams:", self.streams,type(self.streams))
        print("baselines:", self.baselines,type(self.baselines))
        #print(self.personalStreams)
        #print(self.orderedContributionList)
        
    def connect(self, SCMConnection, componentUri):
        myResponse = ResourceRequestResult()
        self.SCMConnection = SCMConnection
        self.uri = componentUri
        if self.SCMConnection is None:
            print(f"No SCM Connection exist!")
            self.connected = False
        else:
            self.connected = True
            if self.uri is None:
                print(f"No ComponentUri exists")
            else:
                myResponse = self._fetchComponentInfo(componentUri)
                print(myResponse.status)

    def _fetchComponentInfo(self, componentUri):
        myResponse = ResourceRequestResult()
        self.uri = str(componentUri)
        if self.SCMConnection is None:
            myResponse.text = "No SCM Connection exist!"
            print(f"No SCM Connection exist!")
        else:
            if self.uri is None:
                print(f"No ComponentUri exists")
                myResponse.appendText("No ComponentUri exists")
            else:
                self.response = self.SCMConnection.session.get(self.uri, allow_redirects=True, verify=False, cookies=self.SCMConnection.session.cookies, timeout=(3,10))
                print(self.response.status_code)
                print(self.response.text)
                if (self.response.status_code == 200):
                    myResponse.success = True
                    g = rdflib.Graph()
                    g.parse(data=self.response.text,format='application/rdf+xml')
                    componentUri = URIRef(self.uri)
                    self.identifier = str(g.value(componentUri, DCTERMS.identifier))
                    self.title = str(g.value(componentUri, DCTERMS.title))
                    self.description = str(g.value(componentUri, DCTERMS.description))
                    self.projectAreaUri = str(g.value(componentUri, PROCESS.projectArea))
                    self.erviceProvider = str(g.value(componentUri, PROCESS.projectArea))
                    self.type = str(g.value(componentUri, RDF.type))
                    self.accessContext = str(g.value(componentUri, ACC.accessContext ))
                    myResponse.text = self.response.text
                else:
                    myResponse.success = False
        return myResponse