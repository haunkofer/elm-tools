from elm_tools._GCMProjectArea import GCMProjectArea
from elm_tools._GCMComponent import GCMComponent
from elm_tools._GCMConfiguration import GCMConfiguration
from elm_tools._ProductItem import VDMStructure
from elm_tools._ProductItem import VDMStructureMemberNode


import requests
import json
import urllib3
from urllib.parse import urlparse
from requests.compat import urljoin
#import logging

import rdflib
from rdflib import Graph
from rdflib import Literal
from rdflib import RDF
from rdflib import RDFS
from rdflib import URIRef
from rdflib import BNode
from rdflib.namespace import FOAF, XSD, DC, DCTERMS, OWL, RDF, RDFS, TIME, XMLNS, XSD, PROV

import datetime
import time

import xml.etree.ElementTree as et
from lxml import etree

from io import StringIO, BytesIO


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

file_handler = logging.FileHandler('GCMConnection.log')
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)

logger.addHandler(file_handler)
#logger.addHandler(stdout_handler)


#logger.warning('This is a warning message')
#logger.info('This info message')
#logger.debug('This debug message')


# Define Namespaces
OSLC = rdflib.Namespace('http://open-services.net/ns/core#')
OSLC_ACC = rdflib.Namespace('http://open-services.net/ns/acc#')
ACP = rdflib.Namespace('http://jazz.net/ns/acp#')
#ACC = rdflib.Namespace('http://open-services.net/ns/acc#')
#CONFIG_EXT = rdflib.Namespace('http://jazz.net/ns/config_ext#')
OSLC_CONFIG = rdflib.Namespace('http://open-services.net/ns/config#')
OSLC_CONFIG_EXT = rdflib.Namespace('http://open-services.net/ns/config_ext#')
PROCESS = rdflib.Namespace('http://jazz.net/ns/process#')
OSLC_AUTO = rdflib.Namespace('http://open-services.net/ns/auto#')
OSLC_DISC = rdflib.Namespace('http://open-services.net/xmlns/discovery/1.0/')
DCTERMS = rdflib.Namespace('http://purl.org/dc/terms/')
RDF = rdflib.Namespace('http://www.w3.org/1999/02/22-rdf-syntax-ns#')
RDFS = rdflib.Namespace('http://www.w3.org/2000/01/rdf-schema#')
#
GC_PART =  rdflib.Namespace('https://rb-alm-02-t3.de.bosch.com/gc/part/')
#PROV = rdflib.Namespace('http://www.w3.org/ns/prov#')
LDP = rdflib.Namespace('http://www.w3.org/ns/ldp#')
PROCESS = rdflib.Namespace('http://jazz.net/ns/process#')
OSLC_AUTO = rdflib.Namespace('http://open-services.net/ns/auto#')






def normalizePvName(pvName):
    #logging.debug(pvName,type(pvName))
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

    # tbd complete whitespae replacement from title
    # as long as there is no valid pvName in GCM

    return pvName




class GCMConnection:
    def __init__(self, hostUri, uid, pw):
        self.uid = uid
        self.pw = pw
        self.hostUri = hostUri # e.g. "https://rb-alm-12-d.de.bosch.com"
        self.connected = False
        self.myCookies = []
        self.GCMProjectAreas = {}
        self.gcmhost = self.hostUri + '/gc'; #/ROOTSERVICES

        #added 6.9.2024
        self.GCMProjectAreaLookupbyName = {}
        self.GCMProjectAreaNames = []

        self.ltpaToken = None
        
        #GC_CONTEXT_ROOT = self.SERVER + '/gc'
        #GC_ROOTSERVICES = GC_CONTEXT_ROOT + '/rootservices'
        #GC_WHOAMI = GC_CONTEXT_ROOT + '/whoami'
        #myGCMProjectArea = GCMProjectArea()
        #self.connectedProjectArea = myGCMProjectArea
        #
        #resource_uri = server +'/gc';
        self.rootservices_uri = self.hostUri + '/gc/rootservices'
        self.serviceprovider_catalog_uri = self.hostUri +'/gc/oslc-config/catalog'
        
        #JTSCookieURL = SERVER+'/ccm/authenticated/identity'
        JTSAuthURL = self.hostUri + '/ccm/j_security_check'
        self.whoamiUri = self.hostUri + "/gc/whoami"
        #RootServices = SERVER+'/ccm/rootservices'
        #
        urllib3.disable_warnings()
        self.session = requests.Session()
        self.session.headers.update({'Accept':'application/rdf+xml'})
        self.session.auth = (self.uid,self.pw)
        res = self.session.get(self.rootservices_uri,allow_redirects=True, verify=False, cookies=self.session.cookies, timeout=3.0)
        self.myCookies = self.session.cookies
        if (res.status_code == 200):
            self.connected= True
            print ("Connection Status:" , self.connected)
            self.res = self.session.get(self.serviceprovider_catalog_uri,allow_redirects=True,data={'j_username':self.uid,'j_password':self.pw}, verify=False, cookies=self.session.cookies)
            print("Getting service providers...",self.res.status_code)
            
        else:
            print("Not Connected")

    def close():
        self.ltpaToken = None
        self.uid = None
        self.pw = None
        #self.hostUri = hostUri # e.g. "https://rb-alm-12-d.de.bosch.com"
        self.connected = False
        self.myCookies = []
        #self.GCMProjectAreas = {}
        #self.gcmhost = self.hostUri + '/gc'; #/ROOTSERVICES
        
            
    def fetchServiceProviders(self):
        if self.connected:
            logger.info("ServiceProviderCatalog: ")
            logger.info(self.serviceprovider_catalog_uri)
            self.res = self.session.get(self.serviceprovider_catalog_uri,allow_redirects=True,data={'j_username':self.uid,'j_password':self.pw}, verify=False, cookies=self.session.cookies)
            print(self.res.status_code)
            root = etree.fromstring(self.res.content)
            serviceProviderUris = []
            #serviceProviderNames = []
            #print(serviceProviders)
            print(root)
            for el in root.findall(".//{http://open-services.net/ns/core#}serviceProvider"):
                if el.tag == '{http://open-services.net/ns/core#}serviceProvider':
                    serviceProviderUri = el.get('{http://www.w3.org/1999/02/22-rdf-syntax-ns#}resource')
                    print(len(serviceProviderUri),serviceProviderUri)
                    if len(serviceProviderUri) > 69:
                        #print(len(res_uri),res_uri)
                        serviceProviderUris.append(serviceProviderUri)
                        myGCMProjectArea = GCMProjectArea(serviceProviderUri)
                        c = urlparse(serviceProviderUri)
                        print(c)
                        splittedPath = c.path.split('/')
                        print(splittedPath)
                        projectAreaId = splittedPath[4]
                        GCMcomponentCreationFactoryUri = self.hostUri +  "/gc/component?x-gc-project-id=" + projectAreaId
                        myGCMProjectArea.projectAreaId = projectAreaId
                        myGCMProjectArea.GCMcomponentCreationFactoryUri = GCMcomponentCreationFactoryUri
                        self.GCMProjectAreas.update({serviceProviderUri : myGCMProjectArea})   
            for serviceProviderUri in serviceProviderUris:
                #print('------------------')
                logger.info(serviceProviderUri)
                myGCMProjectArea = self.GCMProjectAreas.get(serviceProviderUri)
                res = self.session.get(serviceProviderUri, allow_redirects=True, verify=False, cookies=self.session.cookies)
                #print(res.status_code)
                root = etree.fromstring(res.content)
                # Title, there should be only one
                for el in root.findall(".//{http://open-services.net/ns/core#}ServiceProvider/{http://purl.org/dc/terms/}title"):
                    projectAreaName = str(el.text)
                    #print(projectAreaName)
                    myGCMProjectArea.name = projectAreaName
                    self.GCMProjectAreas.update({serviceProviderUri : myGCMProjectArea})
                    self.GCMProjectAreaNames.append(myGCMProjectArea.name)

                # projectArea
                #for el in root.findall(".//{http://open-services.net/ns/core#}ServiceProvider/{http://open-services.net/ns/core#}details"):
                    #if len(el.attrib.values()) == 1:
                        #for projectProcessArea in el.attrib.values():
                            #print(projectArea)
                        #print(el.attrib.values())
            
    def connectGCMProjectArea(self, projectAreaName):
        # tbd ProjectAreas should be fetched from rootservices
        if self.connected:
            serviceProviders = self.GCMProjectAreas
            for sp in serviceProviders.keys():
                myGCMProjectArea = self.GCMProjectAreas.get(sp)
                myProjectAreaName = myGCMProjectArea.name
                if (projectAreaName == myProjectAreaName):
                    myProjectAreaId = myGCMProjectArea.projectAreaId
                    print("Found: ", myGCMProjectArea.name)
                    self.name = str(myProjectAreaName) # e.g. "BEG OX-004558 Modularer Feature Baukasten (GC)
                    self.projectAreaId = myProjectAreaId # e.g. "_rYgwYKPmEemBOr27eOttwg"
                    self.GCMcomponentCreationFactoryUri = self.hostUri +  "/gc/component?x-gc-project-id=" + self.projectAreaId
            for c in self.session.cookies:
                jsessionid = self.session.cookies['JSESSIONID']
                print(c.name,c.value)
                if c.name == "JSESSIONID":
                    #print(f"JSESSIONID: {c.value}")
                    #self.RMConnection.session.jsessionid=c.value
                    pass
                if c.name == 'LtpaToken2':
                    myToken = c.value
                
            print("JSESSIONID: ",jsessionid)    
            print(self.projectAreaId)
            print(self.GCMcomponentCreationFactoryUri)
            
            self.session.headers.update({'x-gc-project-id': self.projectAreaId})
        else:
            print("Not connected")
            return("Error connection projectArea")
        
    def close(self):
        self.session.close()
        self.connected = False
        
    def whoami(self):
        if self.connected:
            print(self.whoamiUri)
            self.res = self.session.get(self.whoamiUri,allow_redirects=True, verify=False, cookies=self.session.cookies, timeout=3.0)
            print(self.res.status_code,self.res.text)
            return(self.res.text)
        else:
            print("Not connected")
            return("Error getting current user")
            
    def printCookies(self):
        if self.connected:
            #print(self.session.cookies)
            for c in self.session.cookies:
                print(c)
        else:
            print("No cookies to print")
        
    def printHeaders(self):
        if self.connected:
            #print(self.session.cookies)
            for h in self.session.headers:
                print(h,self.session.headers[h])
        else:
            print("No headers to print")
    
    def talkRDF(self):
        if self.connected:
            self.session.headers.update({'Content-Type': 'rdf/xml'})
            self.session.headers.update({'Accept':'application/rdf+xml'})
            self.session.headers.update({'OSLC-Core-Version':'2.0'})
            self.session.headers.update({'Authorization':'Basic'})
            self.session.headers.update({'X-com-ibm-team-repository-web-auth-msg':'authrequired'})
        else:
            print("Not connected")
            
    def talkJSON(self):
        if self.connected:
            self.session.headers.update({'Content-Type': 'application/json;charset=UTF-8'})
            self.session.headers.update({'Accept':'application/json;charset=UTF-8'})
            self.session.headers.update({'OSLC-Core-Version':'2.0'})
        else:
            print("Not connected")
            
    def talkTurtle(self):
        if self.connected:
            self.session.headers.update({'Content-Type': 'text/turtle'})
            self.session.headers.update({'Accept': 'text/turtle'})
            self.session.headers.update({'OSLC-Core-Version':'2.0'})
        else:
            print("Not connected")
            
    def printResponseText(self):
        if self.connected:
            print(self.res.text)
            
    def checkSkewForContributions(self,dictConfigurationLookUp):
        #print(type(myVirtualComponents))
        myVirtualComponents = dictConfigurationLookUp.values()
        #print("Number of Imported Configurations",len(myVirtualComponents))
        componentWorkingList = []
        configurationWorkingList = []
        orderedList = []
        #duplicateCounter = []
        
        # Init

        componentCounter = 0
        configurationCounter = 0
        dupComponentCount = {}
        dupConfigurationCount = {}
        orderId = 0
        for item in myVirtualComponents:
            componentUri = ""
            if (item.domainType == "GCM"):
                if (len(item.GCMComponent) > 0):
                    componentUri = str(item.GCMComponent[0].uri)
                else:
                    logger.warning("No GCMComponent for virtualComponent %s found", str(item.orderId))
            if (item.domainType in ["RM","AM","QM","CCM"]):
                if (len(item.LCComponent) > 0):
                    componentUri = str(item.LCComponent[0].uri)
                else:
                    logger.warning("No LCComponent for virtualComponent %s found", str(item.orderId)) 
            if (len(item.GCMConfiguration) > 0):
                configurationUri = item.GCMConfiguration[0].uri
            else:
                logger.warning("No GCMConfiguration for virtualComponent %s found", str(item.orderId))
                configurationUri = ""
            
            if (componentUri != ""):
                componentWorkingList.append(componentUri)
                if (configurationUri != ""):
                    configurationWorkingList.append(configurationUri)
                    orderedList.append([componentUri,configurationUri])
        
        componentWorkingList.sort()
        #duplicateComponent = False
        prevElement = ""
        componentCounter = 1
        for cpItem in componentWorkingList:
            if (cpItem != ""):
                if (cpItem == prevElement):
                    componentCounter = componentCounter + 1
                    logger.warning("Warning, duplicate Component %s found: ", str(prevElement))
                    if (prevElement != ""):
                        componentCounter = int(dupComponentCount.get(prevElement))
                        componentCounter = componentCounter + 1
                        dupComponentCount.update({prevElement : componentCounter})
                else:
                    componentCounter = 1
            dupComponentCount.update({cpItem : componentCounter })
            prevElement = cpItem
            
        
        configurationWorkingList.sort()
        orderId = 0
        #duplicateConfiguration = False
        prevElement = ""
        configurationCounter = 1
        for cfItem in configurationWorkingList:
            if (cfItem != ""):
                if (cfItem == prevElement):
                    configurationCounter = configurationCounter + 1
                    logger.warning("Warning, duplicate Configuration %s found: ", str(prevElement))
                    configurationCounter = int(dupConfigurationCount.get(prevElement))                
                    dupConfigurationCount.update({prevElement : configurationCounter})
                else:
                    configurationCounter = 1
            dupConfigurationCount.update({cfItem : configurationCounter })
            prevElement = cfItem
            
            
        for uri in dictConfigurationLookUp.keys():
            vc = dictConfigurationLookUp.get(uri)
            configurationUri = str(uri)
            orderId = str(vc.orderId)
            componentCounter = 0
            configurationCounter = 0
            componentUid = ""
            componentUri = ""
                
            logger.info("------")
            logger.info("Domain: %s %s %s", str(vc.domainType),configurationUri, orderId)
            if (len(vc.GCMComponent) > 0):
                componentUid = str(vc.GCMComponent[0].Id) # GC Component
                if (componentUid == ""):
                    componentUid = str(vc.GCMComponent[0].identifier) # LC Comonent
                componentUri = str(vc.GCMComponent[0].uri)
                componentCounter = dupComponentCount.get(componentUri)
            if (len(vc.GCMConfiguration) > 0):
                configurationUri = vc.GCMConfiguration[0].uri
                configurationCounter = dupConfigurationCount.get(configurationUri)
                
           
            # print("------")
            # print("Domain: " + str(vc.domainType))
            # print(orderId,componentCounter, componentUid, componentUri, configurationUri,str(configurationCounter),sep='\t')
            # k = 0
            # for o in orderedList:
            #     k = k + 1
            #     if (o[0] == componentUri):
            #         print("orderId: " ,k,o[0],o[1])
    
        return dictConfigurationLookUp
                
            
            
        
    def getFLGCMContributions(self,rootConfigurationListUri):
        if self.connected:
            #logger.info("Connected...")
            #logger.info(rootConfigurationListUri)
            
            self.res = self.session.get(rootConfigurationListUri,allow_redirects=True, verify=False, cookies=self.session.cookies)
            if (self.res.status_code == 200):
                self.res.status_code = 0 # reset needed?
                data = self.res.json()
                #print(type(data))
                #print(data['configurations'])
                myFLConfigurations = data['configurations']
                
                #print(type(myConfigurations))
                #print(myConfigurations)
                #myFlatComponentList = []
                #myFlatConfigurationList = []
                #myWorkingList = []
                #dictProxyComponents = {}
                dictConfigurationLookUpById = {}
                virtualComponentLookUpByUri = {}
                #dictParentIdLookup = {}
                #dictDupComponentsLookup={}
                #listDupComponents = []
                itemCount = 0
                ProxyCompParentLookup = {}
                ParentLookup = {}
                ParentLookup.update({1:0}) # Init root element
                ProxyCompParentLookup.update({1:"0"}) # Init root element # was {1:"root"}
                print("First Initial Run:")
                logger.info("First Initial Run: Build Initial (flat) virtualComponent structure")
                for item in myFLConfigurations:
                    newFLContribution = GCMFLContributionMember()
                    itemCount = itemCount +1
                    newFLContribution.orderId = itemCount # orderId starts with 1,..
                    c = urlparse(item['componentUri'])
                    newFLContribution.domainType = 'Unknown'
                    splittedPath = c.path.split('/')
                    domainType = splittedPath[1]
                    if (domainType == 'gc'):
                        newFLContribution.domainType = 'GCM'
                    if (domainType == 'rm'):
                        newFLContribution.domainType = 'RM'
                    if (domainType == 'qm'):
                        newFLContribution.domainType = 'QM'
                    if (domainType == 'am'):
                        newFLContribution.domainType = 'AM'
                    if (domainType == 'dm'):
                        newFLContribution.domainType = 'DM'
                    if (domainType == 'ccm'):
                        newFLContribution.domainType = 'CCM'
                        
                    logger.info("------")
                    logger.info("Domain: " + str(newFLContribution.domainType))

                    #print("------")
                    #print("Domain: " + str(newFLContribution.domainType))                    # tbd: ccm and others still missing!
                    
                    newFLContribution.productItemComponentId = splittedPath[len(splittedPath)-1] # last member in path is uid
                    newFLContribution.productItemComponentUri = item['componentUri']
                    myComponentUri = newFLContribution.productItemComponentUri
                    myConfigurationUri = item['configurationUri']
                    newFLContribution.productItemConfigurationUri = myConfigurationUri
                    #myFlatComponentList.append(myComponentUri)
                    #myFlatConfigurationList.append(myConfigurationUri)
                    dictConfigurationLookUpById.update({int(newFLContribution.orderId) : newFLContribution})
                    virtualComponentLookUpByUri.update({str(myConfigurationUri): newFLContribution })
                    #print(len(dictConfigurationLookUpById))
                    #print(len(virtualComponentLookUpByUri))
                
                print("Second Run: Populate virtualComponents", len(dictConfigurationLookUpById.keys()))
                for orderId in dictConfigurationLookUpById.keys():
                    vc = dictConfigurationLookUpById.get(orderId)
                    myComponentUri = vc.productItemComponentUri
                    myGCMComponent = self.fetchGCMComponentFromUri(myComponentUri)
                    myGCMComponent.setNormalizedPvName()
                    myPvName = myGCMComponent.pvName
                    vc.productItemPvName = normalizePvName(myPvName)
                    vc.productItemComponentName = myGCMComponent.title
                    #myPvName = str(myGCMComponent.title)      
                    #vc.componentPvUniqueName = normalizePvName(myGCMComponent.pvName)
                    vc.GCMComponent.append(myGCMComponent)
                    #only GCM Components may have contributions, local or global)
                    if (vc.domainType == 'GCM'):
                        vc.isGlobalConfiguration = True
                    else:
                        vc.isGlobalConfiguration = False
                    
                    # GCM Configurations, currently only one Configuration, but should have all released ones
                    myConfigurationUri = vc.productItemConfigurationUri
                    mySelectedGCMConfiguration = self.fetchGCMConfigurationFromUri(myConfigurationUri)
                    vc.GCMConfiguration.append(mySelectedGCMConfiguration)
                    
                    
                    
                    if (orderId == 0): # root element
                        vc.treeDepth = 0
                        vc.contributionListParentMemberId = 0 # only for root element
                    else:
                        vc.contributionListParentMemberId = 0 # Init, but must be adopted in second run
                        vc.treeDepth = 1
                    #itemCount = itemCount + 1
                    
                    dictConfigurationLookUpById.update({orderId : vc})
                    logger.info("------- %s ----------", str(orderId))
                    #print("------- %s ----------", str(orderId))
                
                # #Skew Check
                logger.info("SkewCheck: ")
                print("SkewCheck: ")
                dictConfigurationLookUpById = self.checkSkewForContributions(dictConfigurationLookUpById)
                #print(len(dictConfigurationLookUpById))
                
                # update contributionListParentMemberId
                print("Second Run: ", len(virtualComponentLookUpByUri.keys()))
                """
                for each item in dictionary, get the vc.configuration parts ans store the items orderID and uri as the partParentOrderId and partParentUri
                    for each part in parts, get the part vc and update its parentOrderI and parent Uri
                """
                myOrderIds = dictConfigurationLookUpById.keys()
                #k = 0
                for orderId in myOrderIds:
                    #k = k+1
                    logger.info("VirtualComponent: %s", str(orderId))
                    print("VirtualComponent: %s", str(orderId))
                    vc = dictConfigurationLookUpById.get(orderId)
                    #print("- ",vc.orderId)
                    #print("- ",vc.productItemComponentId)
                    
                    # Only update untouched meber vcs
                    #if (vc.contributionListParentMemberId == 0):
                    newPartsParentComponentID = vc.productItemComponentId
                    newPartsParentId = int(vc.orderId)
                    newPartsParentTreeDepth = vc.treeDepth
                    # Only GlobalConfigurations can have child configurations, no RTC component hierarchy allowed
                    if (vc.isGlobalConfiguration):
                        
                        logging.info("-- FLMember isGlobal Configuration")
                        #print("-- FLMember isGlobal Configuration")
                        #print("-- newParentID: ",newPartsParentId, newPartsParentComponentID)
                        thisVcConfigurationUri = vc.productItemConfigurationUri # vc.GCMConfiguration[0].uri
                        thisVcGCMConfiguration = self.fetchGCMConfigurationFromUri(thisVcConfigurationUri)
                        if (len(thisVcGCMConfiguration.partContributions) > 0):
                            #print("---- have child Parts: ", len(thisVcGCMConfiguration.partContributions))
                            for partUri in thisVcGCMConfiguration.partContributions:
                                #print("----- Part ConfigurationUri: ", partUri.toPython(), newPartsParentId)
                                logging.info("----- Part ConfigurationUri: %s  %s", str(partUri.toPython()), str(newPartsParentId))
                                partKey = partUri.toPython()
                                #print(type(partKey))
                                # part must be member of dictConfigurationLookUp
                                partFLContribution = virtualComponentLookUpByUri.get(partKey)
                                #print("      Updating member: ", partFLContribution.productItemComponentUri)
                                #print("      This Id", partFLContribution.orderId)
                                #print("      New ParentID", vc.orderId)
                                newPartParentOrderId = vc.orderId
                                thisPartId = partFLContribution.orderId
                                ParentLookup.update({thisPartId:newPartParentOrderId})
                                ProxyCompParentLookup.update({thisPartId:str(newPartsParentComponentID)})
                                if (type(partFLContribution) == "<class '__main__.GCMFLContributionMember'>"):
                                    partFLContribution.contributionListParentMemberId = newPartsParentId
                                    #print("      New TreeDepth",newPartTreeDepth)
                                    newTreeDepth = newPartsParentTreeDepth + 1
                                    partFLContribution.treeDepth = newTreeDepth
                                    partFLContribution.parentProxyComponentId = newPartsParentComponentID
                                    #partComponentId = partFLContribution.productItemComponentId
                                    
                                    dictConfigurationLookUpById.update({thisPartId:partFLContribution})
                                else:
                                    #print(type(partFLContribution))
                                    #print(partFLContribution)
                                    logging.info("skiping: %s",str(partUri))
                    else: # local configuration
                        #print("-- FLMember is Local Configuration - Skip")
                        logging.info("-- FLMember is Local Configuration - Skip")
                            
                for orderId in dictConfigurationLookUpById.keys():
                    vc = dictConfigurationLookUpById.get(orderId)
                    myParentComponentId = ProxyCompParentLookup.get(orderId)
                    myParentId = ParentLookup.get(orderId)
                    #myParentTreeDepth = ParentLookup.get(orderId)

                    #print("Debug: parentID, key ",myParentId,key)
                    #item.contributionListParentMemberId = int(myParentId)
                    vc.contributionListParentMemberId = myParentId
                    vc.parentProxyComponentId = str(myParentComponentId)
                    dictConfigurationLookUpById.update({orderId : vc})
                    
                for item in dictConfigurationLookUpById.values():
                    #print("id: ",item.orderId, item.contributionListParentMemberId,item.productItemComponentId,item.parentProxyComponentId, item.productItemConfigurationUri)
                    logging.info("VC %s",str(item.orderId))
                #print("+++++ ProxyCompParentLookup: ", len(ProxyCompParentLookup))
                #for x,y in ProxyCompParentLookup.items():
                #    print(x,y)
                #for k in ProxyCompParentLookup.keys():
                #    print(k)
                #for v in ProxyCompParentLookup.values():
                #    print(v)
            
                myFlatContributionList = dictConfigurationLookUpById.values()
                #for i in range(len(myFlatContributionList)):
                #    myParentId = ProxyCompParentLookup.get(i)
                #    myFlatContributionList[i].contributionListParentMemberId = myParentId
                #for item in myFlatContributionList:
                #    print(item.orderId, item.contributionListParentMemberId)
                #return myFlatContributionList
                
                if (len(myFLConfigurations) == len(myFlatContributionList)):
                    print("Imported Elements: ", len(myFLConfigurations))
                    print("Dictionary Elements: ", len(myFlatContributionList))
                    print("Difference(should be 0): ",len(myFLConfigurations) - len(myFlatContributionList))
                
                return dictConfigurationLookUpById
                
            else:
                print("Error getting configurationList: ",self.res.status_code)
        else:
            print("Not Connected")
        
    def fetchGCMComponentConfigurationsFromUri(self,componentConfigurationsUri):
        if self.connected:
            #print("Connected...")
            #print("Fetching Configurations of GCM Component: " ,componentConfigurationsUri)
            self.res = self.session.get(componentConfigurationsUri,allow_redirects=True, verify=False, cookies=self.session.cookies)
            if (self.res.status_code == 200):
                componentStreamConfigurations = []
                componentBaselineConfigurations = []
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
                    myGCMConfiguration = self.fetchGCMConfigurationFromUri(s)
                    if (myGCMConfiguration.mutable == True): # Stream
                        componentStreamConfigurations.append(myGCMConfiguration)
                    if (myGCMConfiguration.mutable == False): # Baseline
                        componentBaselineConfigurations.append(myGCMConfiguration)
                        
                return componentStreamConfigurations
                
            else:
                print("Error getting component configurations: ",self.res.status_code)
        else:
            print("Not Connected")
            
    def fetchGCMComponentFromUri(self,componentUri):
        if self.connected:
            #logger.info("Connected...")
            #logger.info("Fetching GCM Component: " ,componentUri)
            self.res = self.session.get(componentUri,allow_redirects=True, verify=False, cookies=self.session.cookies)
            #print(self.res.text) # Debug 
            if (self.res.status_code == 200):
                #data = self.res.json()
                #print(type(data))
                myComponent = GCMComponent()
                myComponent.uri = str(componentUri)
                #print(self.res.text) # Debug'
                c = urlparse(componentUri)
                splittedPath = c.path.split('/')
                #print(splittedPath[1])
                myComponent.domain = 'Unknown'
                domain = str(splittedPath[1])
                if (domain == 'gc'):
                    myComponent.domain = "GCM"
                if (domain == 'rm'):
                    myComponent.domain = 'RM'
                if (domain == 'qm'):
                    myComponent.domain = 'QM'
                if (domain == 'am'):
                    myComponent.domain = 'AM'
                if (domain == 'dm'):
                    myComponent.domain = 'DM'
                if (domain == 'ccm'):
                    myComponent.domain = 'CCM'
                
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
                myComponent.rawGraph = rawGraph
                myComponent.Id = rawGraph.value(URIRef(componentUri),OSLC.shortId)
                #myComponent.Id = rawGraph.value(URIRef(componentUri),OSLC.shortId).toPython()
                myComponent.identifier = rawGraph.value(URIRef(componentUri),DCTERMS.identifier)
                myComponent.title = rawGraph.value(URIRef(componentUri),DCTERMS.title)
                myComponent.type = rawGraph.value(URIRef(componentUri),RDF.type)
                myComponent.configurations = rawGraph.value(URIRef(componentUri),OSLC_CONFIG.configurations)
                myComponent.serviceProvider = rawGraph.value(URIRef(componentUri),OSLC.serviceProvider)
                myComponent.projectAreaUri = rawGraph.value(URIRef(componentUri),PROCESS.projectArea)
                myComponent.description = rawGraph.value(URIRef(componentUri),DCTERMS.description)
                myComponent.modified = rawGraph.value(URIRef(componentUri),DCTERMS.modified)
                myComponent.creator = rawGraph.value(URIRef(componentUri),DCTERMS.creator)
                myComponent.created = rawGraph.value(URIRef(componentUri),DCTERMS.created)
                myComponent.accessContext = rawGraph.value(URIRef(componentUri),OSLC_ACC.accessContext)
                # get GCM configuration tags
                for s, p, o in g.triples((None,  DCTERMS.subject, None)):
                    #print(f"{s} is a {o}")
                    myComponent.tags.append(o)
                
                normalizedName = myComponent.setNormalizedPvName()
                #print("component pvName: ",myComponent.pvName)
                myComponentConfigurationsUri = myComponent.configurations
                #print(type(myComponentConfigurationsUri))
                #print(myComponentConfigurationsUri)
                if (myComponent.domain == "GCM"): 
                    myComponent.streams = self.fetchGCMComponentConfigurationsFromUri(myComponentConfigurationsUri)
                
                return myComponent
                
            else:
                print("Error getting component: ",self.res.status_code)
        else:
            print("Not Connected")
        
    def fetchGCMConfigurationFromUri(self,configurationUri):
        if self.connected:
            #print("Connected...")
            #print(configurationUri)
            
            self.res = self.session.get(configurationUri,allow_redirects=True, verify=False, cookies=self.session.cookies)
            if (self.res.status_code == 200):
                #print(self.res.text) # Debug
                #data = self.res.json()
                #print(type(data))
                #print(data['configurations'])
                myConfiguration = GCMConfiguration()
                myConfiguration.uri = configurationUri
                c = urlparse(configurationUri)
                splittedPath = c.path.split('/')
                #print(splittedPath[1])
                myConfiguration.domain = 'Unknown'
                domain = str(splittedPath[1])
                if (domain == 'gc'):
                    myConfiguration.domain = "GCM"
                if (domain == 'rm'):
                    myConfiguration.domain = 'RM'
                if (domain == 'qm'):
                    myConfiguration.domain = 'QM'
                if (domain == 'am'):
                    myConfiguration.domain = 'AM'
                if (domain == 'dm'):
                    myConfiguration.domain = 'DM'
                if (domain == 'ccm'):
                    myConfiguration.domain = 'CCM'
                
                #print(myConfiguration.domain)
                myConfiguration.Id = splittedPath[len(splittedPath)-1] # last member in path is uid
                
                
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
                myConfiguration.rawGraph = rawConfigurationGraph
                myConfiguration.Id = rawConfigurationGraph.value(URIRef(configurationUri),OSLC.shortId)
                myConfiguration.title = rawConfigurationGraph.value(URIRef(configurationUri),DCTERMS.title)
                myConfiguration.type = rawConfigurationGraph.value(URIRef(configurationUri),RDF.type)
                myConfiguration.componentUri = rawConfigurationGraph.value(URIRef(configurationUri),OSLC_CONFIG.component)
                myConfiguration.wasDerivedFrom = rawConfigurationGraph.value(URIRef(configurationUri),PROV.wasDerivedFrom)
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
                    myConfiguration.partContributions.append(o)
                # get GCM configuration tags
                for s, p, o in g.triples((None,  DCTERMS.subject, None)):
                    #print(f"{s} is a {o}")
                    myConfiguration.tags.append(o)
                # get GCM configuration type
                for s, p, o in g.triples((None,  RDF.type, None)):
                    #print(f"{s} is of type {o}")
                    #print(urlparse(o).fragment)
                    myConfiguration.type = o
                    if (urlparse(o).fragment == "Baseline"):
                        myConfiguration.mutable = False
                        myConfiguration.type = o
                    if (urlparse(o).fragment == "SharedStream"):
                        myConfiguration.type = o
                
                return myConfiguration
                #print(myFlatContributionList.count)
            else:
                print("Error getting configuration: ",self.res.status_code)
        else:
            print("Not Connected")

    def getRawConfigurationGraphfromUri(self,configurationUri):
        g = rdflib.Graph()
        rawConfigurationGraph = g.parse(data=self.res.text,format='application/rdf+xml')
        return rawConfigurationGraph
        
    def getTextResponsefromUri(self,anyUri):
        if self.connected:
            self.res = self.session.get(anyUri,allow_redirects=True, verify=False, auth=(self.uid, self.pw) ,cookies=self.session.cookies)
            if (self.res.status_code == 200):
                #g = rdflib.Graph()
                #rawConfigurationGraph = g.parse(data=self.res.text,format='application/rdf+xml')
                return self.res.text
        
    
    def createGCMComponent(self,Component):
        GC_CONTEXT_ROOT = self.gcmhost
        print(self.gcmhost)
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
        componentName = Component.name 
        componentDescription = Component.description
        aNewComponentUri = self.gcmhost + "component/new"
        newComponentUri = URIRef(aNewComponentUri)
        title = Literal(componentName, datatype= RDF.XMLLiteral)
        description = Literal(componentDescription, datatype= RDF.XMLLiteral)
        tagList = Component.tags
        # tbd
        #teamArea = self.teamAreaUri
        
        #self.printHeaders()

        gc.add((newComponentUri,RDF.type,OSLC_CONFIG.Component))
        gc.add((newComponentUri,DCTERMS.title,title))
        gc.add((newComponentUri,DCTERMS.description, description))
        for newTag in tagList:       
            #newTag = 'testing/performance' 
            newTagLiteral = Literal(newTag)
            gc.add((newComponentUri,DCTERMS.subject ,newTagLiteral))
        
        
        #gc.print(format='turtle',encoding='utf-8')
        self.talkTurtle()
       
        logger.info({self.projectAreaId})
        logger.info({self.GCMcomponentCreationFactoryUri})
        logger.info(f"Component: {componentName}")
        res = self.session.post(self.GCMcomponentCreationFactoryUri, allow_redirects=True, auth=(self.uid,self.pw), data=gc.serialize(format="turtle"), verify=False, cookies=self.session.cookies)
        for header in res.headers:
            #logger.info(header,res.headers[header])
            if (header == "Location"):
                componentUri = res.headers[header]
                Component.uri = componentUri 
        logger.info(f"Status code: {res.status_code}")
        Component.rawGraph = res.text
        print(res.text)
        return Component
    
    
class GCMFLContributionMember:
    def __init__(self):
        self.isGlobalConfiguration = True # False for local configuration
        self.productItemComponentUri = ""
        #self.componentGlobalUri = "" # globally unique uri, without any server or tool dependency, currently not used
        self.productItemComponentName = "" # unique only within a projectArea
        self.productItemUniqueName = "" # unique only within a projectArea
        self.productItemPvName = "" # unique name for pure::variants
        self.productItemComponentId = ""
        self.parentProxyComponentId = "0"
        self.GCMConfiguration = []
        self.GCMComponent = []
        self.LCComponent = []
        self.productItemConfigurationUri = ""
        #self.configurationGlobalUri = "" # globally unique uri, without any server or tool dependency, currently not used
        self.mutableConfiguration = False # True for baseline
        self.projectAreaUri = "" # unique uri, but contains hostUri
        self.hostUri = ""
        self.projectAreaID = ""
        self.projectAreaName = ""
        self.oslcServiceProviderUri = "" # defines domain GCM, RM,QM,CCM,AM
        self.domainType = "GCM" # valid only if globalConfiguration is True
        self.treeDepth = 0 # 0 is root element, in a contributionmemberlist only one item should have a zero value
        self.orderId = 0
        self.contributionListParentMemberId = 0    

        


        



        

        
