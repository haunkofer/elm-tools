from urllib.parse import urlparse

from elm_tools._RDFDefinitions import *
from elm_tools.ELMUtilities import normalizePvName

from elm_tools._GCMConnection import GCMConnection
"""
import rdflib
from rdflib import Graph
from rdflib import Literal
from rdflib import RDF
from rdflib import RDFS
from rdflib import URIRef
from rdflib import BNode
from rdflib.namespace import FOAF, XSD, DC, DCTERMS, OWL, RDF, RDFS, TIME, XMLNS, XSD, PROV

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

class SCMConfiguration:
    def __init__(self, SCMConnection=None):
        self.domain =  "Source Configuration Management"
        self.Id = None # e.g. 4608, should be mandatory
        self.mutable = True # Default value, indicates a stream configuration, baselines are unmutable
        self.archived = False # Default value
        self.wasDerivedFrom = None # baselineuri, should be mandatory
        self.baselineOfStream = None
        self.previousBaseline = None
        self.instanceShape = None
        self.title = None # "sample configuration (stream or baseline) 001", must be unique within a projectarea, should be mandatory
        self.type = "http://open-services.net/ns/config#Stream" # Defaults to (local) Stream'
        self.uri = None # https://rb-alm-02-t3.de.bosch.com/gc/stream/4608, should be mandatory
        self.globalUri = None # globally unique uri, without any server or tool dependency, currently not used
        self.componentId = None # the id of the component belongs to e.g. 4607, helper attribute, should be mandatory
        self.componentUri = None # https://rb-alm-02-t3.de.bosch.com/gc/component/4607, should be mandatory
        self.branch = None # currently not used
        self.description = None # a meaningful optional description
        self.projectAreaName = None
        self.projectAreaUri = None # projetareauri, should be mandatory
        self.accessContext = None
        self.teamArea = None
        self.createdBy = None
        self.createdOn = None
        self.modifiedOn = None
        self.tags = [] # "tag1, tag2, tag3, tags/tag1, tags/tag2", all in lowercases, no spaces allowed
        # custom attributes
        self.pvName = None # pure::variants unique name
        self.pvRestriction = None # pure::variants restrition expression in pvScl
        self.pvConstraints = None
        self.pvVariants = None
        # custom links
        self.links = []
        self.partContributions = [] # still needed?
        self.memberParts = {}
        #self.childProxyComponentStructure = {}
        self.rawGraph = None
        self.GCMConnection = GCMConnection
        self.res = None

    def about(self):
        print("domain: ", self.domain, type(self.domain))
        print("Id: ", self.Id , type(self.Id))
        print("mutable: ", self.mutable , type(self.mutable))
        print("archived: ", self.archived, type(self.archived))
        print("wasDerivedFrom: ", self.wasDerivedFrom , type(self.wasDerivedFrom))
        print("previousBaseline: ", self.previousBaseline , type(self.previousBaseline))
        print("baselineOfStream: ", self.baselineOfStream , type(self.baselineOfStream))
        print("instanceShape: ", self.instanceShape , type(self.instanceShape))
        print("title: ", self.title , type(self.title))
        print("type: ", self.type, type(self.type))
        print("uri: ", self.uri, type(self.uri))
        print("globalUri: ", self.globalUri , type(self.globalUri))
        print("componentId: ", self.componentId , type(self.componentId ))
        print("componentUri: ", self.componentUri , type(self.componentUri))
        print("branch: ", self.branch , type(self.branch))
        print("description: ", self.description , type(self.description))
        print("projectAreaName: ", self.projectAreaName , type(self.projectAreaName))
        print("projectAreaUri", self.projectAreaUri , type(self.projectAreaUri))
        print("teamArea: ", self.teamArea , type(self.teamArea))
        print("accessContext: ", self.accessContext , type(self.accessContext))
        print("createdBy: ", self.createdBy , type(self.createdBy))
        print("createdOn: ", self.createdOn , type(self.createdOn))
        print("modifiedOn: ", self.modifiedOn, type(self.modifiedOn))
        print("tags: ", self.tags , type(self.tags))
        print("-   custom attributes -")
        print("pvName: ", self.pvName , type(self.pvName))
        print("pvRestriction: ", self.pvRestriction , type( self.pvRestriction))
        print("pvConstraints: ", self.pvConstraints , type(self.pvConstraints))
        print("pvVariants: ", self.pvVariants , type(self.pvVariants))
        # custom links
        print("links: ", self.links, type(self.links))
        # configurations
        #print("baselines: ", self.baselines , type(self.baselines))
        #print("personalStreams: ", self.personalStreams , type(self.personalStreams))
        print("partContributions: ", self.partContributions , type(self.partContributions))
        #self.childProxyComponentStructure = {}
        #self.rawGraph = ""
        
#    def __str__(self):
#        # do some useful things with label
#        return self.title
#    def fillValuesFromRaw(self):
#        print(self.rawGraph)


    def fetchSCMConfigurationFromUri(self,configurationUri):
            if self.GCMConnection.connected:
                #print("Connected...")
                #print(configurationUri)

                self.res = self.GCMConnection.session.get(configurationUri,allow_redirects=True, verify=False, cookies=self.SCMConnection.session.cookies)
                if (self.res.status_code == 200):
                    self.rawGraph = self.res.text
                    #print(self.res.text) # Debug
                    #data = self.res.json()
                    #print(type(data))
                    #print(data['configurations'])
                    #myConfiguration = GCMConfiguration(GCMConnection)
                    self.uri = configurationUri
                    c = urlparse(configurationUri)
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

                    #print(myConfiguration.domain)
                    self.Id = splittedPath[len(splittedPath)-1] # last member in path is uid


                    g = rdflib.Graph()
                    g.bind('oslc',OSLC, override=True)
                    g.bind('oslc_acc',OSLC_ACC, override=True)
                    g.bind('oslc_config', OSLC_CONFIG, override=True)
                    g.bind('oslc_auto',OSLC_AUTO, override=True)
                    g.bind('process',PROCESS, override=True)
                    g.bind('rdf',RDF, override=True)
                    g.bind('xsd',XSD, override=True)
                    g.bind('dcterms',DCTERMS, override=True)
                    g.bind('foaf',FOAF, override=True)
                    #
                    g.bind('part',GC_PART, override=True)
                    rawConfigurationGraph = g.parse(data=self.res.text,format='application/rdf+xml')
                    self.rawGraph = rawConfigurationGraph
                    self.Id = rawConfigurationGraph.value(URIRef(configurationUri),OSLC.shortId)
                    self.title = rawConfigurationGraph.value(URIRef(configurationUri),DCTERMS.title)
                    self.type = rawConfigurationGraph.value(URIRef(configurationUri),RDF.type)
                    self.componentUri = rawConfigurationGraph.value(URIRef(configurationUri),OSLC_CONFIG.component)
                    self.wasDerivedFrom = rawConfigurationGraph.value(URIRef(configurationUri),PROV.wasDerivedFrom)
                    self.instanceShape = rawConfigurationGraph.value(URIRef(configurationUri),OSLC.instanceShape)
                    self.previousBaseline = rawConfigurationGraph.value(URIRef(configurationUri),OSLC_CONFIG.previousBaseline)
                    self.baselineOfStream = rawConfigurationGraph.value(URIRef(configurationUri),OSLC_CONFIG.baselineOfStream)
                    self.accessContext = rawConfigurationGraph.value(URIRef(configurationUri),OSLC_ACC.accessContext)
                    #print("ID ",myConfiguration.Id)
                    #print("Title ",myConfiguration.title)

                    #partUri = URIRef("https://rb-alm-02-t3.de.bosch.com/gc/part/14856")
                    #print(OSLC_CONFIG.configuration)
                    #memberConfigurations = g.value(OSLC_CONFIG.configuration)
                    #memberConfigurations = g.value(configurationUri,OSLC_CONFIG.configuration)
                    # print("MemberConfigurations:",memberConfigurations)
                    #memberConfigurations = g.predicate_objects((None,OSLC_CONFIG.configuration))
                    #print("MemberConfigurations:",memberConfigurations)
                    #for memberConfiguration in memberConfigurations:
                    #    print("MemberConfiguration: {}".format(memberConfiguration))

                    # get contributing GCM configuration parts
                    for s, p, o in g.triples((None,  OSLC_CONFIG.configuration, None)):
                        #print(f"{s} is a {o}")
                        self.partContributions.append(o)
                    # get GCM configuration tags
                    for s, p, o in g.triples((None,  DCTERMS.subject, None)):
                        #print(f"{s} is a {o}")
                        self.tags.append(o)
                    # get GCM configuration type
                    for s, p, o in g.triples((None,  RDF.type, None)):
                        #print(f"{s} is of type {o}")
                        #print(urlparse(o).fragment)
                        self.type = o
                        if (urlparse(o).fragment == "Baseline"):
                            self.mutable = False
                            self.type = o
                        if (urlparse(o).fragment == "SharedStream"):
                            self.type = o

                    # LDP Member Parts
                    ldpMemberParts = {}

                    #print(configurationUri)
                    for s, p, ldpPartUri in g.triples((URIRef(configurationUri), OSLC_CONFIG.contribution, None)):
                        #print(f"{s} {p} {o}")
                        #ldpPartUri = o
                        myPart = LDPPart(str(ldpPartUri))
                        myPart.contributionOrder = g.value(ldpPartUri,OSLC_CONFIG.contributionOrder)
                        myPart.memberConfigurationUri = g.value(ldpPartUri,OSLC_CONFIG.configuration)
                        ldpMemberParts.update( {myPart.memberConfigurationUri:myPart})
                    self.memberParts = ldpMemberParts


                    return self
                    #print(myFlatContributionList.count)
                else:
                    print("Error getting configuration: ",self.res.status_code)
            else:
                print("Not Connected")


        
class SCMStream(SCMConfiguration):
    def __init__(self):
        # configurations
        self.baselines = [] # only valid, if configuration is an open configuration (stream)
        self.personalStreams = [] # only valid, if configuration is an open configuration (stream)
        pass

class SCMBaseline(SCMConfiguration):
    def __init__(self):
        pass
    
class SCMSnapshot(SCMConfiguration):
    def __init__(self):
        pass
    
class LDPPart():
    def __init__(self,ldpPartUri):
        self.ldpPartUri = ldpPartUri
        self.memberConfigurationUri = None
        self.contributionOrder = None
        pass
    