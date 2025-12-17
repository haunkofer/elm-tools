import requests
import rdflib
from rdflib import Graph
from rdflib import Literal
from rdflib import RDF
from rdflib import RDFS
from rdflib import URIRef
from rdflib import BNode
from rdflib.namespace import FOAF, XSD, DC, DCTERMS, OWL, RDF, RDFS, TIME, XMLNS, XSD
import json
from elm_tools.RMUtilities import *
from elm_tools._RMArtifact import *
#from _RMArtifact import RMResource, RMRequirement, RMModule
from urllib.parse import urlparse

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
file_handler = logging.FileHandler('RMObserver.log')
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)
#logger.addHandler(stdout_handler)

def fetchConceptResource(myRMConnection, conceptResourceUri, contextConfiguationUri):

    myChanges = []
    headers_oslc_2_0 = {'Accept': 'application/rdf+xml',
                        #'Accept': 'application/json',
                        'OSLC-Core-Version': '2.0',
                        'Content-Type': 'application/rdf+xml; charset=utf-8',
                        'Configuration-Context': str(contextConfiguationUri)
                       }
    
    response = myRMConnection.session.get(
        conceptResourceUri,
        allow_redirects=True,
        verify=False,
        cookies=myRMConnection.session.cookies,
        headers=headers_oslc_2_0
    )
    
    #myFetchResponse.status = response.status_code
    #myFetchResponse.text = response.text
    #print(response.status_code)
    #print(response.text)

 
    return myChanges, response
    
def fetchChanges(myRMConnection, changeSetChangesUri, contextConfiguationUri ):

    myChangeSetChanges = {}
    myChangeSetChange = {}
    myAdditions = []
    myLinks = []
    myDeletions=[]
    myErrors=[]

    headers_oslc_2_0 = {#'Accept': 'application/rdf+xml',
                        'Accept': 'application/json',
                        'OSLC-Core-Version': '2.0',
                        'Content-Type': 'application/rdf+xml; charset=utf-8',
                        #'Configuration-Context': str(contextConfiguationUri)
                       }
    
    response = myRMConnection.session.get(
        changeSetChangesUri,
        allow_redirects=True,
        verify=False,
        cookies=myRMConnection.session.cookies,
        headers=headers_oslc_2_0
    )
    
    #myFetchResponse.status = response.status_code
    #myFetchResponse.text = response.text
    #print(response.status_code)
    #print(response.text)
    
    #myChanges, response = fetchChanges(myRMConnection, CHANGESET_CHANGES_URI, ROOT_CONFIGURATION_URI)
    chgs = json.loads(response.text)
    #pprint.pp(chgs)
    memberselection = chgs[changeSetChangesUri]['http://www.w3.org/ns/ldp#hasMemberRelation'][0]['value']
    myChangeSetChanges = {'changeSetChangesUri': changeSetChangesUri }
    #pprint.pp(chgs[changeSetChangesUri]['http://www.w3.org/2000/01/rdf-schema#member'])
    if 'http://www.w3.org/2000/01/rdf-schema#member' in chgs[changeSetChangesUri]:
        # There are changes
        
        members = chgs[changeSetChangesUri]['http://www.w3.org/2000/01/rdf-schema#member']
        myChangeSetChanges = []
        for m in members:
            bNode = m['value']
            print(bNode)
            print(chgs[bNode])
            changeType = chgs[bNode]['http://www.w3.org/1999/02/22-rdf-syntax-ns#type'][0]['value']
            print(f"ChangeType: {changeType}")
            logger.info(f"ChangeType: {changeType}")
            if changeType == "http://jazz.net/ns/rm/dng/config#Deletion":
                conceptUri = chgs[bNode]['http://jazz.net/ns/rm/dng/config#concept'][0]['value']
                myDeletions.append({'conceptUri' : conceptUri})
                #myRMResource, response = fetchRequirementResource(myRMConnection, conceptUri, contextConfiguationUri)
                #print(myRMResource.identifier)
                #print(myRMResource.created)
                #print(myRMResource.modified)
                #print(myRMResource.creator)
                
            if changeType == "http://jazz.net/ns/rm/dng/config#Addition":
                conceptUri = chgs[bNode]['http://jazz.net/ns/rm/dng/config#concept'][0]['value']
                configVersion = chgs[bNode]['http://jazz.net/ns/rm/dng/config#version'][0]['value']

                u = urlparse(conceptUri)
                if u.path.startswith("/rm/links"):
                    print("ConceptUri is Link resource")
                    logger.info(f"ConceptUri is Link {conceptUri}")
                    myLinks.append({'conceptUri' : conceptUri })
                else:
                    # is artifact
                    logger.info(f"Artifact conceptUri: {conceptUri}")
                    myRMResource, response = fetchRequirementResource(myRMConnection, conceptUri, contextConfiguationUri)
                    print(myRMResource.identifier)
                    print(myRMResource.created)
                    print(myRMResource.modified)
                    print(myRMResource.creator)
                    print(myRMResource.artifactType)
                    
                    logger.info(f"Identifier: {myRMResource.identifier}")
                    logger.info(f"Created: {myRMResource.created}")
                    logger.info(f"Modified: {myRMResource.modified}")
                    logger.info(f"Creator: {myRMResource.creator}")
                    logger.info(f"ArtifactType: {myRMResource.artifactType}")
                    if myRMResource.identifier is None:
                        logger.info(f"Error accessing artifact conceptUri: {conceptUri}")
                        myErrors.append({'conceptUri' : conceptUri})
                    else:
                        myAdditions.append({'conceptUri' : conceptUri})
                        myArtifactData = []
                        myArtifactData.append({'artifactType': myRMResource.artifactType})
                        myArtifactData.append({'identifier': myRMResource.identifier})
                        myArtifactData.append({'created': myRMResource.created})
                        myArtifactData.append({'modified': myRMResource.modified})
                        myArtifactData.append({'creator': myRMResource.creator})
                        myAdditions.append({'myArtifactData' : myArtifactData})

            
        #print(f"Additions: {len(myAdditions)}")
        myChangeSetChanges.append({"http://jazz.net/ns/rm/dng/config#Addition": myAdditions})
        myChangeSetChanges.append({"http://jazz.net/ns/rm/dng/config#Deletion": myDeletions})
        myChangeSetChanges.append({"links": myLinks})
        myChangeSetChanges.append({"errors": myErrors})
    else:
        print(f"No Changes in ChangeSet: {changeSetChangesUri}")
        logger.info(f"No Changes in ChangeSet: {changeSetChangesUri}")
    
    return myChangeSetChanges, response

def fetchChangeSet(myRMConnection, changeSetUri, contextConfiguationUri):

    myChangeSet = {}
    myChangeSet.update({"changeSetUri":changeSetUri})
    #myFetchResponse = ResourceRequestResult()
    #myRMConfiguration = RMConfiguration()
    #myRMConfiguration.connect(str(configurationUri))

    headers_oslc_2_0 = {#'Accept': 'application/rdf+xml',
                        'Accept': 'application/json',
                        'OSLC-Core-Version': '2.0',
                        'Content-Type': 'application/rdf+xml; charset=utf-8',
                        #'Configuration-Context': str(contextConfiguationUri)
                       }
    
    response = myRMConnection.session.get(
        changeSetUri,
        allow_redirects=True,
        verify=False,
        cookies=myRMConnection.session.cookies,
        headers=headers_oslc_2_0
    )
    
    cs = json.loads(response.text)
    
   
    changeSetChangesUri = cs[changeSetUri]["http://jazz.net/ns/rm/dng/config#changes"][0]['value']
    myChangeSet.update({"changeSetChangesUri":changeSetChangesUri})
    #component = cs[MY_CHANGESET_URI]["http://open-services.net/ns/config#component"]
    componentUri = cs[changeSetUri]["http://open-services.net/ns/config#component"][0]['value']
    myChangeSet.update({"componentUri":componentUri})
    title = cs[changeSetUri]["http://purl.org/dc/terms/title"][0]['value']
    myChangeSet.update({"title":title})
    identifier = cs[changeSetUri]["http://purl.org/dc/terms/identifier"][0]['value']
    myChangeSet.update({"identifier":identifier})
    overrides = cs[changeSetUri]["http://open-services.net/ns/config#overrides"][0]['value']
    myChangeSet.update({"overrides":overrides})
    created = cs[changeSetUri]["http://purl.org/dc/terms/created"][0]['value']
    myChangeSet.update({"created":created})
    #creator = cs[changeSetUri]["http://purl.org/dc/terms/creator"][0]['value']
    accepted = cs[changeSetUri][ "http://open-services.net/ns/config#acceptedBy"][0]['value']
    
    """
    print(20*"-")
    print(f"Title: {title}")
    print(f"Identifier: {identifier}")
    print(f"ComponentUri: {componentUri}")
    print(f"ChangeSet Changes Uri: {changeSetChangesUri}")
    #print(title, identifier, created, overrides)
    print(f"Overrides Stream: {overrides}")
    print(f"Created: {created}")
    """
    csBreak = 20*"-"
    logger.info((f"{csBreak}"))
    logger.info(f"Title: {title}")
    logger.info(f"Identifier: {identifier}")
    logger.info(f"ComponentUri: {componentUri}")
    logger.info(f"ChangeSet Changes Uri: {changeSetChangesUri}")
    #print(title, identifier, created, overrides)
    logger.info(f"Overrides Stream: {overrides}")
    logger.info(f"Created: {created}")
    
    return myChangeSet, response

def fetchAllChangesetsForStream(myRMConnection, searchUri, contextConfiguationUri):
    # Return a list of changesetUris for the given local stream searchUri and global configuration
    # For debugging, also the bare response will be returned too
    
    myChangeSets = []
    myChangeSet = {}
    myChangeSetChanges = []

    headers_oslc_2_0 = {#'Accept': 'application/rdf+xml',
                        'Accept': 'application/json',
                        'OSLC-Core-Version': '2.0',
                        'Content-Type': 'application/rdf+xml; charset=utf-8',
                        #'Configuration-Context': str(contextConfiguationUri)
                       }
    
    response = myRMConnection.session.get(
        searchUri,
        allow_redirects=True,
        verify=False,
        cookies=myRMConnection.session.cookies,
        headers=headers_oslc_2_0
    )
    cs = json.loads(response.text)
    #pprint.pp(cs)
    #pprint.pp(cs[contextConfiguationUri]['data'])
    myChangeSetUris = cs[contextConfiguationUri]['data']
    totalNumberOfResults = cs[contextConfiguationUri]["totalNumberOfResults"]
    #myFetchResponse.status = response.status_code
    #myFetchResponse.text = response.text
    #print(response.status_code)
    #print(response.text)
    
    print(f"TotalNumer: {totalNumberOfResults}")
    print(f"{len(myChangeSetUris)} Changesets Found")
    
    for changeSetUri in myChangeSetUris:
        print(20*"=")
        print(f"Fetching ChangeSet: {changeSetUri}")
        csBreak = 20*"="
        logger.info((f"{csBreak}"))
        logger.info((f"Fetching ChangeSet: {changeSetUri}"))
        myChangeset, csResponse = fetchChangeSet(myRMConnection, changeSetUri, contextConfiguationUri)
        #with changeSetChangesUri
        changeSetChangesUri = myChangeset["changeSetChangesUri"]
        changeSetChanges, myChangeSetChangesResponse = fetchChanges(myRMConnection, changeSetChangesUri, contextConfiguationUri)
        myChangeset.update({'changeSetChanges' : changeSetChanges})
        myChangeSets.append(myChangeset)
    
    
       
 
    return myChangeSets, response