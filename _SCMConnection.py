from elm_tools._SCMProjectArea import SCMProjectArea
from elm_tools._SCMComponent import SCMComponent
from elm_tools._SCMConfiguration import SCMConfiguration

import importlib.util
import sys

#################################################################
"""
file_path = "../ELMLib/_RDFDefinitions.py"
module_name = "_RDFDefinitions"
print(file_path,module_name)

spec = importlib.util.spec_from_file_location(module_name, file_path)
module = importlib.util.module_from_spec(spec)
sys.modules[module_name] = module
spec.loader.exec_module(module)
"""
from elm_tools._RDFDefinitions import *

#################################################################
"""
file_path = "../ELMLib/ELMUtilities.py"
module_name = "ELMUtilities"
print(file_path,module_name)
spec = importlib.util.spec_from_file_location(module_name, file_path)
module = importlib.util.module_from_spec(spec)
sys.modules[module_name] = module
spec.loader.exec_module(module)
"""
from elm_tools.ELMUtilities import normalizePvName
from elm_tools.ELMUtilities import ResourceRequestResult



####################################################################
import requests
import json
import urllib3
from urllib.parse import urlparse
from requests.compat import urljoin

import datetime
import time

import xml.etree.ElementTree as et
from lxml import etree

from requests.exceptions import ConnectTimeout

class ELMConnection:
    def __init__(self, hostUri, uid, pw):
        self.configurationContextUri = None
        self.projectAreas = {}
        self.serviceProviderLookup = {}
        self.response = None
        self.session = requests.Session()
        
        #JTSCookieURL = SERVER+'/ccm/authenticated/identity'
        JTSAuthURL = self.hostUri + '/ccm/j_security_check'
        
        urllib3.disable_warnings()
        
        # for auth expiration
        #self.session.hooks['response'].append(self.refresh_token)
        self.session.headers.update({'Accept':'application/rdf+xml'})

        self.uid = uid
        self.pw = pw
        self.hostUri = hostUri # e.g. https://rb-alm-12-d.de.bosch.com
        self.connected = False
        self.authenticated = False
        self.authCheckRequired = True # check headers for each get response
        self.authenticationRequired = True # if required, do a POST on auth url
        self.cookies = None # cookieJar
        self.cookieJar = None
        self.jsessionid = None
        self.requestResponse = None
        self.projectAreas = {}
        self.serviceProviderLookup = {}
        self.rootServices = {}
        self.response = None
        self.rootservices_uri = None
        self.serviceprovider_catalog_uri = None
        self.jtshost = self.hostUri + '/jts'; 
        self.whoamiUri = self.jtshost + "/whoami"
        
        self.requestResponse = None
        
        self.rootServices = {}
        self.response = None
        self.rootservices_uri = None
        self.serviceprovider_catalog_uri = None
        self.jtshost = self.hostUri + '/jts'; 
        self.whoamiUri = self.jtshost + "/whoami"
        self.JTSCookieURL = self.hostUri + '/jts/authenticated/identity'
        self.JTSAuthURLCheck = self.hostUri + '/jts/authenticated/j_security_check'
        
        #self.AMAuthURL = self.hostUri + '/am/authenticated/identity'
        #self.AMAuthCheck_URL = self.hostUri + '/am/authenticated/j_security_check'
        
        self.QMIDENTITY = hostUri + '/qm/authenticated/identity'
        self.AMIDENTITY = hostUri + '/am/authenticated/identity'
        self.RMIDENTITY = hostUri + '/rm/authenticated/identity'
        self.CCMIDENTITY = hostUri + '/ccm/authenticated/identity'
        self.JTSIDENTITY = hostUri + '/jts/authenticated/identity'
 
        self.JTSWHOAMI = hostUri+"/jts/whoami"
        self.AMWHOAMI = hostUri+"/am/whoami"
        self.QMWHOAMI = hostUri+"/qm/whoami"
        self.RMWHOAMI = hostUri+"/rm/whoami"
        self.CCMWHOAMI = hostUri+"/ccm/whoami"
        
        self.authentication = 'Form' # 'OICDAuthentication'
        
        
        #JTSCookieURL = SERVER+'/ccm/authenticated/identity'
        
        # for auth expiration
        #self.session.hooks['response'].append(self.refresh_token)
        #self.session.headers.update({'Accept':'application/rdf+xml'})
        
        #self.session.headers.update({'Accept':'application/rdf+xml'})
        self.talkRDF()
        self.session.auth = (self.uid, self.pw)
        
        urllib3.disable_warnings()
        self.ELMUser = None

    def getAuthCheck(self, myUrl):
        r = ResourceRequestResult()
        r.response = None
        if self.connected:
            authRequiredHeaderFound = False # default
            
            #r.response = self.session.get(myUrl, allow_redirects=True, verify=False, cookies=self.session.cookies)
            r.response = self.session.get(myUrl)
 
            if r.response.status_code == 200: # GET
                r.text = "Response from Server : 200"
                r.success = True
            if r.response.status_code == 302: # redirect
                r.text = "Response from Server: 302"
                r.success = True
            r.status = r.response.status_code
 
            for h in r.response.headers:
                if h == 'X-com-ibm-team-repository-web-auth-msg':
                    authRequiredHeaderFound = True
 
            if authRequiredHeaderFound:
                if r.response.headers['X-com-ibm-team-repository-web-auth-msg'] == 'authrequired':
                    r.formCheck = True
                    print('Authentication Msg: authrequired!')
                    print('FORM based Auth expected')
                    r.text = r.text + '/nAuthentication Msg: authrequired -> FORM'
                    r.authCheckRequired = True
                    self.authCheckRequired = True
                    
            if r.formCheck:
                self.authenticate_form(myUrl)
                r.formCheck = False     
 
        else:
            r.success = False
            r.text = f"Could NOT reach server {self.hosturi}"
        return r
        
    def whoami(self):
        if self.connected:
            #print(self.whoamiUri)
            try:
                self.response = self.session.get(self.whoamiUri, allow_redirects=True, verify=False, cookies=self.session.cookies)
            except ConnectTimeout:
                print("Timeout: fetching user (whoami)")
            
            #print(self.res.status_code,self.res.text)
            return(self.response.text)
        else:
            print("Not connected")
            return("Error getting current user")

    def authenticate_form(self, myUrl):
        authUrl = myUrl + '/j_security_check'
        r = ResourceRequestResult()
        credentials = {"j_username": self.uid, "j_password": self.pw}
        headers_oslc_2_0_form = {'Accept': 'text/xml',
                                 'OSLC-Core-Version': '2.0',
                                 'Authorization':'Form',
                                 'Content-Type': 'application/x-www-form-urlencoded; charset=utf-8'}
        post_response = self.session.post(authUrl, data=credentials, headers=headers_oslc_2_0_form, allow_redirects=False,cookies=self.session.cookies)
        print(post_response.status_code)
        #print(post_response.text)
        authHeaderFound = False
        for h in post_response.headers:
            if h == 'X-com-ibm-team-repository-web-auth-msg':
                authHeaderFound = True
        if authHeaderFound:       
            if post_response.headers['X-com-ibm-team-repository-web-auth-msg'] == 'authrequired':
                print('Authentication Msg: still authrequired!')
                self.authCheckRequired = True
                r.authCheckRequired = True
            if post_response.headers['X-com-ibm-team-repository-web-auth-msg'] == 'authfailed':
                self.authenticated = False
                r.success = False
                r.response = post_response
                r.text = 'Authentication Msg: authfailed/nWrongcredentials'
                r.status = post_response.status_code
                print('Authentication Msg: authfailed/nWrongcredentials')
                # Exit?
                return r
            else:
                # no authHeader found
                # should be authenticated
                print(post_response.cookies)
                
        if post_response.status_code == 302:
            print("POST 302")
            print("Authentication Success, replay original request...")
            response = self.session.get(myUrl, allow_redirects=True)
            print(response.status_code)
            #print(response.text)
            if response.status_code == 200:
                self.authenticated = True
                self.authCheckRequired = False
                r.authCheckRequired = False
                r.success = True
                r.response = response
                r.status = response.status_code
    
        return r    


    
    def authenticate(self,authUrl):
        r = ResourceRequestResult()
        
        identity_url = self.RMIDENTITY
        
        if self.connected:
            credentials = {"j_username": self.uid, "j_password": self.pw}
            headers_oslc_2_0 = {'Accept': 'text/xml',
                                'OSLC-Core-Version': '2.0',
                                'Authorization':'Form',
                                'Content-Type': 'application/x-www-form-urlencoded; charset=utf-8'}
            if self.authenticated:
                r.success = True
                r.text = f"Session variable self.authenticated: {self.authenticated}"
                #r.text = "Hopefully connected, no 'X-com-ibm-team-repository-web-auth-msg' header found"
                return r
            else:
                # Try to authenticate
                if self.authentication == 'OICDAuthentication':
                    post_response = self.session.post(authUrl, data=credentials, headers=headers_oslc_2_0)
                if self.authentication == 'BasicAuthentication': # Do not follow redirections
                    post_response = self.session.post(authUrl, data=credentials, headers=headers_oslc_2_0, allow_redirects=False)
                print(f"POST response: {post_response.status_code}")
                print(f"POST was to authentication Url {authUrl}")
                r.response = post_response
 
                authHeaderFound = False
                for h in post_response.headers:
                    if h == 'X-com-ibm-team-repository-web-auth-msg':
                        authHeaderFound = True
                if authHeaderFound:       
                    if post_response.headers['X-com-ibm-team-repository-web-auth-msg'] == 'authrequired':
                        print('Authentication Msg: still authrequired!')
                        self.authCheckRequired = True
                        r.authCheckRequired = True
                    elif post_response.headers['X-com-ibm-team-repository-web-auth-msg'] == 'authfailed':
                        self.authenticated = False
                        r.success = False
                        r.response = post_response
                        r.text = 'Authentication Msg: authfailed'
                        r.status = post_response.status_code
                        print('Authentication Msg: authfailed')
                        # Exit?
                        return r
                    else:
                        # no authHeader found
                        # should be authenticated
                        print(post_response.cookies)
                if post_response.status_code == 302:
                    print("Second GET (302)")
                    response = self.session.get(identity_url, headers=headers_oslc_2_0)
                    print(response.status_code)
                    #print(response.text)
                    if response.status_code == 200:
                        self.authenticated = True
                        self.authCheckRequired = False
                        r.success = True
                        r.response = response
                        r.status = response.status_code
                    post_response.status_code = 0
 
                return r
        
        else: # not connected
            r.success=False
            r.text = "Not Connected"
            return r
    
    def printConnectionState(self):
        print(f"Connected State-> {self.connected}")
        print(f"Authentication State-> {self.authenticated}")
        print(f"AuthenticationRequired State-> {self.authCheckRequired}")


    
    """ https://stackoverflow.com/questions/37094419/python-requests-retry-request-after-re-authentication """
    def refresh_token(r, *args, **kwargs):
        if self.response.status_code == 401:
            print("Fetching new token as the previous token expired")
            token = get_token()
            self.session.headers.update({"Authorization": f"Bearer {token}"})
            self.response.request.headers["Authorization"] = self.session.headers["Authorization"]
            return self.session.send(self.response.request, verify=False)
    

        
class SCMConnection():
    def __init__(self, hostUri, uid, pw, projectAreaName=None):
        super().__init__()
        # override existing values
        self.uid = uid
        self.pw = pw
        self.hostUri = hostUri
        self.projectAreaName = projectAreaName
        self.session = requests.Session()
        self.session.auth = (self.uid,self.pw)
        
        self.connected = False
        self.rootservices_uri = self.hostUri + '/ccm/rootservices'
        #self.serviceprovider_catalog_uri = self.hostUri + "/ccm/rtcoslc/catalog" # https://clm.example.com:9443/ccm/rtcoslc/catalog
        # to do: read from rootservices
        self.serviceprovider_catalog_uri = self.hostUri + "/ccm/oslc-scm/catalog.xml" #https://clm.example.com:9443/ccm/oslc-scm/catalog
        self.ccmhost = self.hostUri + '/ccm'; 
        self.whoamiUri = self.ccmhost + "/whoami"
        self.globalConfigurationContextUri = None
        self.configurationContextUri = None
        
        #JTSCookieURL = SERVER+'/ccm/authenticated/identity'
        #JTSAuthURL = self.hostUri + '/ccm/j_security_check'

        self.QMIDENTITY = hostUri + '/qm/authenticated/identity'
        self.AMIDENTITY = hostUri + '/am/authenticated/identity'
        self.RMIDENTITY = hostUri + '/rm/authenticated/identity'
        self.CCMIDENTITY = hostUri + '/ccm/authenticated/identity'
        self.JTSIDENTITY = hostUri + '/jts/authenticated/identity'
 
        self.JTSWHOAMI = hostUri+"/jts/whoami"
        self.AMWHOAMI = hostUri+"/am/whoami"
        self.QMWHOAMI = hostUri+"/qm/whoami"
        self.RMWHOAMI = hostUri+"/rm/whoami"
        self.CCMWHOAMI = hostUri+"/ccm/whoami"
        
        self.authentication = 'Form' # 'OICDAuthentication'
    
        self.serviceProviderLookup = {}
        self.projectAreas = {}
        urllib3.disable_warnings()
        myResponse = ResourceRequestResult()
        
        # for auth expiration
        #self.session.hooks['response'].append(self.refresh_token)
        self.session.headers.update({'Accept':'application/rdf+xml'})

        print("Getting rootservices ...")
        #self.rootservices_uri = self.getRootservices()
        print(f"Fetching rootservices from: {self.rootservices_uri}")
            
        #print(self.rootservices_uri)
        myResponse = ResourceRequestResult()
        try:
            self.response = self.session.get(self.rootservices_uri,allow_redirects=True, verify=False, cookies=self.session.cookies, timeout=(3,10))
            myResponse.status = self.response.status_code
            myResponse.text = self.response.text
            self.cookies = self.session.cookies
            self.cookieJar = self.session.cookies
            for c in self.cookies:
                if c.name == "JSESSIONID":
                    self.jsessionid=c.value
                    print(f"JSESSIONID: {self.jsessionid}")
            if (self.response.status_code == 200):
                self.connected= True
                myResponse.success = True
                print ("Connection Status:" , self.connected)
                myResponse.text = f"Connection Status: {self.connected}" + self.response.text
            else:
                myResponse.success = False
                print("Not Connected")
                myResponse.text = "Connection Status:" , self.connected + self.response.text
            self.requestResponse = myResponse
            self.cookieJar = None
        except ConnectTimeout:
            print("Timeout: connecting to server")
            myExceptionResponse.status = 500
            myExceptionResponse.status = False
            myExceptionResponse.Text = f"Timeout error, failed connecting to server: {self.hostUri}"
            self.requestResponse = myExceptionResponse

        # Now try identity check
        self.CCMIDENTITY = self.hostUri + '/ccm/authenticated/identity'
        identity_Url = self.CCMIDENTITY
        auth_url = identity_Url + '/j_security_check'
        self.requestResponse = self.getAuthCheck(identity_Url)
        
        authenticated = False
        if self.requestResponse.authCheckRequired:
            print(self.requestResponse.authCheckRequired)
            print(self.authenticated)
            myResponse = self.authenticate(auth_url)
            print(f"Authentication Success: {myResponse.success}")

        whoami_url = self.CCMWHOAMI
        print(f"Try WhoAmI Url: {whoami_url}")
        response = self.session.get(whoami_url)
        print(response.status_code)
        #print(response.text)

        """
        print("Getting rootservices ...")
        #self.rootservices_uri = self.getRootservices()
        print(f"Fetching rootservices from: {self.rootservices_uri}")
            
        #print(self.rootservices_uri)
        
        try:
            self.response = self.session.get(self.rootservices_uri,allow_redirects=True,verify=False, cookies=self.session.cookies, timeout=(3,10))
            #self.response = self.session.get(self.rootservices_uri,allow_redirects=True, data={'j_username':self.uid,'j_password':self.pw},verify=False, cookies=self.session.cookies, timeout=(3,10))
        except ConnectTimeout:
            print("Timeout: connecting to server")
        #myResponse.status = self.response.status_code
        #myResponse.text = self.response.text
        #self.myCookies = self.session.cookies
        if (self.response.status_code == 200):
            self.connected= True
            #myResponse.success = True
            print ("Connection Status:" , self.connected)
            #myResponse.text = f"Connection Status: {self.connected}" + self.response.text
        else:
            #myResponse.success = False
            print("Not Connected")
            #myResponse.text = "Connection Status:" , self.connected + self.response.text
            
        #self.requestResponse = myResponse
              
        myUser = self.whoami()
        print(f"Conneted as: {myUser}")
        """
        
    def getRootservices(self): 

        rootservicesDocument = None
        myRSProjectAreasUri = self.hostUri + "/ccm/projects"
        print(myRSProjectAreasUri)
        myRootservices = {}
        myRootservices.update({"scm:projectAreas" : myRSProjectAreasUri })
        return myRootservices
    
    def fetchServiceProviders(self):
        serviceProviders = {}
        myProjectAreas = {}
        myResponse = ResourceRequestResult()
        if self.connected:
            #logger.info(f"CMConnection: Fetch ServiceProviders: {self.serviceprovider_catalog_uri}")
            #logger.info(self.serviceprovider_catalog_uri)
            #self.serviceprovider_catalog_uri = https://clm.example.com:9443/rm/oslc_rm/catalog
            #print(self.serviceprovider_catalog_uri)
            #self.response = self.session.get(self.serviceprovider_catalog_uri,allow_redirects=True,data={'j_username':self.uid,'j_password':self.pw}, verify=False, cookies=self.session.cookies)
            #print(f"RMConnection: Fetch ServiceProviders: {self.serviceprovider_catalog_uri}")
            self.response = self.session.get(self.serviceprovider_catalog_uri,allow_redirects=True, verify=False, cookies=self.session.cookies)
            myResponse.status = self.response.status_code
            myResponse.text = self.response.text
            if (self.response.status_code == 200):
                myResponse.success = True
                g = rdflib.Graph()
                g.parse(data=self.response.text,format='application/rdf+xml')
                #projectAreas={}
                #projectAreaServiceProviders= {}
                myResponse.text = f"ProjectAreas:"
                for sp, p, o in g.triples((None,  RDF.type, OSLC.ServiceProvider)):
                    #print(f"{sp} is of type {o}")
                    for s, p, t in g.triples((sp,  DCTERMS.title, None)):
                        print(f"{sp} has title: {t}")
                    for s, p, pa in g.triples((sp,  OSLC.details, None)):
                        print(f"{sp} projectArea: {pa}")
                    self.serviceProviderLookup.update({str(pa):str(sp)})
                    myProjectArea = SCMProjectArea(pa)
                    myProjectArea.title = str(t)
                    myProjectArea.serviceProviderXML = str(sp)
                    self.projectAreas.update({str(pa):myProjectArea})
                    myResponse.text = myResponse.text + f"ProjectArea: {myProjectArea} {pa}"
            else:
                myResponse.success = False
                
        else:
            print("Not Connected")
        
        return myResponse
    
    def fetchServiceProviders_(self):
        serviceProviders = {}
        myProjectAreas = {}
        if self.connected:
            #logger.info("ServiceProviderCatalog: { self.serviceprovider_catalog_uri }")
            
            #self.serviceprovider_catalog_uri = https://clm.example.com:9443/rm/oslc_rm/catalog
            print(self.serviceprovider_catalog_uri)
            res = self.session.get(self.serviceprovider_catalog_uri,allow_redirects=True,data={'j_username':self.uid,'j_password':self.pw}, verify=False, cookies=self.session.cookies)
            #logger.info(res.status_code)
            #print(res.content)
            g = rdflib.Graph()
            if (res.status_code == 200):
               #return res.content
                root = etree.fromstring(res.content)
                
                for sp in root.findall(".//{http://open-services.net/ns/core#}ServiceProvider"):
                    for el in sp:
                        #print(el)
                        if el.tag == '{http://purl.org/dc/terms/}title': # '{http://purl.org/dc/terms/}title'
                            #print(el.text)
                            paName = el.text
                        if el.tag == '{http://open-services.net/ns/core#}details': # '{http://open-services.net/ns/core#}details'
                            for k in el.keys():
                                #print(el.attrib.get(k)) # keys[0]
                                paUri = el.attrib.get(k)
                                serviceProviders.update({ paUri : paName })
                                myProjectArea = SCMProjectArea(paUri)
                                myProjectArea.title = paName
                                # tbd
                                # myProjectArea.fetchProjetAreafromUri()
                                myProjectAreas.update({paUri:myProjectArea})
                self.serviceProviderLookup = serviceProviders
                self.projectAreas = myProjectAreas
            else:
                pass
            
            return self     

            """ https://stackoverflow.com/questions/37094419/python-requests-retry-request-after-re-authentication """
    def refresh_token(r, *args, **kwargs):
        if self.response.status_code == 401:
            print("Fetching new token as the previous token expired")
            token = get_token()
            self.session.headers.update({"Authorization": f"Bearer {token}"})
            self.response.request.headers["Authorization"] = self.session.headers["Authorization"]
            return self.session.send(self.response.request, verify=False)
    
    
    def whoami(self):
        if self.connected:
            #print(self.whoamiUri)
            try:
                self.response = self.session.get(self.whoamiUri,allow_redirects=True, verify=False, cookies=self.session.cookies, timeout=(3,10))
            except ConnectTimeout:
                print("Timeout: fetching user (whoami)")
            
            #print(self.res.status_code,self.res.text)
            return(self.response.text)
        else:
            print("Not connected, could not fetch current user")
            return("Error getting current user")
        
    def close(self):
        self.session.close()
        self.connected = False
            
    def printCookies(self):
        if self.connected:
            #print(self.session.cookies)
            for c in self.session.cookies:
                print(c)
        else:
            print("No cookies to print")
        
    def printResponseRequestHeaders(self):
        if self.connected:
            #print(self.session.cookies)
            for h in self.session.headers:
                print(h,self.session.response.request.headers[h])
        else:
            print("No headers to print")
            
    def printSessionHeaders(self):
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
            
    def setConfigurationContextHeader(self,configUri):
        self.configurationContextUri = str(configUri)
        if self.connected:
            if self.configurationContextUri != None:
                self.session.headers.update({'Configuration-Context':self.configurationContextUri})
            else:
                print("Error: Missing Configuration Context")
        else:
            print("Not connected")
            
    def setGlobalConfigurationContextHeader(self,globalConfigUri):
        self.globalConfigurationContextUri = str(globalConfigUri)
        if self.connected:
            if self.globalConfigurationContextUri != None:
                self.session.headers.update({'Configuration-Context':self.globalConfigurationContextUri})
            else:
                print("Error: Missing Configuration Context")
        else:
            print("Not connected")
            
    def removeConfigurationContextHeader(self):
        if self.connected:
            self.session.headers.pop('Configuration-Context')
        
    def printResponseText(self):
        if self.connected:
            print(self.response.text)

    # override
    def getAuthCheck(self, myUrl):
        r = ResourceRequestResult()
        r.response = None
        if self.connected:
            authRequiredHeaderFound = False # default
            
            #r.response = self.session.get(myUrl, allow_redirects=True, verify=False, cookies=self.session.cookies)
            r.response = self.session.get(myUrl)
 
            if r.response.status_code == 200: # GET
                r.text = "Response from Server : 200"
                r.success = True
            if r.response.status_code == 302: # redirect
                r.text = "Response from Server: 302"
                r.success = True
            r.status = r.response.status_code
 
            for h in r.response.headers:
                if h == 'X-com-ibm-team-repository-web-auth-msg':
                    authRequiredHeaderFound = True
 
            if authRequiredHeaderFound:
                if r.response.headers['X-com-ibm-team-repository-web-auth-msg'] == 'authrequired':
                    r.formCheck = True
                    print('Authentication Msg: authrequired!')
                    print('FORM based Auth expected')
                    r.text = r.text + '/nAuthentication Msg: authrequired -> FORM'
                    r.authCheckRequired = True
                    self.authCheckRequired = True
                    
            if r.formCheck:
                self.authenticate_form(myUrl)
                r.formCheck = False     
 
        else:
            r.success = False
            r.text = f"Could NOT reach server {s.hosturi}"
        return r

    def authenticate_form(self, myUrl):
        authUrl = myUrl + '/j_security_check'
        r = ResourceRequestResult()
        credentials = {"j_username": self.uid, "j_password": self.pw}
        headers_oslc_2_0_form = {'Accept': 'text/xml',
                                 'OSLC-Core-Version': '2.0',
                                 'Authorization':'Form',
                                 'Content-Type': 'application/x-www-form-urlencoded; charset=utf-8'}
        post_response = self.session.post(authUrl, data=credentials, headers=headers_oslc_2_0_form, allow_redirects=False,cookies=self.session.cookies)
        print(post_response.status_code)
        print(post_response.text)
        authHeaderFound = False
        for h in post_response.headers:
            if h == 'X-com-ibm-team-repository-web-auth-msg':
                authHeaderFound = True
        if authHeaderFound:       
            if post_response.headers['X-com-ibm-team-repository-web-auth-msg'] == 'authrequired':
                print('Authentication Msg: still authrequired!')
                self.authCheckRequired = True
                r.authCheckRequired = True
            if post_response.headers['X-com-ibm-team-repository-web-auth-msg'] == 'authfailed':
                self.authenticated = False
                r.success = False
                r.response = post_response
                r.text = 'Authentication Msg: authfailed/nWrongcredentials'
                r.status = post_response.status_code
                print('Authentication Msg: authfailed/nWrongcredentials')
                # Exit?
                return r
            else:
                # no authHeader found
                # should be authenticated
                print(post_response.cookies)
                
        if post_response.status_code == 302:
            print("POST 302")
            print("Authentication Success, replay original request...")
            response = self.session.get(myUrl, allow_redirects=True)
            print(response.status_code)
            print(response.text)
            if response.status_code == 200:
                self.authenticated = True
                self.authCheckRequired = False
                r.authCheckRequired = False
                r.success = True
                r.response = response
                r.status = response.status_code
    
        return r    


    def authenticate(self,authUrl):
        r = ResourceRequestResult()
        
        identity_url = self.CCMIDENTITY
        
        if self.connected:
            credentials = {"j_username": self.uid, "j_password": self.pw}
            headers_oslc_2_0 = {'Accept': 'text/xml',
                                'OSLC-Core-Version': '2.0',
                                'Authorization':'Basic',
                                'Content-Type': 'application/x-www-form-urlencoded; charset=utf-8'}
            if self.authenticated:
                r.success = True
                r.text = f"Session variable self.authenticated: {self.authenticated}"
                #r.text = "Hopefully connected, no 'X-com-ibm-team-repository-web-auth-msg' header found"
                return r
            else:
                # Try to authenticate
                if self.authentication == 'OICDAuthentication':
                    post_response = self.session.post(authUrl, data=credentials, headers=headers_oslc_2_0)
                if self.authentication == 'BasicAuthentication': # Do not follow redirections
                    post_response = self.session.post(authUrl, data=credentials, headers=headers_oslc_2_0, allow_redirects=False)
                print(f"POST response: {post_response.status_code}")
                print(f"POST was to authentication Url {authUrl}")
                r.response = post_response
 
                authHeaderFound = False
                for h in post_response.headers:
                    if h == 'X-com-ibm-team-repository-web-auth-msg':
                        authHeaderFound = True
                if authHeaderFound:       
                    if post_response.headers['X-com-ibm-team-repository-web-auth-msg'] == 'authrequired':
                        print('Authentication Msg: still authrequired!')
                        self.authCheckRequired = True
                        r.authCheckRequired = True
                    elif post_response.headers['X-com-ibm-team-repository-web-auth-msg'] == 'authfailed':
                        self.authenticated = False
                        r.success = False
                        r.response = post_response
                        r.text = 'Authentication Msg: authfailed'
                        r.status = post_response.status_code
                        print('Authentication Msg: authfailed')
                        # Exit?
                        return r
                    else:
                        # no authHeader found
                        # should be authenticated
                        print(post_response.cookies)
                if post_response.status_code == 302:
                    print("Second GET (302)")
                    response = self.session.get(identity_url, headers=headers_oslc_2_0)
                    print(response.status_code)
                    #print(response.text)
                    if response.status_code == 200:
                        self.authenticated = True
                        self.authCheckRequired = False
                        r.success = True
                        r.response = response
                        r.status = response.status_code
                    post_response.status_code = 0
 
                return r
        
        else: # not connected
            r.success=False
            r.text = "Not Connected"
            return r