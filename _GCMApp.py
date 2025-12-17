from _GCMProjectArea import GCMProjectArea
from _GCMComponent import GCMComponent
from _GCMConfiguration import GCMConfiguration

import importlib.util
import sys

from ELMUtilities import normalizePvName
from ELMUtilities import ResourceRequestResult

from _RDFDefinitions import *

import requests

class GCMApp:
    # set rootservices
    # before using, connect to a valid SCMConnection
    # fetch discovery services, if not already happened
    # set projectArea
    def __init__(self, rootServices=None, GCMConnection=None):
        self.connected = False
        self.GCMConnection = None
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
            print(f"User [uid]: {self.GCMConnection.uid}")
            for c in self.GCMConnection.cookies:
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


    def connect(self, GCMConnection):
        # temp
        #OSLC_CM_10 = rdflib.Namespace('http://open-services.net/xmlns/cm/1.0/') # cmServiceProviders
        #OSLC_SCM = rdflib.Namespace('http://open-services.net/xmlns/scm/1.0/')
        #JP06 = rdflib.Namespace('http://jazz.net/xmlns/prod/jazz/process/0.6/')
        
        self.GCMConnection = GCMConnection
        if GCMConnection != None:

            # from SCM App, tbd
            ROOTSERVICES = self.rootServices
            r = ResourceRequestResult()
            r.response = None
            r.response = GCMConnection.session.get(ROOTSERVICES, data = { 'j_username': SCMConnection.uid, 'j_password': SCMConnection.pw}, verify=False, allow_redirects=True, cookies=SCMConnection.session.cookies)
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