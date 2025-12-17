#from _GCMConnection import GCMConnection
#from _GCMProjectArea import GCMProjectArea
from elm_tools._RMConfiguration import RMConfiguration
#from _ProductItem import VDMStructure
#from _ProductItem import VDMStructureMemberNode
from elm_tools._RDFDefinitions import *

from urllib.parse import urlparse

#
from anytree import Node, AnyNode, RenderTree
from anytree import NodeMixin

#start Logging
import logging
import sys
import os

logger = logging.getLogger()
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s', 
                              '%m-%d-%Y %H:%M:%S')

#stdout_handler = logging.StreamHandler(sys.stdout)
#stdout_handler.setLevel(logging.DEBUG)
#stdout_handler.setFormatter(formatter)

file_handler = logging.FileHandler('RMArtifacts.log')
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)

logger.addHandler(file_handler)
#logger.addHandler(stdout_handler)

                          
class RMResource:
    def __init__(self,resourceUri=None,RMConnection=None):
        self.resourceUri = resourceUri
        self.identifier = None
        self.title = None
        self.types = []
        self.embeddedHrefs = []
        self.embeddedImages = []
        self.attributes = {}
        self.links = {}
        self.satisfactionLinksInsideComponent=[]
        self.satisfactionLinksAcrossComponent=[]
        self.wrappedMSOfficeResources=[]
        self.rmBaseType = None # module, collection, wrappedResource
        self.oslcType = None # "http://open-services.net/ns/rm#Requirement", heading, requirement, wrapper, collection
        self.component = None
        self.projectArea = None
        self.serviceProvider = None # project area uri
        self.instanceShape = None
        self.artifactTypeName = None # e.g. system-requirement
        self.artifactType = None
        self.artifactFormat = "Text" # default
        self.referenceCount = 0 # 0 is base artifact only, must have navFolder then
        self.navParent = None
        self.primaryText = None
        self.mdFormattedText = None
        self.primaryPlainText = None
        self.customUri = None
        self.created = None
        self.creator = None
        self.modified = None
        self.contributor = None
        self.accessControl = None
        self.description = None
        self.isWrappedResource = False
        self.hasWrappedResource = False
        self.rmFormat = None # collection, text, module, diagram
        self.wrappedResourceUri = None
        self.wrappedResourceRevision = None
        self.wrappedResourceContentType = None
        self.resonseText = None
        self.attributes = {}
        
        self.RMConnection = RMConnection
    

    def getProperties(self):
        p = {}
        #p.update({"domain" : str(self.domain)})
        p.update({"resourceUri": str(self.resourceUri)})
        p.update({"identifier": str(self.identifier)})
        p.update({"title": str(self.title) })
        p.update({"oslctypes": str(self.oslctypes) })
        p.update({"navParent": str(self.navParent) })
        p.update({"component": str(self.component) })
        p.update({"serviceProvider": str(self.serviceProvider)})
        p.update({"projectArea": str(self.projectArea) })
        p.update({"accessControl": str(self.accessControl) })
        p.update({"creator": str(self.creator)})
        p.update({"created": str(self.created)})
        p.update({"modified": str(self.modified)})
        p.update({"contributor": str(self.contributor)})
        p.update({"instanceShape": str(self.instanceShape) })
        p.update({"artifactTypeName": str(self.artifactTypeName) })
        p.update({"artifactType": str(self.artifactType) })
        p.update({"artifactFormat": str(self.artifactFormat) })
        p.update({"oslcType": str(self.oslcType) })
        p.update({"primaryText": str(self.primaryText) })
        p.update({"primaryPlainText": str(self.primaryPlainText) })
        p.update({"customUri": str(self.customUri) })
        #p.update({"mutable": str(self.mutable)})
        #p.update({"archived": str(self.archived)})
        #p.update({"wasDerivedFrom": str(self.wasDerivedFrom )})
        #p.update({"previousBaseline": str(self.previousBaseline) })
        #p.update({"baselineOfStream": str(self.baselineOfStream) })
        #p.update({"acceptedBy": str(self.acceptedBy)})
        #p.update({"type":str(self.type) })
        #p.update({"serviceProviderXML": str(self.serviceProviderXML)})
        
        #p.update({"selections": str(self.selections )})
        #p.update({"component": str(self.component)})
        #p.update({"componentName": str(self.componentName) })
        #p.update({"overrides": str(self.overrides )})
        #p.update({"branch: ": self.branch , type(self.branch))
        p.update({"description": str(self.description )})
        #p.update({"projectAreaName": str(self.projectAreaName)})
        
        #p.update({"teamArea: ", self.teamArea , type(self.teamArea))
        #p.update({"accessContext": str(self.accessContext) })
        
        
        
        #p.update({"createdBy": str(self.createdBy) })
        return p



class RMWrappedResource:
    def __init__(self, RMConnection, resourceUri, contextConfiguationUri=None,):
        self.resourceUri = resourceUri
        self.contextConfiguationUri = contextConfiguationUri
        self.identifier = None
        self.downloadUri = None
        self.downloadStatus = False
        self.downloadLocation = None
        self.mdLinkLocation = None
        self.type = None # image/png, ...
        self.title = None
        self.md_link = None
        self.creator = None
        self.creator = None
        self.contributor = None
        self.modified = None
        self.accessControl = None
        self.projectArea = None
        self.component = None
        self.serviceProvider = None
        self.parentFolderUri = None
        self.parentFolderName = None
        self.wrappedResourceContentType = None
        self.wrappedResourceRevision = None
        self.RMConnection = RMConnection

    #def refreshFromServer():


class RMRequirement:
    def __init__(self,resourceUri=None,RMConnection=None):
        self.resourceUri = resourceUri
        self.identifier = None
        self.title = None
        self.primaryTextXml = None
        self.types = []
        self.oslcType = "http://open-services.net/ns/rm#Requirement" # OSLC definition
        self.dngType = None # e.g. "https://acme.example.com/rm/artifact-type#information" -> RDF Uri
        self.dngSubType = None # e.g. "http://jazz.net/ns/rm#Text"
        self.oslctypes = None # deprecated?
        self.component = None
        self.projectArea = None
        self.serviceProvider = None # project area uri
        self.instanceShape = None
        self.artifactTypeName = None # e.g. system-requirement
        self.artifactType = None
        self.referenceCount = 0 # 0 is base artifact only, must have navFolder then
        self.navParent = None
        self.primaryText = None
        self.primaryPlainText = None
        self.artifactFormat = None
        self.customUri = None
        self.created = None
        self.creator = None
        self.modified = None
        self.contributor = None
        self.accessControl = None
        self.description = None
        
        self.attributes = {}
        self.links = {}
        self.satisfactionLinksInsideComponent=[]
        self.satisfactionLinksAcrossComponent=[]
        self.wrappedImageResources=[]
        self.wrappedMSOfficeResources=[]
        self.RMConnection = RMConnection
        
    def connect(self,RMConnection):
        self.RMConnection = RMConnection
        
    def getProperties(self):
        p = {}
        #p.update({"domain" : str(self.domain)})
        p.update({"resourceUri": str(self.resourceUri)})
        p.update({"identifier": str(self.identifier)})
        p.update({"title": str(self.title) })
        p.update({"oslctypes": str(self.oslctypes) })
        p.update({"oslcType": str(self.oslctypes) })
        p.update({"dngType": str(self.dngType) })
        p.update({"dngSubType": str(self.dngSubType) })
        
        p.update({"navParent": str(self.navParent) })
        p.update({"component": str(self.component) })
        p.update({"serviceProvider": str(self.serviceProvider)})
        p.update({"projectArea": str(self.projectArea) })
        p.update({"accessControl": str(self.accessControl) })
        p.update({"creator": str(self.creator)})
        p.update({"created": str(self.created)})
        p.update({"modified": str(self.modified)})
        p.update({"contributor": str(self.contributor)})
        p.update({"instanceShape": str(self.instanceShape) })
        p.update({"artifactTypeName": str(self.artifactTypeName) })
        p.update({"artifactType": str(self.artifactType) })
        p.update({"artifactFormat": str(self.artifactFormat) })
        p.update({"primaryText": str(self.primaryText) })
        p.update({"customUri": str(self.customUri) })
        
        #p.update({"mutable": str(self.mutable)})
        #p.update({"archived": str(self.archived)})
        #p.update({"wasDerivedFrom": str(self.wasDerivedFrom )})
        #p.update({"previousBaseline": str(self.previousBaseline) })
        #p.update({"baselineOfStream": str(self.baselineOfStream) })
        #p.update({"acceptedBy": str(self.acceptedBy)})
        #p.update({"type":str(self.type) })
        #p.update({"serviceProviderXML": str(self.serviceProviderXML)})
        
        #p.update({"selections": str(self.selections )})
        #p.update({"component": str(self.component)})
        #p.update({"componentName": str(self.componentName) })
        #p.update({"overrides": str(self.overrides )})
        #p.update({"branch: ": self.branch , type(self.branch))
        p.update({"description": str(self.description )})
        #p.update({"projectAreaName": str(self.projectAreaName)})
        
        #p.update({"teamArea: ", self.teamArea , type(self.teamArea))
        #p.update({"accessContext": str(self.accessContext) })
        
        
        
        #p.update({"createdBy": str(self.createdBy) })
        
        return p

    def refreshFromServer(self):
        # refreshes the local RMRequirement object from server
        if self.resourceUri is None:
            print(f"RMArtifact is NOT initialized!")
            #myRMArtifact = None
        else:
            #self = RMRequirement(None,self.RMConnection)
            if self.RMConnection is None:
                print(f"RMArtifact not connected to server")
            else:
                #self = RMRequirement(None,self.RMConnection)
                rmTypes = {}
                myOslcType = ""
                myDNGSubType = ""
                myDNGType = ""
                resourceUri = self.resourceUri
                self.RMConnection.response = self.RMConnection.session.get(resourceUri, allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies)
                g = rdflib.Graph()
                g.parse(data=self.RMConnection.response.text,format='application/rdf+xml')
                #print(len(g))
                #print(self.RMConnection.response.text)
                for resourceUri, p, o in g.triples((None,  None, None)):
                    #print(f"{resourceUri} {p} {o}")
                    identifier = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
                    instanceShape = str(g.value(URIRef(resourceUri),OSLC.instanceShape))
                    serviceProvider = str(g.value(URIRef(resourceUri),OSLC.serviceProvider))
                    title = str(g.value(URIRef(resourceUri),DCTERMS.title))
                    navParent = str(g.value(URIRef(resourceUri),NAV.parent))
                    creator = str(g.value(URIRef(resourceUri),DCTERMS.creator))
                    contributor = str(g.value(URIRef(resourceUri),DCTERMS.contributor))
                    created = str(g.value(URIRef(resourceUri),DCTERMS.created))
                    modified = str(g.value(URIRef(resourceUri),DCTERMS.modified))
                    description = str(g.value(URIRef(resourceUri),DCTERMS.description))
                    component = str(g.value(URIRef(resourceUri),OSLC_CONFIG.component))
                    projectArea = str(g.value(URIRef(resourceUri),PROCESS.projectArea))
                    accessControl = str(g.value(URIRef(resourceUri),ACP.accessControl))
                    primaryTextXml = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))
                    primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))
            
                myOslcType = "http://open-services.net/ns/rm#Requirement" # default OSLC type
                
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
                        else:
                            #print(str(rmType))
                            myDNGType = str(rmType)
                            
                self.resourceUri = resourceUri
                self.identifier = identifier
                self.instanceShape = instanceShape
                self.serviceProvider = serviceProvider
                self.oslcType = myOslcType
                self.dngType = myDNGType
                self.dngSubType = myDNGSubType
                self.title = title
                self.navParent = navParent
                self.creator = creator
                self.contributor = contributor
                self.created = created
                self.modified = modified
                self.component = component
                self.description = description
                self.accessControl = accessControl
                self.projectArea = projectArea
                self.primaryTextXml = primaryTextXml
                self.primaryText = primaryText
                self.primaryPlainText = title
                #return self

        
class RMModule:
    def __init__(self,resourceUri=None,RMConnection=None):
        self.resourceUri = resourceUri
        self.identifier = None
        self.component = None
        self.title = None
        self.types = []
        self.projectArea = None
        self.serviveProviderUri = None # project area uri
        self.instanceShape = None
        self.artifactTypeName = None # e.g. system-requirement
        self.artifactType = None
        #self.referenceCount = 0 # 0 is base artifact only, must have navFolder then
        self.navParent = None
        #self.primaryText = None
        #self.artifactFormat = None
        self.customUri = None
        self.created = None
        self.createdBy = None
        self.contributor = None
        self.accessControl = None
        self.description = None
        self.attributes = {}
        self.links = {}
        self.RMConnection = RMConnection
        self.uses = {} # RMResources with Id, may contain duplicate Ids
        self.strutureUri=None
        self.bindings=None
        self.verbose=False
        self.moduleInfo = {}
     
    def connect(self,RMConnection):
        self.RMConnection = RMConnection
        
    def getProperties(self):
        p = {}
        #p.update({"domain" : str(self.domain)})
        p.update({"resourceUri": str(self.resourceUri)})
        p.update({"identifier": str(self.identifier)})
        #p.update({"componentUri": str(self.componentUri) })
        p.update({"serviceProvider": str(self.serviceProvider)})
        p.update({"instanceShape": str(self.instanceShape) })
        p.update({"artifactTypeName": str(self.artifactTypeName) })
        p.update({"artifactType": str(self.artifactType) })
        p.update({"artifactFormat": str(self.artifactFormat) })
        p.update({"primaryText": str(self.primaryText) })
        p.update({"navFolderUri": str(self.navFolderUri) })
        p.update({"navParent": str(self.navFolderUri) })
        p.update({"customUri": str(self.customUri) })
        p.update({"title": str(self.title) })
        #p.update({"mutable": str(self.mutable)})
        #p.update({"archived": str(self.archived)})
        #p.update({"wasDerivedFrom": str(self.wasDerivedFrom )})
        #p.update({"previousBaseline": str(self.previousBaseline) })
        #p.update({"baselineOfStream": str(self.baselineOfStream) })
        #p.update({"acceptedBy": str(self.acceptedBy)})
        p.update({"type":str(self.type) })
        #p.update({"serviceProviderXML": str(self.serviceProviderXML)})
        
        #p.update({"selections": str(self.selections )})
        p.update({"component": str(self.component)})
        #p.update({"componentName": str(self.componentName) })
        #p.update({"overrides": str(self.overrides )})
        #p.update({"branch: ": self.branch , type(self.branch))
        p.update({"description": str(self.description )})
        #p.update({"projectAreaName": str(self.projectAreaName)})
        p.update({"projectArea": str(self.projectArea) })
        #p.update({"teamArea: ", self.teamArea , type(self.teamArea))
        #p.update({"accessContext": str(self.accessContext) })
        p.update({"accessControl": str(self.accessControl) })
        p.update({"created": str(self.created)})
        p.update({"creator": str(self.creator) })
        #p.update({"createdBy": str(self.createdBy) })
        p.update({"contributor": str(self.contributor) })
        p.update({"modified": str(self.modified)})
        return p

    def extractStrutureAsJsonBindings(self, mylocalConfigurationUri):
        bindings = []
        if self.RMConnection is None:
            print(f"RMModule must have an RMConnection defined {self.RMConnection}")
            return bindings
        else:       
            if mylocalConfigurationUri is None:
                print(f"Error: No localConfiguration defined {mylocalConfigurationUri}")
                return bindings
            else:
                # use dng request, XML
                headers_DOORS_api_2_0_xml ={'vvc.configuration': str(mylocalConfigurationUri),
                        'DoorsRP-Request-Type':'public 2.0',
                        'Accept': 'application/rdf+xml',
                        'Referer': None,
                        'OSLC-Core-Version': None,
                        'Configuration-Context': None}

                #self.RMConnection.response
                resourceUri = self.resourceUri
                response = self.RMConnection.session.get(resourceUri,
                                                        allow_redirects=True,
                                                        verify=False,
                                                        cookies=self.RMConnection.session.cookies,
                                                        headers=headers_DOORS_api_2_0_xml)
                g = rdflib.Graph()
                #g.parse(data=self.RMConnection.response.text,format='application/rdf+xml')
                g.parse(data=response.text,format='application/rdf+xml')
                #print(len(g))
                
                structureUri = str(g.value(URIRef(resourceUri),J1_RM.structure))
                if self.verbose:
                    print(f"StructureUri: {structureUri} from resource: {self.resourceUri}")
                self.structureUri = structureUri
                
                # Now we have to use json response
                headers_DOORS_api_2_0_json = {'vvc.configuration': str(mylocalConfigurationUri),
                        'DoorsRP-Request-Type':'public 2.0',
                        'Accept': 'application/json',
                        'Referer': None,
                        'OSLC-Core-Version': None,
                        'Configuration-Context': None}
            
                self.RMConnection.response = self.RMConnection.session.get(structureUri,
                                                                 allow_redirects=True,
                                                                 verify=False,
                                                                 cookies=self.RMConnection.session.cookies,
                                                                 headers=headers_DOORS_api_2_0_json)
            
                #print(self.RMConnection.response.status_code)
                #print(self.RMConnection.response.text)
            
                bindings = []
                #bindings = json.loads(self.RMConnection.response.text)
                bindings = self.RMConnection.response.json()
                self.bindings = bindings
                return bindings
        
class RMFolder(NodeMixin):
    def __init__(self,resourceUri=None,parent=None):
        self.resourceUri = resourceUri
        self.component = None
        self.description
        self.parent = parent
        self.parentFolderUri = None
        self.title = None
        self.subFolderQuery = None
        self.serviceProvider = None
        
        
class RMViewDefinition: # materialized view collection
    def __init__(self,resourceUri=None,RMConnection=None):
        self.resourceUri = resourceUri
        self.identifier = None
        #self.component = None
        self.title = None
        #self.types = []
        self.projectArea = None
        #self.serviveProviderUri = None # project area uri
        #self.instanceShape = None
        #self.artifactTypeName = None # e.g. system-requirement
        #self.artifactType = None
        #self.referenceCount = 0 # 0 is base artifact only, must have navFolder then
        #self.navParent = None
        #self.primaryText = None
        #self.artifactFormat = None
        #self.customUri = None
        #self.created = None
        #self.createdBy = None
        #self.contributor = None
        #self.accessControl = None
        #self.description = None
        #self.attributes = {}
        #self.links = {}
        self.RMConnection = RMConnection
        self.uses = [] # flat (unordered) member list, no doc structure        

class RMReqIFDefinition: # materialized view collection
    def __init__(self,resourceUri=None,RMConnection=None):
        self.resourceUri = resourceUri
        self.identifier = None