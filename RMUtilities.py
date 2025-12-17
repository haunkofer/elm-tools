import requests
import json
import logging
import datetime
import time
import urllib3
#from urllib.parse import urlparse
import urllib.parse
import ipywidgets as widgets
import openpyxl as xl
import lxml as et
from lxml import etree
#-----------------------------
from anytree import Node, AnyNode, RenderTree
from anytree import NodeMixin
from anytree.importer import DictImporter
from anytree import RenderTree
#--------------------------------
import os
#--------------------------------
import pandas as pd

#import RMLib as rm
from elm_tools._RMConnection import RMConnection
from elm_tools._RMProjectArea import RMProjectArea
from elm_tools._RMComponent import RMComponent
from elm_tools._RMConfiguration import RMConfiguration
from elm_tools._RMArtifact import RMFolder
from elm_tools._RMArtifact import RMResource, RMRequirement, RMModule, RMWrappedResource
#from _RMArtifact import RMBaseArtifactsCollection
from elm_tools._RMConfiguration import RMConfiguration

from anytree import Node, AnyNode, RenderTree
from anytree import NodeMixin
from anytree.importer import DictImporter
from anytree import RenderTree

from html_to_markdown import convert

from tqdm import tqdm

#from rdflib import *
#from rdflib import Literal
#from rdflib import RDF
#from rdflib import RDFS
#from rdflib import URIRef
#from rdflib import BNode
#from rdflib.namespace import FOAF, XSD, DC, DCTERMS, OWL, RDF, RDFS, TIME, XMLNS, XSD, PROV
#from rdflib import Graph
from elm_tools._RDFDefinitions import *
#from _RDFDefinitions import OSLC_RM, DCTERMS, RMTYPES, OSLC_CONFIG, OSLC, NAV, ACP, PROCESS, RDF,PROV, ACC
from rdflib import URIRef

from elm_tools.ELMUtilities import ResourceRequestResult
#from RMTools import RMTool
from elm_tools._RMArtifact import RMModule
from elm_tools._RMConfiguration import RMConfiguration

# Commented out - external dependency not in this project
# from app_tools.elm_ai_tools import printTorchInfo, OllamaInferenceServer

from elm_tools.ELMUtilities import ResourceRequestResult
from elm_tools.ELMUtilities import getIdentifierFromResourceUri
from elm_tools.ELMUtilities import ResourceRequestResult

#from RMUtilities import fetchRMModulesFromOslcArtifactQuery
#from RMUtilities import fetchRawConfiguration
#from RMUtilities import fetchRMTreeMemberInfoList
#from RMUtilities import fetchRMModulesFromOslcArtifactQuery

from elm_tools._RMConfiguration import RMConfiguration

# logging
import logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s', 
                              '%m-%d-%Y %H:%M:%S')
#stdout_handler = logging.StreamHandler(sys.stdout)
#stdout_handler.setLevel(logging.DEBUG)
#stdout_handler.setFormatter(formatter)
file_handler = logging.FileHandler('./logs/RMutilities.log')
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


def fetchRawConfiguration(myRMConnection,configurationUri):

    #myFetchResponse = ResourceRequestResult()
    myRMConfiguration = RMConfiguration()
    #myRMConfiguration.connect(str(configurationUri))
    
    response = myRMConnection.session.get(
        configurationUri,
        allow_redirects=True,
        verify=False,
        cookies=myRMConnection.session.cookies
    )
    
    #myFetchResponse.status = response.status_code
    #myFetchResponse.text = response.text

    if (response.status_code == 200):
        #myFetchResponse.success = True
        # ComponentConfiguration Info
        g = rdflib.Graph()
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
        myRMConfiguration.accessContext = str(g.value(URIRef(configurationUri),RM_ACC.accessContext))
        myRMConfiguration.serviceProviderXML = str(g.value(URIRef(configurationUri),OSLC.serviceProvider))
        myRMConfiguration.component = g.value(URIRef(configurationUri),OSLC_CONFIG.component)
    else:
        pass
        #myFetchResponse.success = False

    #return myRMConfiguration, myFetchResponse
    return myRMConfiguration

def fetchRMModulesFromOslcArtifactQuery(myRMConnection, oslcQueryString, localConfiguration):
    
    #requirementModuleCollections = {}
    # set context
    myRMConnection.setConfigurationContextHeader(localConfiguration)

    try:
        response = myRMConnection.session.get(oslcQueryString,
                                              allow_redirects=True,
                                              verify=False,
                                              cookies=myRMConnection.session.cookies,
                                              timeout=(3,120)) 
    except requests.ConnectTimeout:
        print('Request has timed out fetching raw resources')
    
    myResponse = ResourceRequestResult()
    #print(r.response.text)
    if response.status_code == 200:
        myResponse.success = True
        g = Graph()
        g.parse(data=response.text,format='application/rdf+xml')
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
                #requirementModuleCollections.update({m:myRMModule})
    
    #return moduleList, requirementModuleCollections, myResponse
    return moduleList

def fetchRMTreeMemberInfoList(myRMConnection, rmLocalConfigurations):
    lcTreeMembers = []
    #lcTreeMemberInfo = []
    #lcProjectArea = {}
    #lcComponent = {}
    
    #from RMUtilities import fetchRawConfiguration
    
    for lc in rmLocalConfigurations:
        #print(80*"=")
        lcTreeMember = {}
        lcTreeMember.update({"localConfiguration":str(lc)})

        myRMConfiguration = RMConfiguration()
        myRMConfiguration = fetchRawConfiguration(myRMConnection,lc)
    
        #ProjectArea
        myProjectAreaUri = myRMConfiguration.projectArea
        myProjectArea = myRMConnection.projectAreas[str(myProjectAreaUri)]
        myProjectAreaName = myProjectArea.title
        myProjectArea.connect(myRMConnection)
        lcTreeMember.update({"projectAreaUri":str(myProjectAreaUri)})
        lcTreeMember.update({"projectAreaName":str(myProjectAreaName)})
    
        # DNG Component
        #print(myProjectArea.componentLookup)
        #r = myProjectArea.fetchDisconnetedComponents()
        #print(f"FetchProjectArea: {r.status}")
        r = myProjectArea.fetchDisconnetedComponents()
        myComponentUri = str(myRMConfiguration.component)
        myComponentName = myProjectArea.componentLookup[myComponentUri]
        #lcComponent.update({myComponentUri:myComponentName})
        lcTreeMember.update({"componentUri":str(myComponentUri)})
        lcTreeMember.update({"componentName":str(myComponentName)})
    
        # ArtifactQueryBase
        #myRMContextConfiguration = RMConfiguration(configurationContextUri,myRMConnection)
        myRMContextConfiguration = RMConfiguration(lc,myRMConnection)
        myRMContextConfiguration.connect(myRMConnection,lc)
        #myRMContextConfiguration.queryCapabilities
        lcArtifactQueryBase = None
        for q, qc in myRMContextConfiguration.queryCapabilities.items():
            #print(q)
            #print(qc.title)
            #print(qc.queryBase)
            #print(qc.type)
            #print()
            if (q == "http://open-services.net/ns/rm#Requirement"): # same s for RequirementCollections
                lcArtifactQueryBase = qc.queryBase
        #print(f"ArtifactQueryBase: {lcArtifactQueryBase}")
        #myRMTool = RMTool(myRMConnection,myProjectAreaName,myComponentName,lc)
        #lcArtifactQueryBase = myRMTool.oslcArtifactQueryBase
        lcTreeMember.update({"artifactQueryBase":str(lcArtifactQueryBase)})
        lcTreeMembers.append(lcTreeMember)
                            
        #print(f"ProjectArea: {myProjectArea.title}  {myProjectAreaUri}")
        #print(f"Component: {myComponentName} {myComponentUri}")
        #print(f"ArtifactQueryBase: {myRMTool.oslcArtifactQueryBase}")
    return lcTreeMembers

def buildModuleQueryString(myArtifactQueryCapability,searchType):

    # for RequirementCollection
    if searchType == "Module":
        #myArtifactQueryCapability = myRMTool.oslcArtifactQueryBase
        oslcWhere = "rdf:type=http://open-services.net/ns/rm#RequirementCollection"

        
    
    # For folder Search
    #oslcWhere = "nav:parent=https://clm.example.com:9443/rm/folders/FR_4fP6UFT_Ee2JH8Iv0_GzzA"

    
    oslcRdfPrefix = "rdf=http://www.w3.org/1999/02/22-rdf-syntax-ns#"
    oslcDctermsPrefix = "dcterms=http://purl.org/dc/terms/"
    oslcRmPrefix = "oslc_rm=http://open-services.net/ns/rm#"
    oslcNavPrefix = "nav=http://com.ibm.rdm/navigation#"
    oslcPrefix = "oslc=http://open-services.net/ns/core#"
    colonEncoded = "%2C"
    prefixes = urllib.parse.quote(oslcPrefix) + colonEncoded + urllib.parse.quote(oslcDctermsPrefix) + colonEncoded + urllib.parse.quote(oslcRmPrefix) + colonEncoded + urllib.parse.quote(oslcPrefix)
    #print(prefixes)

    oslcSelect ="dcterms:identifier,dcterms:title,dcterms:description,oslc:instanceShape"
    ##oslcSelect = "*"
    paramOslcSelect = {'oslc.select' : oslcSelect}
    encodedParamOslcSelect = urllib.parse.urlencode(paramOslcSelect, doseq=False, quote_via=urllib.parse.quote)
    #print(encodedParamOslcSelect)

    # for RequirementCollection
    oslcWhere = "rdf:type=http://open-services.net/ns/rm#RequirementCollection"
    # For folder Search
    #oslcWhere = "nav:parent=https://clm.example.com:9443/rm/folders/FR_4fP6UFT_Ee2JH8Iv0_GzzA"

    paramOslcWhere = {'oslc.where' : oslcWhere}
    ##print(paramOslcWhere)
    encodedParamOslcWhere = urllib.parse.urlencode(paramOslcWhere, doseq=False, quote_via=urllib.parse.quote)
    #print(encodedParamOslcWhere)

    paramOslc = {'oslc.prefix' : oslcPrefix}
    encodedParamOslc = urllib.parse.urlencode(paramOslc, doseq=False, quote_via=urllib.parse.quote)
    #print(encodedParamOslc)
    paramRDF = {'oslc.prefix' : oslcRdfPrefix}
    encodedParamRDF = urllib.parse.urlencode(paramRDF, doseq=False, quote_via=urllib.parse.quote)
    #print(encodedParamRDF)
    paramDcTerm = {'oslc.prefix' : oslcDctermsPrefix}
    encodedParamDcTerm = urllib.parse.urlencode(paramDcTerm, doseq=False, quote_via=urllib.parse.quote)
    #print(encodedParamDcTerm)
    paramOslcRm = { 'oslc.prefix' : oslcRmPrefix}
    encodedParamOslcRm = urllib.parse.urlencode(paramOslcRm, doseq=False, quote_via=urllib.parse.quote)
    #print(encodedParamOslcRm)
    paramOslcNav = { 'oslc.prefix' : oslcNavPrefix}
    encodedParamOslcNav = urllib.parse.urlencode(paramOslcNav, doseq=False, quote_via=urllib.parse.quote)
    #print(encodedParamOslcNav)


    #encodedQuery = urllib.parse.urlencode(params, doseq=False, quote_via=urllib.parse.quote)
    #print(encodedQuery)

    #urllib.parse.unquote(encodedQuery)

    ##queryFilter = 'oslc.prefix=dcterms%3D%3Chttp%3A%2F%2Fpurl.org%2Fdc%2Fterms%2F%3E&oslc.select=%2A&oslc.where=dcterms%3Aidentifier%3D344183'
    #queryFilter = "oslc.prefix=dcterms=http://purl.org/dc/terms/&oslc.select=%2A&oslc.where=dcterms:identifier=345998"

    rdfPrefix = "&oslc.prefix=rdf%3D%3Chttp%3A%2F%2Fwww.w3.org%2F1999%2F02%2F22-rdf-syntax-ns%23%3E" # rdf
    dctermsPrefix = "&oslc.prefix=dcterms%3D%3Chttp%3A%2F%2Fpurl.org%2Fdc%2Fterms%2F%3E" # dcterms
    oslcrmPrefix = "&oslc.prefix=oslc_rm%3D%3Chttp%3A%2F%2Fopen-services.net%2Fns%2Frm%23%3E" # oslc_rm
    oslcnavPrefix = "&oslc.prefix=nav%3D%3Chttp%3A%2F%2Fcom.ibm.rdm%2Fnavigation%23%3E" # nav
    oslcPrefix = "&oslc.prefix=oslc%3D%3Chttp%3A%2F%2Fopen-services.net%2Fns%2Fcore%23%3E" # oslc


    oslcSelect = "&oslc.select=%2A"
    #oslcSelect = "&oslc.select=dcterms%3Aidentifier%2Cdcterms%3Atitle%2Cdcterms%3Adescription%2Coslc%3AinstanceShape"
    oslcWhereRMCollection = "&oslc.where=rdf%3Atype%3D%3Chttp%3A%2F%2Fopen-services.net%2Fns%2Frm%23RequirementCollection%3E"
    oslcWhereFolder = "&oslc.where=nav%3Aparent%3D%3Chttps%3A%2F%2Frb-alm-02-t3.de.bosch.com%2Frm%2Ffolders%2FFR_SPOKl86DEeuuzqTYpreiqQ%3E"

    #artifactQueryBase = "https://clm.example.com:9443/rm/views?oslc.query=true&projectURL=https%3A%2F%2Fclm.example.com%3A9443%2Frm%2Fprocess%2Fproject-areas%2F_KBm4gEWDEe24iOc_ypu-kQ"

    requirementCollectionFilter = rdfPrefix + dctermsPrefix + oslcrmPrefix + oslcPrefix + oslcSelect + oslcWhereRMCollection

    # Folders
    #folderFilter = oslcnavPrefix + dctermsPrefix + oslcPrefix + oslcSelect + oslcWhereFolder

    # Artifacts
    oslcArtifactQueryBase = myArtifactQueryCapability
    moduleQueryString = oslcArtifactQueryBase + requirementCollectionFilter
    #myQueryString = artifactQueryBase + folderFilter
    
    return moduleQueryString

def translateXMLFormatedText(plainTextTranslator, primaryTextString):
    # take the xml formatted primaryTextString, use the translator to translate all text elements
    # and return a translated new xml formatted newPrimaryText string

    #print(primaryTextString)
    targetRoot = etree.fromstring(primaryTextString)
    
    for element in targetRoot.iter():
        #print(element)
        #logger.info(element)
        if element.tag == "{http://www.w3.org/1999/xhtml}span":
            pText = ""
            pureText2translate = element.text
            if pureText2translate != None:
                #print(20*"-" + " span " + 20*"-")
                if len(pureText2translate) > 2:
                    output = plainTextTranslator.translate(pureText2translate)
                    #output = output.strip()
                    #output = output.lstrip("Output:")
                    #output = output.lstrip("Ausgabe:")
                    #output = output.strip()
                    element.text = output
                    #print(f"TranslatedElement: {output}")
    
        if element.tag == "{http://www.w3.org/1999/xhtml}div":
            pText = ""
            #print(20*"-" + " div " + 20*"-")
            #print(f"Element Tag: {element.tag}")
            #print(f"Element Text: {element.text}")
            #print(f"Element Text Length: {len(element.text)}")
            #print(f"Element Text to translate: \n{element.text}")
            pureText2translate = element.text
            if pureText2translate != None:
                #print(20*"-")
                #output = translator.translate(pureText2translate)
                if len(pureText2translate) > 2:
                    output = plainTextTranslator.translate(pureText2translate)
                    #output = output.strip()
                    #output = output.lstrip("Output:")
                    #output = output.lstrip("Ausgabe:")
                    #output = output.strip()
                    element.text = output
                    #print(f"TranslatedElement: {output}")
        
        if element.tag == "{http://www.w3.org/1999/xhtml}p":
            pText = ""
            #print(20*"-" + " p " + 20*"-")
            #print(f"Element Tag: {element.tag}")
            #print(f"Element Text: {element.text}")
            #print(f"Element Text Length: {len(element.text)}")
            #print(f"Element Text to translate: \n{element.text}")
            pureText2translate = element.text
            if pureText2translate != None:
                #print(20*"-")
                #output = translator.translate(pureText2translate)
                if len(pureText2translate) > 2:
                    output = plainTextTranslator.translate(pureText2translate)
                    #output = output.strip()
                    #output = output.lstrip("Output:")
                    #output = output.lstrip("Ausgabe:")
                    #output = output.strip()
                    element.text = output
                    #print(f"TranslatedElement: {output}")
        
    newPrimaryText = etree.tostring(targetRoot, encoding='unicode', method='xml', pretty_print=True) # return an XML string
    return newPrimaryText

def primaryTextXML2FormatedText(primaryTextString):
    # from xml formatted primaryTextString, extract the text elements and return plainText only, e.g. for description field
    pText = ""
    try:
        targetRoot = etree.fromstring(primaryTextString)
    except:
        print("PrimaryText is no valid XML")
        return pText
        
    #print(len(targetRoot)
    pText = ""
    myText = ""
    for element in targetRoot.iter():
        #print(element)
        if (element.tag == "{http://www.w3.org/1999/xhtml}div") or (element.tag == "{http://www.w3.org/1999/xhtml}span"):
            
            #print(20*"-")
            #print(f"Element Tag: {element.tag}")
            #print(f"Element Text: {element.text}")
            
            #print(f"Element Text Length: {len(element.text)}")
            #print(f"Element Text to translate: \n{element.text}")
            myText = element.text
            #print(myText)
            if myText is None:
                pText = "\n"
                pass
            else:
                if (len(myText) > 2):
                    # Replace some HTML
                    #&lt;AMR Artist Rendition&gt;
                    myText.replace("&lt;","<")
                    myText.replace("&gt;",">")
                    myText = myText.strip()
                    pText = pText + myText + "\n"
                else:
                    pass

    #newPrimaryText = etree.tostring(targetRoot, encoding='unicode', method='xml', pretty_print=True) # return an XML string
    return pText

def fetchWrappedResource(myRMConnection, resourceUri, contextConfiguationUri=None):
        
    # Note: Thisis hardcoded, must be changed: xmlns:j.0="http://addemonstrator.com/"
    #This is the user defined RDF uri for the satiesfied Link type
    #J_0 = rdflib.Namespace("http://addemonstrator.com/")

    if contextConfiguationUri == None:
        headers_oslc_2_0 = {'Accept': 'application/xml',
                    'OSLC-Core-Version': '2.0',
                    'Content-Type': 'application/xml; charset=utf-8'
                }

    #print(resourceUri)

    if (contextConfiguationUri != None):
        #myRMConnection.setConfigurationContextHeader(contextConfiguationUri)
        headers_oslc_2_0 = {'Accept': 'application/xml',
                'OSLC-Core-Version': '2.0',
                'Content-Type': 'application/xml; charset=utf-8',
                'Configuration-Context': str(contextConfiguationUri)
               }
    try:
        response = myRMConnection.session.get(resourceUri,
                                              allow_redirects=True,
                                              headers=headers_oslc_2_0,
                                              verify=False,
                                              cookies=myRMConnection.session.cookies,
                                              timeout=(3,30))
        #self.RMConnection.printResponseHeaders()
        # Maintenance
        lastResponseText = response.text
        print(response.text)
    except requests.ConnectTimeout:
        print('Request has timed out fetching all resources')
        #self.printHeaders()
    if response.status_code == 200:
        g = rdflib.Graph()
        g.parse(data=response.text,format='application/rdf+xml')
        #print(len(g))
        #myRMResource = RMResource(str(resourceUri))
        myRMResource = RMResource(str(resourceUri))
        rmTypes = {}
    
        # Multiple Instances possible
        types = []
        for t in g.objects(None,RDF.type):
            #print(t)
            types.append(str(t))
        for t in types:
            print(t)
            if t == "http://jazz.net/ns/rm#Module":
                #print("rm found")
                myRMResource.artifactType = "http://jazz.net/ns/rm#Module"
                myRMResource.oslcType = "http://open-services.net/ns/rm#RequirementCollection"
            if t == "http://open-services.net/ns/rm#RequirementCollection":
                #print("rm found")
                myRMResource.oslcType = "http://open-services.net/ns/rm#RequirementCollection"
                
            if t == "http://open-services.net/ns/rm#Requirement":
                #print("rm found")
                myRMResource.oslcType = "http://open-services.net/ns/rm#Requirement"
                myRMResource.artifactType = "http://open-services.net/ns/rm#Requirement" # Default, should be replaced by typeSystem definition
                
            if t == "http://jazz.net/ns/rm#Text":
                #print("text found")
                myRMResource.dngSubType = "text" # should evaluate instance shape
            if t == "http://www.w3.org/1999/02/22-rdf-syntax-ns#Statement":
                #print("link found")
                pass
            if t == "http://jazz.net/ns/rm#WrapperResource": # oslc or dng type? - should evaluate instance shape
                #print("file(image) found")
                myRMResource.dngSubType = "file"
                #myRMResource.dngType = 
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
        myRMResource.links.update({"satisfies" : satisfiesLinks })
        #print()
        #for resourceUri, p, o in g.triples((None,  None, None)):
        #for resourceUri, p, o in g.triples((None,  J_0.satisfies, None)):
            #print(f"{resourceUri} {p} {o}")
            #pass
        
        #for resourceUri, p, o in g.triples((resourceUri,  None, None)):
            #print(f"{resourceUri} {p} {o}")
        myRMResource.identifier = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
        myRMResource.instanceShape = str(g.value(URIRef(resourceUri),OSLC.instanceShape))
        myRMResource.serviceProvider = str(g.value(URIRef(resourceUri),OSLC.serviceProvider))
        myRMResource.title = str(g.value(URIRef(resourceUri),DCTERMS.title))
        myRMResource.navParent = str(g.value(URIRef(resourceUri),NAV.parent))
        myRMResource.creator = str(g.value(URIRef(resourceUri),DCTERMS.creator))
        myRMResource.contributor = str(g.value(URIRef(resourceUri),DCTERMS.contributor))
        myRMResource.created = str(g.value(URIRef(resourceUri),DCTERMS.created))
        myRMResource.modified = str(g.value(URIRef(resourceUri),DCTERMS.modified))
        myRMResource.description = str(g.value(URIRef(resourceUri),DCTERMS.description))
        myRMResource.component = str(g.value(URIRef(resourceUri),OSLC_CONFIG.component))
        myRMResource.projectArea = str(g.value(URIRef(resourceUri),PROCESS.projectArea))
        myRMResource.accessControl = str(g.value(URIRef(resourceUri),ACP.accessControl))
        myRMResource.primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))
    
        myRMResource.responseText = response.text

    else:
        print(f"Error {response.status_code} fetching resource: {resourceUri}")
        myRMResource = RMResource()

    return myRMResource, response

def extractEmbeddedImagesFromPrimaryText(primaryTextString):
    myImages = []
    logText = "extracting images"
    try:
        myRoot = etree.fromstring(primaryTextString)
        for element in myRoot.iter():
            #pprint.pp(element.tag)
            #print(element.attrib)        
            if (element.tag == "{http://www.w3.org/1999/xhtml}img"):
                #print("image")
                #pprint.pp(element.tag)
                #pprint.pp(element.attrib['alt'])
                #pprint.pp(element.attrib['src'])
                alt_text = str(element.attrib['alt'])
                src_uri = str(element.attrib['src'])
                myImages.append((alt_text, src_uri))
                #print(myImages)
        #self.images = myImages
    except:
        logText = "Warning: PrimaryText is no valid XML or empty"
    return myImages, logText

def extractEmbeddedHrefsFromPrimaryText(primaryTextString):
    myHrefs = []
    logText = "extracting hrefs (Terms)"
    try:
        myRoot = etree.fromstring(primaryTextString)
        for element in myRoot.iter():
            if (element.tag == "{http://www.w3.org/1999/xhtml}a"):
                hrefUri = str(element.attrib['href'])
                hrefText = str(element.text) # Term
                
                children = list(element)
                #print(len(children))
                if len(children) == 1:
                    for c in children:
                        #print(c.tag)
                        #print(c.text)
                        hrefText = str(c.text) # Term
                #print(hrefUri,hrefText)
                myHrefs.append((hrefText,hrefUri))
    #self.hrefs = myHrefs
    except:
        logText = "Warning: PrimaryText is no valid XML or empty"
    
    return myHrefs, logText

def downloadWrappedResource(myRMConnection, myRMResource):
    if myRMResource.artifactFormat == "file":
        #should be downloadable
        myFileName = myRMResource.title
        if "Image:" in myRMResource.title:
            myFileName = myFileName.split(":")[1]
            myFileName = myFileName.strip()
        myFileName = myFileName.replace(" ", "_")
        DOWNLOAD_LOCATION = "./md_docs/" + myFileName
        print(DOWNLOAD_LOCATION)
        #folderUri = "https://161.156.81.64:9443/rm/folders/FR_k3KBgMR4EfCZ3qfW9BZagA"
        #folderuri = myRMResource.navParent
        #myFolder = fetchFolderDetails(myRMConnection,folderUri,myRMContextConfiguationUri)
        #print(f"Component: {myFolder.component} - Folder: {myFolder.title}")
        downloadUrl = myRMResource.wrappedResourceRevision
        response = myRMConnection.session.get(downloadUrl,
                                          stream=True,
                                          allow_redirects=True,
                                          verify=False,        
                                          cookies=myRMConnection.session.cookies)
    
        with open(DOWNLOAD_LOCATION, "wb") as handle:
            for data in tqdm(response.iter_content(chunk_size=1024), unit="kB"):
                handle.write(data)
        
        mdLinkFromWrappedResource = "[" + str(myRMResource.title) + "]" + "(" + DOWNLOAD_LOCATION +")"
        return mdLinkFromWrappedResource


def fetchRequirementResource(myRMConnection, resourceUri, contextConfiguationUri=None, logger=None):
        
    # Note: Thisis hardcoded, must be changed: xmlns:j.0="http://addemonstrator.com/"
    #This is the user defined RDF uri for the satiesfied Link type
    #J_0 = rdflib.Namespace("http://addemonstrator.com/")
    #J_0 = rdflib.Namespace("http://bosch.com/dng/link-type/Satisfaction")

    # Move this
    public_rm_10 = rdflib.Namespace("http://www.ibm.com/xmlns/rm/public/1.0/")
    rmTypeSystemArtifactTypes = [
        "http://bosch.com/dng/artifact-type/Information",
        "http://bosch.com/dng/artifact-type/ComponentRequirement",
        "http://bosch.com/dng/artifact-type/ComponentRequirementSpecification",
        "http://bosch.com/dng/artifact-type/Heading",
        "http://bosch.com/dng/artifact-type/Software-Requirement",
        "http://bosch.com/dng/artifact-type/Software-Requirement-Specification",
        "http://bosch.com/dng/artifact-type/Stakeholder-Requirement",
        "http://bosch.com/dng/artifact-type/Stakeholder-Requirement-Specification",
        "http://bosch.com/dng/artifact-type/System-Requirement",
        "http://bosch.com/dng/artifact-type/System-Requirement-Specification",
        "http://bosch.com/dng/artifact-type/EESystemRequirement",
        "http://bosch.com/dng/artifact-type/EESystemRequirementSpecification",
        "http://bosch.com/dng/artifact-type/VehicleRequirement",
        "http://bosch.com/dng/artifact-type/VehicleRequirementSpecification",
        "http://bosch.com/dng/artifact-type/COM-Signal",
        "http://bosch.com/dng/artifact-type/Term",
        "http://bosch.com/dng/artifact-type/Mode",
        "http://bosch.com/dng/artifact-type/Parameter",
        "http://bosch.com/dng/artifact-type/SystemSignal"
        

    ]
    rmResourceTypes = [
        "http://open-services.net/ns/rm#Requirement",
        "http://open-services.net/ns/rm#RequirementCollection",
        "http://jazz.net/ns/rm#WrapperResource",
        "rm:diagramImage"
    ]
    rmFormatTypes = [
        "http://jazz.net/ns/rm#Diagram",
        "http://jazz.net/ns/rm#Module",
        "http://jazz.net/ns/rm#Text",
        "http://jazz.net/ns/rm#WrapperResource",
        "http://jazz.net/ns/rm#Collection",
        "http://jazz.net/ns/rm#Part",
        "http://jazz.net/ns/rm#Sketch",
        "http://jazz.net/ns/rm#ScreenFlow",
        "http://jazz.net/ns/rm#Storyboard",
        "http://jazz.net/ns/rm#BusinessProcessDiagram",
        "http://jazz.net/ns/rm#SimpleFlowDiagram",
        "http://jazz.net/ns/rm#UseCaseDiagram",
    ]
    

    headers_oslc_2_0 = {'Accept': 'application/xml',
                'OSLC-Core-Version': '2.0',
                'Content-Type': 'application/xml; charset=utf-8',
                #'Configuration-Context': str(contextConfiguationUri)
               }
    
    #print(resourceUri)

    if (contextConfiguationUri != None):
        myRMConnection.setConfigurationContextHeader(contextConfiguationUri)
        headers_oslc_2_0 = {'Accept': 'application/xml',
                'OSLC-Core-Version': '2.0',
                'Content-Type': 'application/xml; charset=utf-8',
                'Configuration-Context': str(contextConfiguationUri)
               }
        response = myRMConnection.session.get(resourceUri,
                                              allow_redirects=True,
                                              headers=headers_oslc_2_0,
                                              verify=False,
                                              cookies=myRMConnection.session.cookies,
                                              timeout=(3,30))
    try:
        headers_oslc_2_0 = {'Accept': 'application/xml',
                'OSLC-Core-Version': '2.0',
                'Content-Type': 'application/xml; charset=utf-8'
               }
        response = myRMConnection.session.get(resourceUri,
                                              allow_redirects=True,
                                              headers=headers_oslc_2_0,
                                              verify=False,
                                              cookies=myRMConnection.session.cookies,
                                              timeout=(3,30))
        #self.RMConnection.printResponseHeaders()
        # Maintenance
        lastResponseText = response.text
        #print(response.text)
    except requests.ConnectTimeout:
        print('Request has timed out fetching all resources')
        #self.printHeaders()
    
    g = rdflib.Graph()
    g.parse(data=response.text,format='application/rdf+xml')
    #print(len(g))
    
    myRMResource = RMResource(str(resourceUri))
    
    # Multiple Instances possible
    for t in g.objects(None,RDF.type):
        myRMResource.types.append(str(t))
    
    for t in g.objects(None,RDF.type):
        #print(t, type(t))
        if str(t) in rmTypeSystemArtifactTypes:
            #print(f"ArtifactType: {t}")
            myRMResource.artifactType = str(t)
        if str(t) in rmResourceTypes:
            #print(f"ResourceType: {t}")
            if str(t) == "http://open-services.net/ns/rm#RequirementCollection":
                myRMResource.rmBaseType = "requirementCollection" # module or collection
            if str(t) == "http://open-services.net/ns/rm#Requirement":
                myRMResource.rmBaseType = "requirement"
            if str(t) == "http://jazz.net/ns/rm#WrapperResource":
                print(f"Resource {resourceUri} is wrapperResource")
                myRMResource.rmBaseType = "wrapper"
                myRMResource.isWrappedResource = True
                myRMResource.wrappedResource = str(g.value(URIRef(resourceUri),public_rm_10.wrappedResource))
                myRMResource.wrappedResourceContentType = str(g.value(URIRef(resourceUri),public_rm_10.wrappedResourceContentType))
                myRMResource.wrappedResourceRevision = str(g.value(URIRef(resourceUri),public_rm_10.wrappedResourceRevision))
                print(f"WrappedResource ContentType: {myRMResource.wrappedResourceContentType}")
                print(f"WrappedResource Revision: {myRMResource.wrappedResourceRevision} is wrapperResource")
                print(f"WrappedResource: {myRMResource.wrappedResource} is wrapperResource")
                if not logger is None:
                    logger.info(f"WrappedResource ContentType: {myRMResource.wrappedResourceContentType}")
                    logger.info(f"WrappedResource Revision: {myRMResource.wrappedResourceRevision} is wrapperResource")
                    logger.info(f"WrappedResource: {myRMResource.wrappedResource} is wrapperResource")

        if str(t) in rmFormatTypes:
            #print(f"ArtifactFormat: {t}")
            
            if str(t) == "http://jazz.net/ns/rm#Collection":
                myRMResource.artifactFormat = "Collection" # Label, Value = Collection
                #print(myRMResource.artifactFormat)
            
            if str(t) == "http://jazz.net/ns/rm#Text":
                myRMResource.artifactFormat = "Text" # Label, Value = Text
                #print(myRMResource.artifactFormat)
            
            if str(t) == "http://jazz.net/ns/rm#Part":
                myRMResource.artifactFormat = "Part" # Label, Value = Part
                #print(myRMResource.artifactFormat)

            if str(t) == "http://jazz.net/ns/rm#Sketch":
                myRMResource.artifactFormat = "Sketch" # Label, Value = Sketch
                #print(myRMResource.artifactFormat)
            	
            if str(t) == "http://jazz.net/ns/rm#ScreenFlow":
                myRMResource.artifactFormat = "ScreenFlow" # Label = "Screen Flow", Value = ScreenFlow
                #print(myRMResource.artifactFormat)
            
            if str(t) == "http://jazz.net/ns/rm#Storyboard":
                myRMResource.artifactFormat = "Storyboard" # Label, Value = Storyboard
                #print(myRMResource.artifactFormat)
            
            if str(t) == "http://jazz.net/ns/rm#BusinessProcessDiagram":
                myRMResource.artifactFormat = "BusinessProcessDiagram" # Label: Business Process Diagram, Value = BusinessProcessDiagram
                #print(myRMResource.artifactFormat)
           
            if str(t) == "http://jazz.net/ns/rm#SimpleFlowDiagram":
                myRMResource.artifactFormat = "SimpleFlowDiagram" # Label: Simple Flow Diagram, Value = SimpleFlowDiagram
                #print(myRMResource.artifactFormat)
            
            if str(t) == "http://jazz.net/ns/rm#UseCaseDiagram":
                myRMResource.artifactFormat = "UseCaseDiagram" # Label:  Use-Case Diagram, Value = UseCaseDiagram
                #print(myRMResource.artifactFormat)

            if str(t) == "http://jazz.net/ns/rm#Diagram":
                myRMResource.artifactFormat = "Diagram"
                print(myRMResource.artifactFormat)
            if str(t) == "http://jazz.net/ns/rm#Module":
                myRMResource.artifactFormat = "Module"
           
            if str(t) == "http://jazz.net/ns/rm#WrapperResource":
                myRMResource.artifactFormat = "WrapperResource" # Label: File, Value: WrapperResource
                #print(myRMResource.artifactFormat)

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
    """
    print("Process Links:")
    print("Satisfies Links:")
    satisfiesLinks = {}
    for link in g.objects(None, J_0.satisfies):
        print(link)
        satisfiesLinks.update({str(link) : str(J_0.satisfies) })
    myRMResource.links.update({"satisfies" : satisfiesLinks })
    print()
    """
    #for resourceUri, p, o in g.triples((None,  None, None)):
    #for resourceUri, p, o in g.triples((None,  J_0.satisfies, None)):
        #print(f"{resourceUri} {p} {o}")
        #pass
    
    #for resourceUri, p, o in g.triples((resourceUri,  None, None)):
        #print(f"{resourceUri} {p} {o}")
    myRMResource.identifier = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
    myRMResource.instanceShape = str(g.value(URIRef(resourceUri),OSLC.instanceShape))
    myRMResource.serviceProvider = str(g.value(URIRef(resourceUri),OSLC.serviceProvider))
    myRMResource.title = str(g.value(URIRef(resourceUri),DCTERMS.title))
    myRMResource.navParent = str(g.value(URIRef(resourceUri),NAV.parent))
    myRMResource.creator = str(g.value(URIRef(resourceUri),DCTERMS.creator))
    myRMResource.contributor = str(g.value(URIRef(resourceUri),DCTERMS.contributor))
    myRMResource.created = str(g.value(URIRef(resourceUri),DCTERMS.created))
    myRMResource.modified = str(g.value(URIRef(resourceUri),DCTERMS.modified))
    myRMResource.description = str(g.value(URIRef(resourceUri),DCTERMS.description))
    myRMResource.component = str(g.value(URIRef(resourceUri),OSLC_CONFIG.component))
    myRMResource.projectArea = str(g.value(URIRef(resourceUri),PROCESS.projectArea))
    myRMResource.accessControl = str(g.value(URIRef(resourceUri),ACP.accessControl))
    myRMResource.primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))

    #
    if myRMResource.primaryText is None or myRMResource.primaryText == "":
        print(f"Warning, primaryText field is empty, artifact: {myRMResource.identifier}")
    else:
        primaryText = myRMResource.primaryText
        myRMResource.embeddedImages, logText = extractEmbeddedImagesFromPrimaryText(primaryText)
        myRMResource.embeddedHrefs, logText  = extractEmbeddedHrefsFromPrimaryText(primaryText)
        myRMResource.mdFormattedText = convert(primaryText)

    myRMResource.responseText = response.text
    
    verbose = False
    if verbose:
        print(myRMResource.identifier)
        print(myRMResource.title)
        print(myRMResource.oslcType)
        print(f"RMArtifactType: {myRMResource.artifactType}")
        print(f"RMArtifactFormat: {myRMResource.artifactFormat}")
        print(f"ResourceUri: {myRMResource.resourceUri}")
        print(f"ComponentUri: {myRMResource.component}")
        print(f"ProjectAreaUri: {myRMResource.projectArea }")
        print(f"Types: {myRMResource.types }")
        print(f"ServiceProvider: {myRMResource.serviceProvider}")
        print(f"Creator: {myRMResource.creator}")
        print(f"Created: {myRMResource.created}")
        print(f"Contributor: {myRMResource.contributor}")
        print(f"Modified: {myRMResource.modified}")
        
        print()
        print(myRMResource.embeddedHrefs)
        print(myRMResource.embeddedImages)
        print()
        print(myRMResource.navParent)
        if myRMResource.isWrappedResource:
            print(f"WrappedResource: {myRMResource.isWrappedResource}")
            print(f"WrappedResourceUri: {myRMResource.wrappedResourceUri}")
            print(f"WrappedResourceRevision: {myRMResource.wrappedResourceRevision}")
            print(f"wrappedResourceContentType: {myRMResource.wrappedResourceContentType}")
        print("embedded items:")
        print(myRMResource.hasWrappedResource)
        print(myRMResource.embeddedImages)
        print(myRMResource.links)
        print(myRMResource.satisfactionLinksInsideComponent)
        print(myRMResource.satisfactionLinksAcrossComponent)



    return myRMResource

def getHrefsFromRMResourceEmbeddedHrefs(myRMConnection, myRMResource, myContextConfigurationUri):
    hrefResources = {}
    i=0
    for hName, wrUri in myRMResource.embeddedHrefs:
        myRMWrappedResource = RMWrappedResource(myRMConnection, wrUri, myContextConfigurationUri)
        i+=1
        #print(hName, wrUri )
        if hName == "" or hName == None:
            hName="Term"
        myRMWrappedResource.title = hName
        hName=hName + "_" + str(i) + "_" + str(myRMResource.identifier)
        myRMWrappedResource.projectArea = myRMResource.projectArea
        myRMWrappedResource.component = myRMResource.component
        #myRMWrappedResource.downloadUri = None
        #myRMWrappedResource.downloadLocation = None
        myRMWrappedResource.type = "href" # hopefully
        
        hrefResources.update({wrUri : myRMWrappedResource})
        #myRMWrappedResource = fetchWrappedResource(myRMConnection,wrUri,myContextConfigurationUri)
    return hrefResources

# deprecated    
def getEmbeddedImagesFromRMResource(myRMConnection, myRMResource, myContextConfigurationUri):
    emdeddedImages = {}
    wrappedResources = {}
    i=0
    if len(myRMResource.embeddedImages) > 0:
        for imageName, wrUri in myRMResource.embeddedImages:
            i+=1
            defaultName = "embedded_image"
            if imageName == "" or imageName == None:
                imageName=defaultName
            imageName=imageName.replace(" ","_")
            imageName=str(myRMResource.identifier) + "_" + imageName + "_" + str(i)
            print(imageName, wrUri)
            # new RMWrappedResource, resourceUri = wrUri
            myRMWrappedResource = RMWrappedResource(myRMConnection, wrUri, myContextConfigurationUri)
            myRMWrappedResource.title = imageName
            # hopefully
            myRMWrappedResource.wrappedResourceContentType = "image/png"
            myRMWrappedResource.type = "file"
            myRMWrappedResource.artifactFormat = "File"
            #map attributes
            myRMWrappedResource.projectArea = myRMResource.projectArea
            myRMWrappedResource.component = myRMResource.component
            
            if myRMResource.navParent is None:
                pass
            else:
                myRMWrappedResource.parentFolderUri = myRMResource.navParent
                myRMWrappedResource.parentFolderName = None # TBD
                
            if myRMResource.artifactFormat == "Text":
                # for embedded images
                myRMWrappedResource.wrappedResourceContentType = myRMResource.wrappedResourceContentType
                myRMWrappedResource.wrappedResourceRevision = myRMResource.wrappedResourceRevision
            if myRMResource.artifactFormat == "File":
                pass
                
            myRMWrappedResource.downloadUri = wrUri
            myRMWrappedResource.downloadLocation = "./md_docs/images/" + imageName + ".png"
            myImageLoadLinkLocation = "./images/" + imageName + ".png"
            myRMWrappedResource.downloadStatus = False
            DOWNLOAD_LOCATION = myRMWrappedResource.downloadLocation
            # download
            DOWNLOAD_LOCATION = myRMWrappedResource.downloadLocation
            response = myRMConnection.session.get(myRMWrappedResource.downloadUri,
                                                  stream=True,
                                                  allow_redirects=True,
                                                  verify=False,        
                                                  cookies=myRMConnection.session.cookies)
            
            with open(DOWNLOAD_LOCATION, "wb") as handle:
                for data in tqdm(response.iter_content(chunk_size=1024), unit="kB"):
                    handle.write(data)
                myRMWrappedResource.md_link = "![" + str(myRMResource.title) + "]" + "(" + myImageLoadLinkLocation +")"
                myRMWrappedResource.downloadStatus = True
            wrappedResources.update({wrUri : myRMWrappedResource})
            #myRMWrappedResource = fetchWrappedResource(myRMConnection,wrUri,myContextConfigurationUri)
    return wrappedResources

def getWrappedResorcesFromRMResource(myRMConnection, myRMResource, myContextConfigurationUri):
    myRMWrappedResources = []
    embeddedHrefs = []
    embeddedImages = []
    i=0
    import os
    # RMResource is the WrappedResource
    if myRMResource.isWrappedResource:

        if not os.path.isdir( "./md_docs/" + str(myRMResource.identifier)):
            os.mkdir("./md_docs/" + str(myRMResource.identifier))

        print(myRMResource.title, myRMResource.resourceUri)
        myRMWrappedResource = RMWrappedResource(myRMConnection, myRMResource.resourceUri, myContextConfigurationUri)
        # mapp attributes myRMResource to myRMWrappedResource
        myRMWrappedResource.resourceUri = myRMResource.wrappedResource # assign this to RMWR
        myRMWrappedResource.identifier = myRMResource.identifier # only avalable, if RMWR is a RMRS
        myRMWrappedResource.title = myRMResource.title
        myRMWrappedResource.projectArea = myRMResource.projectArea
        myRMWrappedResource.component = myRMResource.component
        myRMWrappedResource.wrappedResourceContentType = myRMResource.wrappedResourceContentType
        myRMWrappedResource.wrappedResourceRevision = myRMResource.wrappedResourceRevision
        myRMWrappedResource.downloadUri = myRMResource.wrappedResourceRevision # take the revision for download
            
        # File Resource, 'image/png'
        if myRMResource.wrappedResourceContentType == 'image/png':
            # build  filename
            defaultfilename = "image.png" # default
            #myRMWrappedResource.downloadLocation = "./md_docs/" + str(myRMResource.identifier) + "/" + str(myRMResource.identifier) + "_image.png"
            myRMWrappedResource.downloadLocation = "./md_docs/images/" + str(myRMResource.identifier) + "_image.png"

            chunks = myRMResource.title.split(" ")
            if len(chunks) > 2: # take the last chunk
                filename = chunks[-1]
            else:
                filename = defaultfilename
            #print(f"From title {myRMResource.title} -> Filename for download: {filename}, download from uri: {myRMWrappedResource.downloadUri}")
            myRMWrappedResource.downloadLocation = "./md_docs/images/" + str(myRMResource.identifier) + "_" + filename
            myRMWrappedResource.mdLinkLocation = "./" + str(myRMResource.identifier) + "_" + filename # for se inside md doc
            myRMWrappedResource.type = "file"
            # download binary image/png
            #print(f"Download {filename} from {myRMWrappedResource.downloadLocation}")
            response = myRMConnection.session.get(myRMWrappedResource.wrappedResourceRevision,
                                                  stream=True,
                                                  allow_redirects=True,
                                                  verify=False,        
                                                  cookies=myRMConnection.session.cookies)
            with open(myRMWrappedResource.downloadLocation, "wb") as handle:
                for data in tqdm(response.iter_content(chunk_size=1024), unit="kB"):
                    handle.write(data)
                #import png image into md doc
                myRMWrappedResource.md_link = "![" + str(myRMResource.title) + "]" + "(" + str(myRMWrappedResource.mdLinkLocation) +")"
                myRMWrappedResource.downloadStatus = True

        # File Resource, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', xlsx file
        if myRMResource.wrappedResourceContentType == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet':
            # build  filename
            defaultfilename = "sheetFromELM.xlsx" # default
            myRMWrappedResource.downloadLocation = "./md_docs/" + "attachments/" + str(myRMResource.identifier) + "_sheetFromELM.xlsx"

            chunks = myRMResource.title.split(" ")
            if len(chunks) > 2: # take the last chunk
                filename = chunks[-1]
            else:
                filename = defaultfilename
            #print(f"From title {myRMResource.title} -> FileName for download: {filename}, download from uri: {myRMWrappedResource.downloadUri}")
            myRMWrappedResource.mdLinkLocation = "./attachements/" + str(myRMResource.identifier) + "_" + filename
            # download binary xlsx
            #print(f"Download {filename} from {myRMWrappedResource.downloadLocation}")
            response = myRMConnection.session.get(myRMWrappedResource.wrappedResourceRevision,
                                                  stream=True,
                                                  allow_redirects=True,
                                                  verify=False,        
                                                  cookies=myRMConnection.session.cookies)
            with open(myRMWrappedResource.downloadLocation, "wb") as handle:
                for data in tqdm(response.iter_content(chunk_size=1024), unit="kB"):
                    handle.write(data)
                    # link to file
                myRMWrappedResource.md_link = "[" + str(myRMResource.title) + "]" + "(" + str(myRMWrappedResource.mdLinkLocation) +")"
                myRMWrappedResource.downloadStatus = True
        
        #myRMWrappedResources.update({ myRMWrappedResource.downloadUri : myRMWrappedResource} )
        myRMWrappedResources.append(myRMWrappedResource)

    else: # embedded items: img, hrefs
       
        embeddedHrefs = extractEmbeddedHrefsFromPrimaryText(myRMResource.primaryText)
        myRMResource.embeddedHrefs = embeddedHrefs
        embeddedImages = extractEmbeddedImagesFromPrimaryText(myRMResource.primaryText)
        myRMResource.embeddedImages = embeddedImages
        i=0
        for img in embeddedImages:

            i+=1
            #print(f"Embedded image name: {img[0]}, image wrapped resource downloadUri: {img[1]}")
            #imageName = img[0]
            downloadUri = img[1]
            imageResourceUri = img[1]
            myRMWrappedResource = RMWrappedResource(myRMConnection, imageResourceUri, myContextConfigurationUri)
            # mapp attributes myRMResource to myRMWrappedResource
            #myRMWrappedResource.resourceUri = myRMResource.wrappedResource # assign this to RMWR
            myRMWrappedResource.identifier = str(myRMResource.identifier) + "_" + str(i) # only avalable, if RMWR is a RMRS
            myRMWrappedResource.title = img[0]
            myRMWrappedResource.projectArea = myRMResource.projectArea
            myRMWrappedResource.component = myRMResource.component
            myRMWrappedResource.wrappedResourceContentType = 'image/png'
            myRMWrappedResource.wrappedResourceRevision = downloadUri
            #myRMWrappedResource.wrappedResourceUri = downloadUri
            myRMWrappedResource.downloadUri = downloadUri

            # build  filename
            defaultfilename = "embedded_image.png" # default
            myRMWrappedResource.downloadLocation = "./md_docs/" + str(myRMResource.identifier) + "/" + str(myRMResource.identifier) + " embedded_image.png"
            
            #print(f"From title {myRMWrappedResource.title} -> Filename for download: {defaultfilename}, download from uri: {downloadUri}")
            #myRMWrappedResource.downloadLocation = "./md_docs/" + str(myRMResource.identifier) + "_" + str(i) + "_" + defaultfilename
            myRMWrappedResource.mdLinkLocation = "./" + str(myRMResource.identifier) + "/" + str(myRMResource.identifier) + "_" + str(i) + "_" + defaultfilename
            myRMWrappedResource.type = "image/png"
            # download binary image/png
            #print(f"Download {myRMWrappedResource.title} from {downloadUri}")
            response = myRMConnection.session.get(downloadUri,
                                                  stream=True,
                                                  allow_redirects=True,
                                                  verify=False,        
                                                  cookies=myRMConnection.session.cookies)
            with open(myRMWrappedResource.downloadLocation, "wb") as handle:
                for data in tqdm(response.iter_content(chunk_size=1024), unit="kB"):
                    handle.write(data)
                #import png image into md doc
                myRMWrappedResource.md_link = "![" + str(myRMResource.title) + "]" + "(" + str(myRMWrappedResource.mdLinkLocation) +")"
                myRMWrappedResource.downloadStatus = True

            #myRMWrappedResources.update({downloadUri : myRMWrappedResource})
            myRMWrappedResources.append(myRMWrappedResource)
        
        """
        h=0
        for href in embeddedHrefs:
            h+=1
            print(f"Embedded href name: {href[0]}, hRefUri: {href[1]}")
            hrefName = href[0]
            hrefUri = href1[1]
            # new resource for href
            myRMWrappedResource = RMWrappedResource(myRMConnection, hrefUri, myContextConfigurationUri)
            #print(hName, wrUri )
            if hName == "" or hName == None:
                hName="Term"
            myRMWrappedResource.title = hName
            hName = str(myRMResource.identifier) + "_" + hName + "_" + str(h)
            myRMWrappedResource.projectArea = myRMResource.projectArea
            myRMWrappedResource.component = myRMResource.component
            #myRMWrappedResource.downloadUri = None
            #myRMWrappedResource.downloadLocation = None
            myRMWrappedResource.type = "href" # hopefully
        
        hrefResources.update({wrUri : myRMWrappedResource})
        """
    return myRMWrappedResources, embeddedHrefs, embeddedImages

def generateArtifactNodesFromRMModuleBindings(myRMConnection, contextConfigurationUri, mylocalConfigurationUri, myRMModule, bindings, logger):
    verbose=False



    artifactTypeNameLookUp = {}
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/Information":"Information"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/ComponentRequirement":"ComponentRequirement"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/ComponentRequirementSpecification":"ComponentRequirement-Specification"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/Heading":"Heading"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/Software-Requirement":"SoftwareRequirement"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/Software-Requirement-Specification":"SoftwareRequirement-Specification"})

    
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/Stakeholder-Requirement":"StakeholderRequirement"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/Stakeholder-Requirement-Specification":"StakeholderRequirement-Specification"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/System-Requirement":"SystemRequirement"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/System-Requirement-Specification":"SystemRequirement-Specification"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/EESystemRequirement":"EESystemRequirement"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/EESystemRequirementSpecification":"EESystemRequirement-Specification"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/VehicleRequirement":"VehicleSystemRequirement"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/VehicleRequirementSpecification":"VehicleSystemRequirement-Specification"})

    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/Term" : "Term"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/COM-Signal" : "COM-Signal"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/Mode" : "Mode"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/Parameter":"Parameter"})
    artifactTypeNameLookUp.update({"http://bosch.com/dng/artifact-type/SystemSignal":"SystemSignal"})
    
    ################
    # First Run
    ################
    
    # for moduleInfo
    productWrappedResources = {}
    productHrefResources = {}
    productEmbeddedImages = {}
    
    # measure duration
    starting_time = time.time()
    moduleInfo = {}
    # Fetch root Node
    RMArtifactNodes = {} # index is 0..n, bookOrderList 
    structureIndexLookup = {} # {k:uri}, uris may occorr several times
    reverseStructureIndexLookup = {} # uri,k
    #baseArtifactUriLookup={} #{uri:[k]} - ReverseLookup
    parentIndex={} #{k:parentBUri}
    
    artifactDuplicatesLookup = {} # index: unique uri, occurrence
    #flatModuleNodesUriLookup = {} # index: unique uri, occurrence
    moduleNodeList = []
    moduleName = myRMModule.title
    
    NodeList=[]
    baseArtifactList=[]
    k=0
    
    for b in bindings:
        if verbose:
            print(f"Position: {k}")
            #print(b)
            print(f"bUri: {b['uri']}")
            print(f"isHeading: {b['isHeading']}")
            #print(b['boundArtifact'])
            print(f"BaseArtifactUri (BoundArtifact): {b['boundArtifact']}")
            #print(f"ChildBindings: {b["childBindings"]}")
        myUri = b['uri']
        myHeading = b['isHeading']
        if myUri in reverseStructureIndexLookup.keys():
            #print(f"Warning, duplicate item found: {myUri}") # Should not happen for module artifacts
            logger.info(f"Warning, duplicate item found: {myUri}")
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
            #print(f"Warning, duplicate Reference detected: {n-1} for Base {baseUri}")
            logger.info(f"Warning, duplicate Reference detected: {n-1} for Base {baseUri}")
        else:
            n = 1 # new
            artifactDuplicatesLookup.update({baseUri:n})
            if verbose:
                print(f"Reference Count: 1 for Base {baseUri}")
        
        # must be updated in second run!
        parentIndex.update({k:myUri})     
    

        # first item (0) is the module itself
        if k > 0 :
            
            artifact = fetchRequirementResource(myRMConnection, myUri, str(mylocalConfigurationUri), logger) # lc or GC ???
            
            if artifact.isWrappedResource:
                # artifact isWrappedResource: xlsx, png
                # There should be only one per node!
                
                #myRMWrappedResource = getWrappedResorceFromRMResource(myRMConnection, artifact, contextConfigurationUri)
                myRMWrappedResourceList, embeddedHrefs, embeddedImages  = getWrappedResorcesFromRMResource(myRMConnection, artifact, contextConfigurationUri)
                #print(len(myRMWrappedResources))
                if len(myRMWrappedResourceList) > 0:
                    myRMWrappedResource = myRMWrappedResourceList[0]
                
                artifactNode.wrappedResource = myRMWrappedResource # TBD
                logger.info(f"Uri for wrappedResource: {artifact.resourceUri} - wrappedResourceUri: {myRMWrappedResource.resourceUri}")
                productWrappedResources.update({artifact.resourceUri : myRMWrappedResource})

            # artifact HRefs, a node my contain 0..n hrefs
            artifactHrefResources = getHrefsFromRMResourceEmbeddedHrefs(myRMConnection, artifact, contextConfigurationUri)
            logger.info(f"Artifact {artifact.identifier} {artifact.resourceUri} has {len(artifactHrefResources)} href/term resources")
            if len(artifactHrefResources) > 0:
                # append wrappedArtifactResorces to wrappedModuleResources
                #orig |= extra
                productHrefResources.update(artifactHrefResources)
                mdEmbeddedHrefs = []
                
                for u, wr in artifactHrefResources.items():
                    mdLink = "[Term/href : " + str(wr.title) + "](" + str(wr.resourceUri) + ")"
                    mdEmbeddedHrefs.append(mdLink)
                
                artifactNode.mdEmbeddedHrefs = mdEmbeddedHrefs



            # artifact embeddedImages, a node my contain 0..n hrefs
            artifactEmbeddedImages = getEmbeddedImagesFromRMResource(myRMConnection, artifact, contextConfigurationUri)
            logger.info(f"Artifact {artifact.identifier} {artifact.resourceUri} has {len(artifactEmbeddedImages)} href/term resources")
            if len(artifactEmbeddedImages) > 0:
                # append wrappedArtifactResorces to wrappedModuleResources
                #orig |= extra
                productEmbeddedImages.update(artifactEmbeddedImages)
                mdEmbeddedImages = []
                for u, wr in artifactEmbeddedImages.items():
                    if wr.downloadStatus: # image should exist locally
                        mdLink = "![Image: " + str(wr.title) + "](" + str(wr.downloadLocation) + ")"
                    else:
                        print("download to local image needed")
                        mdLink = "![Image: "  + str(wr.title) + "](" + str(wr.downloadUri) + ")"
                    mdEmbeddedImages.append(mdLink)
                artifactNode.mdEmbeddedImages = mdEmbeddedImages


            artifactNode = RMArtifactNode(myUri) # new Node
            #print(f"Title: {artifactNode.title}")
            artifactNode.id = artifact.identifier
            artifactNode.title = artifact.title
            artifactNode.modified = artifact.modified
            artifactNode.links = artifact.links
            artifactNode.isHeading = myHeading
            

            if not artifact.artifactType is None:
                #print(artifact.artifactType, type(artifact.artifactType))
                artifactNode.typeName = artifactTypeNameLookUp[str(artifact.artifactType)]
            if not artifact.artifactFormat is None:
                #print(artifact.artifactFormat, type(artifact.artifactFormat))
                artifactNode.format = str(artifact.artifactFormat)

            if artifact.primaryText is None:
                artifactNode.primaryText = artifact.title
                artifactNode.plainPrimaryText = artifact.title
                artifactNode.contentMD = artifact.title
            else:
                artifactNode.primaryText = artifact.primaryText
                plainText = primaryTextXML2FormatedText(artifact.primaryText)
                if len(plainText) > 5:
                    artifactNode.plainPrimaryText = plainText.strip()
                else:
                    artifactNode.plainPrimaryText = artifact.title
                mdText =  convert(artifact.primaryText)
                artifactNode.contentMD = mdText

            artifactNode.orderId = k
            artifactNode.parentOrderId = 0
            artifactNode.baseArtifactUri = baseUri
            
        else: # k == 0
            # Module settings
            print(f"ModuleUri: {moduleUri}")
    
            artifact = fetchRequirementResource(myRMConnection, moduleUri, str(mylocalConfigurationUri))
            
            #artifact = fetchRequirementResource(myRMConnection, myUri, str(mylocalConfigurationUri))
            artifactNode = RMArtifactNode(moduleUri) # new Node
            # To the first node, the module itself, add somee meta data
            artifactNode.id = artifact.identifier
            moduleId = artifact.identifier
            artifactNode.isHeading = True
            artifactNode.title = "Module: " + moduleName
            artifactNode.plainPrimaryText = "Module: " + moduleName
            
            artifactNode.orderId = k
            artifactNode.parentOrderId = 0
            artifactNode.baseArtifactUri = baseUri
            #isHeading = b['isHeading']
            moduleInfo.update({"moduleId":moduleId})
            moduleInfo.update({"moduleName":moduleName})
            moduleInfo.update({"moduleUri":moduleUri})
    
        RMArtifactNodes.update({k:artifactNode})
        k = k+1
    
    print(f"Module contains {len(RMArtifactNodes)} artifacts, {len(productEmbeddedImages)} embedded images and {len(productHrefResources)} embedded hrefs/terms")
    logger.info(f"Module contains {len(RMArtifactNodes)} artifacts, {len(productEmbeddedImages)} embedded images and {len(productHrefResources)} embedded hrefs/terms")
    logger.info(f"- out of {len(RMArtifactNodes)} artifacts, {len(productWrappedResources)} are wrapped resources containing images or uploaded files")
    
    moduleInfo.update({"productWrappedResources" : productWrappedResources})
    moduleInfo.update({"productEmbeddedImages" : productEmbeddedImages})
    moduleInfo.update({"productHrefResources" : productHrefResources})
   
    
    numDuplicates = len(structureIndexLookup) - len(baseArtifactList)
    logger.info(f"The module contains duplicates: {numDuplicates}" )
    
    if verbose: 
        print(f"Duplicates: {numDuplicates}" )
    for u, d in artifactDuplicatesLookup.items():
        if d > 1:
            logger.info(f"base artifact {u} has {d} references in module")
            print(f"base artifact {u} has {d} references in module")

    moduleInfo.update({"baseArtifactList":baseArtifactList})

    #########################
    # Second Run - Build tree
    #########################
    nodeList = []
    nodeIndex=[]
    parentBookOrderLevel = 0
    for k, n in RMArtifactNodes.items():
        b = bindings[k]
        #print(80*"-")
        #artifactId = RMArtifactNodes[k].id
        #isHeading = RMArtifactNodes[k].isHeading
        #title = RMArtifactNodes[k].title
        if k==0:
            RMArtifactNodes[k].parent = None
            RMArtifactNodes[k].bookOrderLevel = 0
            #parentBookOrderLevel = 0
            #parentNode=None
            #parentId = RMArtifactNodes[k].id # moduleId
        else:
            pass
            # For next k
            # Note: List is ordered!
        parentNode = RMArtifactNodes[k] # For childs    
        #parentId = RMArtifactNodes[k].id #For next iteration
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

    ending_Time = time.time()
    duration = "Module nodes processing: %.2f seconds" % (ending_Time - starting_time)
    
    print(duration, f"- Number of Items: {len(RMArtifactNodes) -1}")
    logger.info(duration)
    logger.info(f"- Number of artifactTreeNodes: {len(RMArtifactNodes) -1}")

    moduleInfo.update({"artifactTree":RMArtifactNodes})

    #return RMArtifactNodes
    return moduleInfo

def fetchModuleListForConfiguration(myRMConnection, lcTreeMembers):
    
    moduleListForConfiguration = {}
    for t in lcTreeMembers:
        myLocalConfiguration = t['localConfiguration']
        #print(f"Local Configuration: {myLocalConfiguration}")
        #print(t['projectAreaName'], t['projectAreaUri'])
        #myProjectAreaName = t['projectAreaName']
        #print(t['componentName'], t['componentUri'])
        #myComponentName = t['componentName']
        artifactQueryBase = t["artifactQueryBase"]
        #print(artifactQueryBase)
        #print()
        #myRMTool = RMTool(myRMConnection, myProjectAreaName, myComponentName, str(myLocalConfiguration))
        searchType = "Module"
        myQueryString = buildModuleQueryString(artifactQueryBase,searchType)
        moduleList = fetchRMModulesFromOslcArtifactQuery(myRMConnection, myQueryString, str(myLocalConfiguration))
        moduleListForConfiguration.update({str(myLocalConfiguration):moduleList})
    return moduleListForConfiguration

def fetchModulesInProductTree(myRMConnection, contextConfiguationUri, moduleListForConfiguration, logger):
    # from a given RMConnection and a flat moduleList we the content of the modules
    # there may be additional base artifacts (e.g. Terms), not contained here if not a member of a module.
    #

    modulesInProductTree = {}
    RMArtifactNodes = {}
    moduleNames = []

    timestamp1 = time.time()


    totalNumberOfModulesInTree= 0
    logger.info("############# ModuleList ############")
    logger.info(f"Start time : {timestamp1}")
    for lc, ml in moduleListForConfiguration.items():
        totalNumberOfModulesInTree = totalNumberOfModulesInTree + len(ml)
        logger.info(f"LocalConfiguration {str(lc)} contains {len(ml)} modules")
    print(f"Total Number of Module within Tree: {totalNumberOfModulesInTree}")
    logger.info(f"Total Number of Module within Tree: {totalNumberOfModulesInTree}")

    
    for lc, ml in moduleListForConfiguration.items():
    
        modulesProcessed = 0
        for m in ml:
            logger.info("############# Module ############")
            logger.info(f"Type: {type(m)}, Title: {str(m.title)}, moduleUri: {str(m.resourceUri)}")
            moduleArtifacts = {}
            moduleName = str(m.title)
            moduleUri = str(m.resourceUri)
            modulesProcessed = modulesProcessed + 1
            logger.info(80*"-")
            logger.info(f"Processing {modulesProcessed} of {totalNumberOfModulesInTree} modules within ProductTree")
            logger.info(f"Module name: {moduleName} - Uri: {moduleUri}")
            if moduleName in moduleNames:
                print(f"Warning! Duplicate ModuleName Found: {moduleName}")
                logger.info(f"Warning! Duplicate ModuleName Found: {moduleName}")
            moduleNames.append(moduleName)
            #
            m.connect(myRMConnection) # connect module to server
            bindings = m.extractStrutureAsJsonBindings(lc)
            #myRMTool = RMTool(myRMConnection, myProjectAreaName, myComponentName, str(lc))
            
            moduleInfo = generateArtifactNodesFromRMModuleBindings(myRMConnection, contextConfiguationUri, str(lc), m, bindings, logger)
            #moduleInfo = generateArtifactNodesFromRMModuleBindings(myRMConnection, contextConfiguationUri, str(lc), moduleName, bindings, logger)
            RMArtifactNodes = moduleInfo['artifactTree']
            moduleArtifacts.update({'localConfiguration': str(lc)})
            moduleArtifacts.update({'moduleUri': str(m.resourceUri)})
            moduleArtifacts.update({'moduleName': str(m.title)})
            moduleArtifacts.update({'moduleTreeNodes': RMArtifactNodes})
            moduleArtifacts.update({'baseArtifactList': moduleInfo['baseArtifactList']})
            moduleArtifacts.update({'productWrappedResources': moduleInfo['productWrappedResources']})
            moduleArtifacts.update({'productEmbeddedImages': moduleInfo['productEmbeddedImages']})
            moduleArtifacts.update({'productHrefResources': moduleInfo['productHrefResources']})
            modulesInProductTree.update({str(m.resourceUri):moduleArtifacts})
            print(f"Processed: {modulesProcessed} of {totalNumberOfModulesInTree} modules")
            logger.info(f"Processed: {modulesProcessed} of {totalNumberOfModulesInTree} modules")
            logger.info(f"Module has {len(moduleInfo['baseArtifactList'])} base artifacts")
            logger.info(f"Module has {len(moduleInfo['productWrappedResources'])} wrappedResource artifacts")
            logger.info(f"Module has {len(moduleInfo['productHrefResources'])} embedded href/terms within artifacts")
            logger.info(f"Module has {len(moduleInfo['productEmbeddedImages'])} embedded images within artifacts")
    
    timestamp2 = time.time()
    logger.info(f"End time : {timestamp2}")
    duration = "All modules processing: %.2f seconds" % (timestamp2 - timestamp1)
    print(duration)
    logger.info(duration)
    return modulesInProductTree

def fetchFolderDetails(myRMConnection, folderUri, contextConfiguationUri):
    lookupNavFolders = {}
    # Get component configurations
    if (contextConfiguationUri != None):
        #RMConnection.setConfigurationContextHeader(contextConfiguationUri)

        headers_oslc_2_0 = {'Accept': 'application/xml',
                    'OSLC-Core-Version': '2.0',
                    'Content-Type': 'application/xml; charset=utf-8',
                    'Configuration-Context': str(contextConfiguationUri)
                }
        response = myRMConnection.session.get(folderUri,
                                              allow_redirects=True,
                                              headers=headers_oslc_2_0,
                                              verify=False,
                                              cookies=myRMConnection.session.cookies,
                                              timeout=(3,30))

        myCurrentFolder = RMFolder(str(folderUri))
        g = rdflib.Graph()
        g.parse(data=response.text,format='application/rdf+xml')
        for folder, p, o in g.triples((None,  None, NAV.folder)):
            myCurrentFolder.title = str(g.value(URIRef(folder),DCTERMS.title))
            myCurrentFolder.subFolderQuery = str(g.value(URIRef(folder),NAV.subfolders))
            myCurrentFolder.description = str(g.value(URIRef(folder),DCTERMS.description))
            myCurrentFolder.serviceProvider = str(g.value(URIRef(folder),OSLC.serviceProvider))
            print(f"{folder} {myCurrentFolder.title} {myCurrentFolder.subFolderQuery}")
    else:
        pass
        # Error, no context is set
    return myCurrentFolder

def importSatisfactionLinksFromFile(filename):
    satisfactionLinks = []
    allReportResourcesLookup = {}
    allReportModulesLookup = {}
    allReportComponentsLookup = {}
    satisfactionLinkLookup = {}
    
    importFile = pd.ExcelFile(filename)
    current_directory = os.getcwd()
    # Check if the file exists
    file_path = current_directory + "/" + filename
    logger.info(f"Importing Satisfaction links from: {filename}")
    if os.path.exists(file_path):
        #print(f"The file exists: {file_path}")
        SatisfactionLinks = pd.read_excel(importFile, sheet_name="QueryResults", usecols = [0,1,2,3,4,5,6,7,8,9,10,11,12,13], na_values=[""])
    else:
       logger.error(f"The import file does not exist; {file_path}")
    
    
    expectedColumnNames = ['sourceProjectArea', 'moduleId', 'moduleTitle', 'moduleUri',
       'moduleType', 'componentName', 'sourceRequirementId',
       'sourceRequirementTitle', 'sourceRequirementType',
       'sourceRequirementUri', 'targetRequirementId', 'targetRequirementTitle',
       'targetRequirementType', 'targetRequirementUri']

    #print(SatisfactionLinks.columns.tolist())
    rowNamesFromExcel = SatisfactionLinks.columns.tolist()
    if rowNamesFromExcel == expectedColumnNames:
        logger.info(f"Got expected column names: {rowNamesFromExcel}")
        
        for index, row in SatisfactionLinks.iterrows(): 
            sourceProjectAreaName = str(row['sourceProjectArea'])
            sourceModuleId = str(row['moduleId'])
            sourceModuleTitle = str(row['moduleTitle'])
            sourceModuleType = str(row['moduleType'])
            sourceModuleUri = str(row['moduleUri'])
            sourceComponentName = str(row['componentName'])
            #
            targetProjectAreaName = str(row['sourceProjectArea'])
            targetModuleId = str(row['moduleId'])
            targetModuleTitle = str(row['moduleTitle'])
            targetModuleType = str(row['moduleType'])
            targetModuleUri = str(row['moduleUri'])
            targetComponentName = str(row['componentName'])
            #
            sourceId = str(row['sourceRequirementId'])
            sourceTitle = str(row['sourceRequirementTitle'])
            sourceType = str(row['sourceRequirementType'])
            sourceUri = str(row['sourceRequirementUri'])
            
            #targetId = str(row['targetRequirementId'].split(".")[0]) # NA fix
            targetId = str(row['targetRequirementId']) 
            targetTitle = str(row['targetRequirementTitle'])
            targetType = str(row['targetRequirementType'])
            targetUri = str(row['targetRequirementUri'])
        
            if sourceUri is None:
                logger.error("Source Uri Not found")
            else:
                allReportResourcesLookup.update({sourceUri:sourceId})
                
            if sourceModuleUri is None:
                pass
                logger.error("source Module Uri not found")
            else:
                allReportModulesLookup.update({sourceModuleUri:sourceModuleTitle})
        
            if sourceModuleUri is None:
                pass
                logger.error("source Component not found")
            else:
                allReportComponentsLookup.update({sourceComponentName:sourceProjectAreaName})
        
        
            myNewSatisfactionLink = RMBookArtifactLink(sourceProjectAreaName,
                                                        sourceModuleUri,
                                                        sourceModuleTitle,
                                                        sourceModuleType,
                                                        sourceComponentName,
                                                        sourceId,
                                                        sourceUri,
                                                        sourceType,
                                                        sourceTitle,
                                                        targetId,
                                                        targetUri,
                                                        targetType,
                                                        targetTitle,
                                                        sourceProjectAreaName,
                                                        targetProjectAreaName,
                                                        sourceComponentName,
                                                        targetComponentName)
            satisfactionLinks.append(myNewSatisfactionLink)

            
            #for sl in satisfactionLinks[:50]:
            for sl in satisfactionLinks:
                #print(sl)
                myLink = (sl.sourceId, sl.targetId)
                #print(myLink)
                satisfactionLinkLookup.update({myLink:sl})
        logger.info(f"SatisfactionLinks found: {len(satisfactionLinkLookup)}")
    else:
        logger.error(f"Expected column names: {expectedColumnNames}, but read from file: {rowNamesFromExcel}")

    return satisfactionLinkLookup
    

class RMArtifactNode(NodeMixin):
    def __init__(self,resourceUri,orderID=-1,parent=None,children=None):
        #super(NodeMixin,self).__init__()
        self.componentUri = resourceUri
        self.resourceUri = resourceUri
        self.projectAreaUri = None
        self.baseArtifactUri = None
        self.orderId = int(orderID)
        self.parentOrderId = None
        self.typeName = None
        #self.name = str(name) + "_" + str(orderID)
        if parent:
            self.parent = parent
        if children:
            self.children = children
        
        self.parentUri = None
        self.title = None
        self.id = None
        #self.childrenList = []
        #self.bookOrderList = []
        self.isHeading = False
        self.isRoot=False
        self.isModule=False
        self.format=False
        self.primaryText=None
        self.plainPrimaryText=None
        self.content = None
        self.contentMD = None
        self.isLeaf=False
        self.bookOrderLevel = None
        self.modified = None
        self.links = None
        self.isWrappedResource = False
        self.wrappedResource = None
        self.mdWrappedResource = None
        self.mdEmbeddedImages = []
        self.mdEmbeddedHrefs = []
        self.mdOutgoingSatisfactionLinks = []


class RMBookArtifactLink():
    def __init__(self,
                 projectAreaName=None,
                 moduleUri=None,
                 moduleTitle=None,
                 moduleType=None,
                 componentName=None,
                 sourceId=None,
                 sourceUri=None,
                 sourceType=None,
                 sourceTitle=None,
                 targetId=None,
                 targetUri=None,
                 targetType=None,
                 targetTitle=None,
                 sourceProjectAreaName=None,
                 targetProjectAreaName=None,
                 sourceComponentName=None,
                 targetComponentName=None):
        self.moduleUri=moduleUri,
        self.moduleTitle=moduleTitle,
        self.moduleType=moduleType,
        self.componentName=componentName,
        self.sourceComponentName=componentName,
        self.targetComponentName=componentName,
        self.sourceComponentName=componentName,
        self.targetComponentName=componentName,
        self.projectAreaName=projectAreaName,
        self.sourceProjectAreaName=projectAreaName,
        self.targetProjectAreaName=projectAreaName,
        #self.sourceComponentName=projectAreaName,
        #self.targetComponentName=projectAreaName,
        self.LinkType= "Satisfaction Link"
        self.outgoingLabel= "satisfies"
        self.sourceId = sourceId
        self.sourceUri = sourceUri
        self.targetId = targetId
        self.targetUri = targetUri
        #optional
        self.sourceType = sourceType
        self.targetType = targetType
        self.sourceTitle = sourceTitle
        self.targetTitle = targetTitle
        self.sourceProjectAreaName = sourceProjectAreaName
        self.targetProjectAreaName = targetProjectAreaName
        self.sourceComponentName = sourceComponentName
        self.targetComponentName = targetComponentName




    
    