from _SCMProjectArea import SCMProjectArea
from _SCMComponent import SCMComponent
from _SCMConfiguration import SCMConfiguration

import importlib.util
import sys

from ELMUtilities import normalizePvName
from ELMUtilities import ResourceRequestResult

from _RDFDefinitions import *

import requests

class ELMService:
    def __init__(self, serviceUri=None):
        self.serviceUri = serviceUri
        self.serviceType = "UnknownService"
        self.title = None
        self.projectArea = None
        self.oslcContexts = None
        #cmServiceProvider
        self.globalConfigurationAware = None
        self.supportLinkDiscoveryViaLinkIndexProvider = None
        self.supportContributionsToLinkIndexProvider = None
        self.messageReceiver = None
        self.consumerRegistry = None

    def about(self):
        print(f"Title: {v.title}")
        print(f"ProjectArea: {v.projectArea}")
        print(f"ConsumerRegistry: {v.consumerRegistry}")
        print(f"GlobalConfigurationAware: {v.globalConfigurationAware}")
        print(f"MessageReceiver: {v.messageReceiver}")
        print(f"ServiceType: {v.serviceType}")
        print(f"ServiceUri: {v.serviceUri}")
        print(f"SupportContributionsToLinkIndexProvider: {v.supportContributionsToLinkIndexProvider}")
        print(f"SupportLinkDiscoveryViaLinkIndexProvider: {v.supportLinkDiscoveryViaLinkIndexProvider}")
        print(f"OslcContexts: {v.oslcContexts}")
    
class CreationFactory:
    def __init__(self, creationUri=None):
        self.creationUri= None
        self.title = None
        self.resourceType = None
        self.resourceShape = None
        
    

class SCMApp:
    # set rootservices
    # before using, connect to a valid SCMConnection
    # fetch discovery services, if not already happened
    # set projectArea
    def __init__(self, rootServices=None, SCMConnection=None):
        self.connected = False
        self.SCMConnection = None
        self.rootServices = rootServices
        self.identifier = None # internal identifier the projectArea uri
        self.projectArea = None #
        self.projectAreaName = None #
        # cmService
        self.workitemsContext = None
        self.globalConfigurationAware = None
        self.supportLinkDiscoveryViaLinkIndexProvider = None
        self.supportContributionsToLinkIndexProvider = None
        self.messageReceiver = None
        
        self.consumerRegistry = None
        self.currentUserLookup = None
        self.securityCheckLookup = None
        self.appVersion = None
        self.appTitle = None
        self.appShortTitle = None
        self.appInstanceName = None
        self.appDescription = None
        self.appProductName = None
        self.appProductAbbreviation = None
        
        self.projectAreaDiscovery = None
        self.workitemCatalog = None
        self.configServiceProviderCatalog = None
        self.scmServiceProviderCatalog = None
        self.amServiceProviderCatalog = None
        self.cmServiceproviderCatalog = None
        self.processAbout = None
        self.applicationAbout = None
        # Lookup
        self.projectAreaLookup = {} # <- SCMConnection
        self.cmServiceProviderLookup = {} # from rootservices workitem catalog
        self.amServiceProviderLookup = {} # from rootservices workitem catalog
        self.scmServiceProviderLookup = {} # from rootservices workitem catalog
        self.configServiceProviderLookup = {} # from rootservices workitem catalog
        #
        self.configServiceProviders = {}
        self.scmServiceProviders = {}
        self.amServiceProviders = {}
        self.cmServiceProviders = {}
        self.creationUris = {}
        self.authrequest= None
        

    def about(self):
        print(f"Application is Connected: {self.connected}")
        if self.connected:
            print("--- ConnectionInfo ----")
            #print(f"JSESSIONID: {self.SCMConnection.jsessionid}")
            print(f"User [uid]: {self.SCMConnection.uid}")
            for c in self.SCMConnection.cookies:
                if c.name == "JSESSIONID":
                    print(f"JSESSIONID: {c.value}")
        print(f"Application Identifier: {self.identifier}")
        print(f"Application ProjectArea: {self.projectArea}")
        print(f"Application ProjectAreaName: {self.projectAreaName}")
        print(f"Application globalConfigurationAware: {self.globalConfigurationAware}")
        print(f"Application supportLinkDiscoveryViaLinkIndexProvider: {self.supportLinkDiscoveryViaLinkIndexProvider}")
        print(f"Application supportContributionsToLinkIndexProvider: {self.supportContributionsToLinkIndexProvider}")
        print(f"Application messageReceiver: {self.messageReceiver}")
        print(f"Application consumerRegistry: {self.consumerRegistry}")
        print(f"Application workitemsContext: {self.workitemsContext}")
        
        print(f"Application Version: {self.appVersion}")
        print(f"Application Title: {self.appTitle}")
        print(f"Application ShortTitle: {self.appShortTitle}")
        print(f"Application InstanceName: {self.appInstanceName}")
        print(f"Application Description: {self.appDescription}")
        print(f"Application ProductName: {self.appProductName}")
        print(f"Application Abbreviation: {self.appProductAbbreviation}")
        print(f"Application About: {self.applicationAbout}")

        print(f"ProjectArea Discovery: {self.projectAreaDiscovery}")
        print(f"Workitem Catalog (cmServiceProviders): {self.workitemCatalog}")
        print(f"ConfigServiceProviderCatalog: {self.configServiceProviderCatalog}")
        print(f"SCMServiceProviderCatalog: {self.scmServiceProviderCatalog}")
        print(f"AMServiceProviderCatalog: {self.amServiceProviderCatalog}")
        print(f"CMServiceProviderCatalog: {self.cmServiceproviderCatalog}")
        print(f"CurrentUser Lookup: {self.currentUserLookup}")
        print(f"j_securityCheck Lookup: {self.securityCheckLookup}")
        
        print(f"Application cmServiceProviders: {len(self.cmServiceProviders)}")
        print(f"Application configServiceProviders: {len(self.configServiceProviders)}")
        print(f"Application amServiceProviders: {len(self.amServiceProviders)}")
        print(f"Application scmServiceProviders: {len(self.scmServiceProviders)}")
        #print(f"Application Abbreviation: {self.processAbout}")
        print("Known ProjectAreas:")
        for u, paName in self.projectAreaLookup.items():
            print(paName, u)
        print("Known Services (cm):")
        for u, sp in self.cmServiceProviderLookup.items():
            print(sp, u)
        print("Known WorkitemCreationFactories (cm):")
        for u, cf in self.creationUris.items():
            print(cf.title, u)

    
    def connect(self, SCMConnection):
        # temp
        #OSLC_CM_10 = rdflib.Namespace('http://open-services.net/xmlns/cm/1.0/') # cmServiceProviders
        #OSLC_SCM = rdflib.Namespace('http://open-services.net/xmlns/scm/1.0/')
        #JP06 = rdflib.Namespace('http://jazz.net/xmlns/prod/jazz/process/0.6/')
        
        self.SCMConnection = SCMConnection
        if SCMConnection != None:
            ROOTSERVICES = self.rootServices
            r = ResourceRequestResult()
            r.response = None
            r.response = SCMConnection.session.get(ROOTSERVICES, data = { 'j_username': SCMConnection.uid, 'j_password': SCMConnection.pw}, verify=False, allow_redirects=True, cookies=SCMConnection.session.cookies)
            print(f"Roootservice call status: {r.response.status_code}")
            #print(f"Roootservice call text: {r.response.text}")
            r.status = True # Temp
            #if r.response.status_code == "200":
            if r.status:
                r.success = True
                self.connected = True
                g = rdflib.Graph()
                g.parse(data=r.response.content, format='xml')
                print(len(g))
                myRootServiceUri = URIRef(self.rootServices)
                print(f"Processing rootservices document frome: {self.rootServices}")
                workitemCatalog = str(g.value(URIRef(myRootServiceUri), OSLC_CM_10.cmServiceProviders))
                print(f"Workitem Catalog: {workitemCatalog}")
                self.workitemCatalog = str(g.value(URIRef(myRootServiceUri), OSLC_CM_10.cmServiceProviders))
                self.configServiceProviderCatalog = str(g.value(URIRef(myRootServiceUri), OSLC_CONFIG.cmServiceProviders))
                self.scmServiceProviderCatalog = str(g.value(URIRef(myRootServiceUri), OSLC_SCM.scmServiceProviders))
                self.amServiceProviderCatalog = str(g.value(URIRef(myRootServiceUri), OSLC_AM.amServiceProviders))
                self.cmServiceproviderCatalog = str(g.value(URIRef(myRootServiceUri), OSLC_CM_10.cmServiceProviders))
                self.processAbout = str(g.value(URIRef(myRootServiceUri),JP06.processAbout))
                self.applicationAbout = str(g.value(URIRef(myRootServiceUri),OSLC.publisher))
                self.currentUserLookup = str(g.value(URIRef(myRootServiceUri), JFS.currentUser))
                
                # <!-- Project areas service. This service is provisional and may change in the next release. -->
                self.projectAreaDiscovery = str(g.value(URIRef(myRootServiceUri), JP06.projectAreas))
                
                # fetch about info
                aboutResponse = SCMConnection.session.get(self.applicationAbout, verify=False)
                print(f"About Response: {aboutResponse.status_code}")
                #print(aboutResponse.text)
                about_g = rdflib.Graph()
                about_g.parse(data=aboutResponse.content, format='application/rdf+xml')
                #print(len(about_g))
                applicationAbout = URIRef(self.applicationAbout)
                self.appVersion = str(about_g.value(URIRef(applicationAbout),JFS.version))
                self.appVersion = str(about_g.value(URIRef(applicationAbout),JFS.version))
                self.appTitle = str(about_g.value(URIRef(applicationAbout),DCTERMS.title))
                self.appShortTitle = str(about_g.value(URIRef(applicationAbout),JFS.shortTitle))
                self.appDescription = str(about_g.value(URIRef(applicationAbout),DCTERMS.description))
                self.appInstanceName = str(about_g.value(URIRef(applicationAbout),JFS.instanceName))
                self.appProductName = str(about_g.value(URIRef(applicationAbout),JFS.productName))
                self.appProductAbbreviation = str(about_g.value(URIRef(applicationAbout),JFS.productAbbreviation))

                self._fetchWorkitemDiscoveryServices(self.workitemCatalog)
            
                self.authrequest=r.response

                #self.SCMConnection.headers.update({'X-Jazz-CSRF-Prevent':self.session.jsessionid})
            
            else:
                r.success = False
                print(f"Error: roootservice call status: {r.response.status_code}")
                #print(r.response.status_code)
                #print(r.response.text)
        else:
            self.connected = False
        return r

    def _fetchWorkitemDiscoveryServices(self, workitemCatalog):
        # App must be connected
        r = ResourceRequestResult()
        print(f"Fetch Dicovery from: {self.workitemCatalog}")
        #myCmServiceProviderCatalog = URIRef(self.workitemCatalog)
        workitemCatalogUri = URIRef(self.workitemCatalog + '.xml')
        #workitemCatalogUri = workitemCatalog + '.xml'
        print(workitemCatalogUri)
        catResponse = self.SCMConnection.session.get(workitemCatalogUri, data={ 'j_username': self.SCMConnection.uid, 'j_password': self.SCMConnection.pw}, verify=False, allow_redirects=True, cookies=self.SCMConnection.session.cookies)
        print(f"Response from WorkitemCatalog: {catResponse.status_code}")
        cat_g = rdflib.Graph()
        cat_g.parse(data=catResponse.content, format='application/rdf+xml')
        print(len(cat_g))
        #serviceProviderLookup = {}
        #projectAreas = {}
        for sp, p, o in cat_g.triples((None,  RDF.type, OSLC.ServiceProvider)):
            #print(20*"-")
            #print(f"{sp} is of type {o}")
            for sp, p, t in cat_g.triples((sp,  DCTERMS.title, None)):
                print(f"{sp} has title: {t}")
                projectAreaName = t
                myService = ELMService()
                for sp, p, pa in cat_g.triples((sp,  OSLC.details, None)):
                    #print("Details:")
                    #print(f"{sp} projectArea: {pa}")
                    #self.SCMConnection.projectAreas.update({str(pa):str(t)})
                    self.projectAreaLookup.update({str(pa):str(t)})
                    self.cmServiceProviderLookup.update({str(pa):str(sp)})
                    
                    for sp, p, gcAware in cat_g.triples((sp, JFS_PROC.globalConfigurationAware, None)):
                        #print("GlobalConfigurationAware:")
                        #print(f"{t} {sp} is GC: {gcAware}")
                        myService.globalConfigurationAware = str(gcAware)
                    for sp, p, value in cat_g.triples((sp, JFS_PROC.supportLinkDiscoveryViaLinkIndexProvider, None)):
                        #print(f"{t} {sp} supportLinkDiscoveryViaLinkIndexProvider : {value}")
                        myService.supportLinkDiscoveryViaLinkIndexProvider = value
                    for sp, p, value in cat_g.triples((sp, JFS_PROC.supportContributionsToLinkIndexProvider , None)):
                        #print(f"{t} {sp} supportContributionsToLinkIndexProvider: {value}")
                        myService.supportContributionsToLinkIndexProvider = value
                    for sp, p, value in cat_g.triples((sp, JAZZ_DISC.messageReceiver, None)):
                        #print(f"{t} {sp} messageReceiver: {value}")
                        myService.messageReceiver = value
                    for sp, p, value in cat_g.triples((sp, JFS_PROC.consumerRegistry, None)):
                        #print(f"{t} {sp} consumerRegistry: {value}")
                        myService.consumerRegistry = value
                    self.cmServiceProviders.update({str(sp):myService})
        
    
    def setProjectArea(self, projectArea):
        # must have a valis SCMConnection
        # must have fetched dicovery services
        self.projectArea = str(projectArea)
        for pa, paName in self.projectAreaLookup.items():
            if str(pa) == str(self.projectArea):
                self.projectAreaName = str(paName)
        for pa, sp in self.cmServiceProviderLookup.items():
            if str(pa) == str(self.projectArea):
                self.workitemsContext = str(sp)
        auth_data = { 'j_username': self.SCMConnection.uid, 'j_password': self.SCMConnection.pw}
        r = self.SCMConnection.session.get(self.workitemsContext, data=auth_data, allow_redirects=True, verify=False, cookies=self.SCMConnection.session.cookies)
        print(r.status_code)
        #print(r.text)
        
        #resourceUri = URIRef(myWorkItemContext)
        wic_g = rdflib.Graph()
        wic_g.parse(data=r.content,format='xml')
        #wic_g.print(format='xml',encoding='utf-8')
        #creationUris={}
        for service, p, creationFactory in wic_g.triples((None,None,OSLC.CreationFactory)):
            #print(20*"-")
            #print(service,p,creationFactory)
            nodeCreationUri = str(wic_g.value(service, OSLC.creation))
            myFactory = CreationFactory(nodeCreationUri)
            myFactory.title = str(wic_g.value(service, DCTERMS.title))
            myFactory.resourceType = str(wic_g.value(service, OSLC.resourceType))
            myFactory.resourceShape = str(wic_g.value(service, OSLC.resourceShape))
            
            #print(nodeTitle)
            #print(nodeResourceType)
            #print(nodeResourceShape)
            #print(nodeCreation)
            
            self.creationUris.update({nodeCreationUri:myFactory})

    
            
    def printProjectAreas(self):
        for uri, name in self.SCMConnection.projectAreas.items():
            print(name, uri)
            
    def createWorkItem(self,WORKITEM_CREATION_FACTORY,title,description=None):
    
        myShortTitle = title
        myTitle = "New Workitem created from REST Service"
        myDescription = description
        """
        if myCCMApp.appVersion == "7.0.2 SR1":
            filedAgainstResource = "https://elm-laptop.fritz.box:9443/ccm/resource/itemOid/com.ibm.team.workitem.Category/_hIo2CZNuEe6bnvuWl1p0Gw"
        
        #RTC_CM = rdflib.Namespace('http://open-services.net/ns/cm#')
        """
        wg = Graph()
        workitem=BNode()
        wg.bind('oslc', OSLC, override=True)
        wg.bind('oslc_acp', ACP, override=True)
        wg.bind('oslc_config', OSLC_CONFIG, override=True)
        wg.bind('oslc_auto', OSLC_AUTO, override=True)
        wg.bind('process', PROCESS, override=True)
        wg.bind('rdf', RDF, override=True)
        wg.bind('xsd', XSD, override=True)
        wg.bind('dcterms',DCTERMS, override=True)
        wg.bind('foaf', FOAF, override=True)
        #wg.bind('rtc_cm', RTC_CM, override=True)
        wg.bind('oslc_cm', OSLC_CM, override=True)
        
        if myDescription == None:
            myDescription = "Automatically  Created using Python script"
        else:
            myDescription = str(myDescription) # should be rdflib.term
        
        shortTitleLiteral = Literal(myShortTitle, datatype= RDF.XMLLiteral) 
        descriptionLiteral = Literal(myDescription, datatype= RDF.XMLLiteral)
        #filedAgainstResourceUri = URIRef(filedAgainstResource)
        
        #wg.add((workitem, DCTERMS.shortTitle, shortTitleLiteral))
        wg.add((workitem, DCTERMS.title, shortTitleLiteral)) # summary
        wg.add((workitem, DCTERMS.description, descriptionLiteral))
        #wg.add((workitem, RTC_CM.filedAgainst , filedAgainstResourceUri))
        #wg.add((workitem, OSLC_CM.filedAgainst , filedAgainstResourceUri))
        
        #wg.print(format='turtle',encoding='utf-8')
        #wg.print(format='xml',encoding='utf-8')

        for c in self.SCMConnection.cookies:
            if c.name == "JSESSIONID":
                #print(f"JSESSIONID: {c.value}")
                self.SCMConnection.jsessionid=c.value
                self.SCMConnection.session.headers.update({'X-Jazz-CSRF-Prevent':self.SCMConnection.jsessionid})
        
        headers_oslc_2_0 = {'Accept': 'application/xml',
                            'OSLC-Core-Version': '2.0',
                            'Content-Type': 'application/xml; charset=utf-8'}
        credentials = {"j_username": self.SCMConnection.uid, "j_password": self.SCMConnection.pw}
        self.SCMConnection.session.auth=(self.SCMConnection.uid, self.SCMConnection.pw)
    
        #jsessionid = self.SCMConnection.jsessionid
        #print(f"JSESSIONID: {jsessionid}")
        #self.SCMConnection.headers.update({'X-Jazz-CSRF-Prevent':jsessionid})
        #print(wg.serialize(format="application/rdf+xml"))
        #getResponse=self.SCMConnection.session.get(WORKITEM_CREATION_FACTORY, data=wg.serialize(format="application/rdf+xml"), headers=headers_oslc_2_0, allow_redirects=True, verify=False, cookies=self.SCMConnection.session.cookies)
        #print(getResponse.status_code)
        #print(getResponse.text)
        post_response = self.SCMConnection.session.post(WORKITEM_CREATION_FACTORY, data=wg.serialize(format="application/rdf+xml"), headers=headers_oslc_2_0, allow_redirects=True, verify=False, cookies=self.SCMConnection.session.cookies)
        #print(post_response.status_code)
        #print(post_response.text)
        #myConnection.printResponseRequestHeaders()
        
        workitemLocation = ""
        ETag = ""
        for h in post_response.headers:
            #print(h,post_response.headers[h])
            if h == "Location":
                workitemLocation = post_response.headers[h]
            if h == "ETag":
                ETag = post_response.headers[h]
        #print(f"ETag: {ETag}")
        #print(f"Location: {workitemLocation}")
        return workitemLocation

    def aboutWorkItem(self, resourceUri):
        for c in self.SCMConnection.cookies:
            if c.name == "JSESSIONID":
                #print(f"JSESSIONID: {c.value}")
                self.SCMConnection.jsessionid=c.value
                self.SCMConnection.session.headers.update({'X-Jazz-CSRF-Prevent':self.SCMConnection.jsessionid})
        
        headers_oslc_2_0 = {'Accept': 'application/xml',
                            'OSLC-Core-Version': '2.0',
                            'Content-Type': 'application/xml; charset=utf-8'}
        credentials = {"j_username": self.SCMConnection.uid, "j_password": self.SCMConnection.pw}
        self.SCMConnection.session.auth=(self.SCMConnection.uid, self.SCMConnection.pw)

        getResponse=self.SCMConnection.session.get(resourceUri,
                                                   headers=headers_oslc_2_0,
                                                   allow_redirects=True,
                                                   verify=False,
                                                   cookies=self.SCMConnection.session.cookies
                                                  )
        print(getResponse.status_code)
        print(getResponse.text)
        
    def setWorkItemPlannedFor(self,resourceUri, plannedForUri):
        r = ResourceRequestResult()
        for c in self.SCMConnection.cookies:
            if c.name == "JSESSIONID":
                #print(f"JSESSIONID: {c.value}")
                self.SCMConnection.jsessionid=c.value
                self.SCMConnection.session.headers.update({'X-Jazz-CSRF-Prevent':self.SCMConnection.jsessionid})
        
        headers_oslc_2_0 = {'Accept': 'application/xml',
                            'OSLC-Core-Version': '2.0',
                            'Content-Type': 'application/xml; charset=utf-8'}
        credentials = {"j_username": self.SCMConnection.uid, "j_password": self.SCMConnection.pw}
        self.SCMConnection.session.auth=(self.SCMConnection.uid, self.SCMConnection.pw)


        getResponse=self.SCMConnection.session.get(resourceUri,
                                                   headers=headers_oslc_2_0,
                                                   allow_redirects=True,
                                                   verify=False,
                                                   cookies=self.SCMConnection.session.cookies
                                                  )
        print(getResponse.status_code)
        #print(getResponse.text)
        # ETAG If-Match=”_mSmKsbrhEeG3OKR6fZ1svQ”
        ETag = ""
        for h in getResponse.headers:
            if h == "ETag":
                ETag = getResponse.headers[h]
                print(h, getResponse.headers[h])
                headers_oslc_2_0 = {'Accept': 'application/xml',
                                    'OSLC-Core-Version': '2.0',
                                    'Content-Type': 'application/xml; charset=utf-8',
                                    'If-Match' : ETag }
        
        wg = Graph()
        wg.parse(data=getResponse.content,format='xml')
        #print(len(wg))
        #process:iteration
        #xmlns:rtc_cm="http://jazz.net/xmlns/prod/jazz/rtc/cm/1.0/"
        #xmlns:process="http://jazz.net/ns/process#"
        #xmlns:oslc_cm="http://open-services.net/ns/cm#">
        #<process:iteration rdf:resource="https://elm-laptop.fritz.box:9443/ccm/process/iterations/_gZB-B5NuEe6bnvuWl1p0Gw"/>
        #<rtc_cm:plannedFor rdf:resource="https://elm-laptop.fritz.box:9443/ccm/oslc/iterations/_gZB-B5NuEe6bnvuWl1p0Gw"/>
        # Override RDFDefinitions.py
        RTC_CM = rdflib.Namespace("http://jazz.net/xmlns/prod/jazz/rtc/cm/1.0/")
        PROCESS = rdflib.Namespace("http://jazz.net/ns/process#")
        #OSLC_CM = rdflib.Namespace("http://open-services.net/ns/cm#")
        wg.bind('process', PROCESS, override=True)
        wg.bind('rtc_cm', RTC_CM, override=True)
        #wg.bind('oslc_cm', OSLC_CM, override=True)

        #workItemUri = URI(resourceUri)
        #plannedForUri = "https://elm-laptop.fritz.box:9443/ccm/oslc/iterations/_gZB-B5NuEe6bnvuWl1p0Gw"
        #iterationUri = "https://elm-laptop.fritz.box:9443/ccm/process/iterations/_gZB-B5NuEe6bnvuWl1p0Gw"
        #wg.add((URIRef(resourceUri), PROCESS.iteration, URIRef(plannedForUri)))
        wg.add((URIRef(resourceUri), RTC_CM.plannedFor, URIRef(plannedForUri)))

        #before put
        #data=wg.serialize(format="application/rdf+xml")
        #print(data)



        #shortTitleLiteral = Literal(myShortTitle, datatype= RDF.XMLLiteral) 
        #descriptionLiteral = Literal(myDescription, datatype= RDF.XMLLiteral)
        #filedAgainstResourceUri = URIRef(filedAgainstResource)
        
        #wg.add((workitem, DCTERMS.shortTitle, shortTitleLiteral))
        #wg.add((workitem, DCTERMS.title, shortTitleLiteral)) # summary
        #wg.add((workitem, DCTERMS.description, descriptionLiteral))
        #wg.add((workitem, RTC_CM.filedAgainst , filedAgainstResourceUri))
        #wg.add((workitem, OSLC_CM.filedAgainst , filedAgainstResourceUri))
        
        #wg.print(format='turtle',encoding='utf-8')
        #wg.print(format='xml',encoding='utf-8')

        #jsessionid = self.SCMConnection.jsessionid
        #print(f"JSESSIONID: {jsessionid}")
        #self.SCMConnection.headers.update({'X-Jazz-CSRF-Prevent':jsessionid})
        #print(wg.serialize(format="application/rdf+xml"))
        #getResponse=self.SCMConnection.session.get(resourceUri, data=wg.serialize(format="application/rdf+xml"), headers=headers_oslc_2_0, allow_redirects=True, verify=False, cookies=self.SCMConnection.session.cookies)
        #print(getResponse.status_code)
        #print(getResponse.text)
    
        put_response = self.SCMConnection.session.put(resourceUri,
                                                      data=wg.serialize(format="application/rdf+xml"),
                                                      headers=headers_oslc_2_0,allow_redirects=True,
                                                      verify=False,
                                                      cookies=self.SCMConnection.session.cookies
                                                     )
        r.response = put_response
        #print(put_response.status_code)
        #print(put_response.text)
        #myConnection.printResponseRequestHeaders()
        
        workitemLocation = ""
        ETag = ""
        for h in put_response.headers:
            #print(h,put_response.headers[h])
            if h == "Location":
                workitemLocation = put_response.headers[h]
            if h == "ETag":
                ETag = put_response.headers[h]
                
        #print(f"ETag: {ETag}")
        #print(f"Location: {workitemLocation}")
        return r