#from _GCMConnection import GCMConnection
#from _GCMProjectArea import GCMProjectArea
from elm_tools._GCMConfiguration import GCMConfiguration
from elm_tools._ProductItem import VDMStructure
from elm_tools._ProductItem import VDMStructureMemberNode

from urllib.parse import urlparse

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



class GCMComponent:
    def __init__(self, GCMConnection=None):
        self.Id = None # e.g. 4607, should be mandatory
        self.identifier = None # internal identifier
        self.domain =  "GCM"
        self.type = None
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
        self.res = None
        
    def connect(self,GCMConnection):
        self.GCMConnection = GCMConnection
        
        
    def setNormalizedPvName(self):
        #logger.debug(type(self.title))
        myTitle = self.title
        if (self.title == 'rdflib.term.Literal'):
            literalTitle = self.title
            myTitle = literalTitle.toPython()
        myTitle = myTitle.replace(" ","_")
        myTitle = myTitle.replace("-","_")
        myTitle = myTitle.replace("!","_")
        myTitle = myTitle.replace(".","_")
        myTitle = myTitle.replace("(","_")
        myTitle = myTitle.replace(")","_")
        myTitle = myTitle.replace("[","_")
        myTitle = myTitle.replace("]","_")
        myTitle = myTitle.replace("{","_")
        myTitle = myTitle.replace("}","_")
        myTitle = myTitle.replace(":","_")
        myTitle = myTitle.replace(".","_")
        myTitle = myTitle.replace("%","_")
        myTitle = myTitle.replace("/","_")
        myTitle = myTitle.replace("&","_")
        myTitle = myTitle.replace("§","_")
        myTitle = myTitle.replace("$","_")
        myTitle = myTitle.replace("?","_")
        myTitle = myTitle.replace("+","_")
        myId = str(self.Id)
        myDomain = str(self.domain) + "_"
        myDomain= myDomain.lower()
        mypvName = str(myDomain + myTitle + "_" + myId)
        # tbd complete whitespae replacement from title
        # as long as there is no valid pvName in GCM
        self.pvName = mypvName
        
        return self.pvName
       
    def fetchGCMComponentFromUri(self,componentUri):
        if self.GCMConnection.connected:
            #print("Already Connected")
            #print("Fetching GCM Component: " ,componentUri)
            self.res = self.GCMConnection.session.get(componentUri,allow_redirects=True, verify=False, cookies=self.GCMConnection.session.cookies)
            #print(self.res.text) # Debug 
            if (self.res.status_code == 200):
                self.initialized = True
                #self.rawGraph = self.res.json()
                #print(type(self.rawGraph))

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

                #print(myComponent.domain)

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
                #g.bind('part',GC_PART, override=True)
                rawGraph = g.parse(data=self.res.text,format='application/rdf+xml')
                self.rawGraph = rawGraph
                self.Id = rawGraph.value(URIRef(componentUri),OSLC.shortId)
                #self.Id = rawGraph.value(URIRef(componentUri),OSLC.shortId).toPython()
                self.identifier = rawGraph.value(URIRef(componentUri),DCTERMS.identifier)
                self.title = rawGraph.value(URIRef(componentUri),DCTERMS.title)
                self.type = rawGraph.value(URIRef(componentUri),RDF.type)
                self.configurationsUri = rawGraph.value(URIRef(componentUri),OSLC_CONFIG.configurations)
                self.serviceProvider = rawGraph.value(URIRef(componentUri),OSLC.serviceProvider)
                self.projectAreaUri = rawGraph.value(URIRef(componentUri),PROCESS.projectArea)
                self.description = rawGraph.value(URIRef(componentUri),DCTERMS.description)
                self.modified = rawGraph.value(URIRef(componentUri),DCTERMS.modified)
                self.creator = rawGraph.value(URIRef(componentUri),DCTERMS.creator)
                self.created = rawGraph.value(URIRef(componentUri),DCTERMS.created)
                # get GCM configuration tags
                for s, p, o in g.triples((None,  DCTERMS.subject, None)):
                    #print(f"{s} is a {o}")
                    self.tags.append(o)

                normalizedName = self.setNormalizedPvName()
                #print("component pvName: ",self.pvName)
                myComponentConfigurationsUri = self.configurationsUri
                #print(type(myComponentConfigurationsUri))
                #print(myComponentConfigurationsUri)
                if (self.domain == "GCM"): 
                    myConfigurations = []
                    self.allConfigurations = self.fetchGCMComponentConfigurationsFromUri(myComponentConfigurationsUri)
                    myConfigurations = self.allConfigurations.values()
                    if myConfigurations != None:
                        for c in myConfigurations:
                            #print(c.uri, c.type, c.mutable)
                            if (c.mutable == True):
                                self.streams.append(c)
                            if (c.mutable == False):
                                self.baselines.append(c)
                                
                            if str(c.type) == "http://open-services.net/ns/config#Baseline":
                                self.baselines.append(c)
                            #else:
                                
                            
            else:
                print("Error getting component: ",self.res.status_code)
        else:
            print("Not Connected")
            
        return self

    def createGCMComponent(self):
        if self.GCMConnection.connected:
            GC_CONTEXT_ROOT = self.GCMConnection.gcmhost
            print(self.GCMConnection.gcmhost)
            # COMPONENT = rdflib.namespace(self.gcmhost + 'component/')
            gc = Graph()
            gc.bind('oslc',OSLC, override=True)
            gc.bind('oslc_acc',OSLC_ACC, override=True)
            gc.bind('oslc_config', OSLC_CONFIG, override=True)
            gc.bind('oslc_auto',OSLC_AUTO, override=True)
            gc.bind('process',PROCESS, override=True)
            gc.bind('rdf',RDF, override=True)
            gc.bind('xsd',XSD, override=True)
            gc.bind('dcterms',DCTERMS, override=True)
            gc.bind('foaf',FOAF, override=True)
            #print(OSLC_CONFIG.Component)
            componentName = self.name 
            componentDescription = self.description
            aNewComponentUri = self.GCMConnection.gcmhost + "component/new"
            newComponentUri = URIRef(aNewComponentUri)
            title = Literal(componentName, datatype= RDF.XMLLiteral)
            description = Literal(componentDescription, datatype= RDF.XMLLiteral)
            tagList = self.tags
            # tbd
            #teamArea = self.teamAreaUri

            self.GCMConnection.printHeaders()

            gc.add((newComponentUri,RDF.type,OSLC_CONFIG.Component))
            gc.add((newComponentUri,DCTERMS.title,title))
            gc.add((newComponentUri,DCTERMS.description, description))
            for newTag in tagList:       
                #newTag = 'testing/performance' 
                newTagLiteral = Literal(newTag)
                gc.add((newComponentUri,DCTERMS.subject ,newTagLiteral))


            gc.print(format='turtle',encoding='utf-8')
            self.GCMConnection.talkTurtle()

            print(self.GCMConnection.projectAreaId)
            print(self.GCMConnection.GCMcomponentCreationFactoryUri)
            self.res = self.GCMConnection.session.post(self.GCMConnection.GCMcomponentCreationFactoryUri, allow_redirects=True, auth=(self.GCMConnection.uid,self.GCMConnection.pw), data=gc.serialize(format="turtle"), verify=False, cookies=self.GCMConnection.session.cookies)
            for header in self.res.headers:
                print(header,self.res.headers[header])
                if (header == "Location"):
                    componentUri = self.res.headers[header]
                    self.uri = componentUri 

            match self.res.status_code:
                case 201:
                    print("Component created")
                    print(self.uri)
                case 400:
                    print("Component already exists")
                    print(self.uri)
                case 404:
                    print("Page Not found")
                # If an exact match is not confirmed, this last case will be used if provided
                case _:
                    print("Something went wrong")
                    
        return self
    
        
    
    def fetchGCMComponentConfigurationsFromUri(self,componentConfigurationsUri):
        if self.initialized:
            #print("Initialized...")
            #print("Fetching Configurations of GCM Component: " ,componentConfigurationsUri)
            self.res = self.GCMConnection.session.get(componentConfigurationsUri,allow_redirects=True, verify=False, cookies=self.GCMConnection.session.cookies)
            if (self.res.status_code == 200):
                componentConfigurations = {}
                #people = {3: "Jim", 2: "Jack", 4: "Jane", 1: "Jill"}
                #print(self.res.text) # Debug'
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
                #g.bind('part',GC_PART, override=True)
                rawGraph = g.parse(data=self.res.text,format='application/rdf+xml')
                for s, p, o in g.triples((None,  DCTERMS.title, None)):
                    #print(f"{s} is a {o}")
                    myGCMConfiguration = GCMConfiguration(self.GCMConnection)
                    myGCMConfiguration.fetchGCMConfigurationFromUri(s)
                    key = str(myGCMConfiguration.uri)
                    #componentConfigurations.append(myGCMConfiguration)
                    componentConfigurations.update({key:myGCMConfiguration})
                    #if (myGCMConfiguration.mutable == True):
                    #    componentConfigurations.append(myGCMConfiguration)
                    
                sortedComponentConfigurations = dict(sorted(componentConfigurations.items()))
                return sortedComponentConfigurations
                
            else:
                print("Error getting component configurations: ",self.res.status_code)
        else:
            print("Not Connected")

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

    def about(self):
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
