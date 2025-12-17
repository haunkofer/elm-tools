from elm_tools._GCMConnection import GCMConnection
from elm_tools._GCMProjectArea import GCMProjectArea
from elm_tools._GCMComponent import GCMComponent
from elm_tools._GCMConfiguration import GCMConfiguration
from elm_tools._GCMConfiguration import LDPPart
from elm_tools._ProductItem import ProductItem
from elm_tools._ProductItem import VDMStructure
from elm_tools._ProductItem import VDMStructureMember
from elm_tools._ProductItem import VDMStructureMemberNode
from elm_tools._GCMExportPV import PVRowElement

from elm_tools.RMUtilities import *

from urllib.parse import urlparse

def getFlatProductItemList(ROOT_CONFIGURATION_URI, connectedGCMConnection):

    rcu = urlparse(ROOT_CONFIGURATION_URI)
    SERVER = rcu.scheme + "://" + rcu.netloc

    gc_headers_oslc_2_0 = {'Accept': 'text/json;charset=UTF-8',
                        'OSLC-Core-Version': '2.0',
                        'Content-Type': 'text/json;charset=UTF-8',
                       }
    
    paramlist = "&include=*"
    rootConfigurationListUri = SERVER + "/gc/gcsdk-api/flatListOfContributionsForGcHierarchy?configurationUri=" + ROOT_CONFIGURATION_URI + paramlist
    print(rootConfigurationListUri)
    configurationUriLookUp = {}
    componentReferenceLookup = {}
    componentUriLookUp = {}
    virtualComponentLookUp = {}
    productItemLookup = {} # key is orderId, may contain one or more instances
    productItems = []
    parentLookUp = {}
    parentLookupByOrderId = []
    dupComponentLookup={} # key:componentUri value:dupCount
    vcInstanceLookupbyOrderId = {} # key is orderID, my contain duplicate VCs as instances
    vcRefCountLookupByCompUri = {} # key is componentUri
    
    if connectedGCMConnection.connected:
        #logger.info("Connected...")
        #logger.info(rootConfigurationListUri)
        #myConnection.GCMProjectAreas[sp].name
        connectedGCMConnection.res = connectedGCMConnection.session.get(rootConfigurationListUri,
                                                                        allow_redirects=True,
                                                                        verify=False,
                                                                        cookies=connectedGCMConnection.session.cookies,
                                                                        headers=gc_headers_oslc_2_0)
        if (connectedGCMConnection.res.status_code == 200):
            connectedGCMConnection.res.status_code = 0 # reset needed?
            data = connectedGCMConnection.res.json()
            #print(type(data))
            #print(data['configurations'])
            myFlatPartList = data['configurations']
            
            totalDuplicateVCCount = 0
           
            #ParentLookUp.update({"Root":""}) # Init a root element
            #ProxyCompParentLookup.update({1:"0"}) # Init root element # was {1:"root"}
            
            print(f"First Initial Run: DuplicateCheck")
            print(len(myFlatPartList))
            itemCount = 0
            for item in myFlatPartList:
                #print(item['componentUri'])
                myComponentUri = str(item['componentUri'])
                myConfigurationUri = item['configurationUri']
                
                myPIP = ProductItem(myComponentUri,itemCount)
                myPIP.configurationUri = myConfigurationUri
                myPIP = myPIP.refresh()
                # flat list of productItems
                productItems.append(myPIP)
                
                vcInstanceLookupbyOrderId.update({itemCount:myComponentUri}) # contains all instances of a product tree
                
                refCount = 1
                if myComponentUri in vcRefCountLookupByCompUri.keys():
                    refCount = vcRefCountLookupByCompUri[myComponentUri] + 1
                vcRefCountLookupByCompUri.update({myComponentUri:refCount})
     
                # finall increment itemCount
                itemCount = itemCount + 1
                
    return productItems


def fromProductItemsGetRMlocalConfigurations(productItems):
    rmLocalConfigurations=[]
    for pi in productItems:
        #print(pi.orderId, pi.name, pi.pvVisibleName, pi.domainType, pi.identifier, pi.configurationUri, pi.isGlobalConfiguration)
        #print(20*"-")
        #pi.about()
        #p = pi.getProperties()
        #print(p)
        if pi.domainType == "RM":
            #print(pi.orderId, pi.name, pi.pvVisibleName, pi.domainType, pi.identifier, pi.configurationUri, pi.isGlobalConfiguration)
            rmLocalConfigurations.append(str(pi.configurationUri))
    return rmLocalConfigurations

def checkProductTreeForSkew(myProductItems, myInfo=None): # TODO: type check
    myRMContributions={}
    if myInfo is None:
        myInfo={}
    for pi in myProductItems:
        if str(pi.domainType) == "RM":
            # There may be component skews and one component has more then one unique configuration
            myRMContributions.update({pi.configurationUri:pi.componentUri}) 
            #print(f"ProductList RM members: {len(myRMContributions)}")
            myComponents = {}
            for cnf, co in myRMContributions.items():
                myComponents.update({co:{"occurrence":1}})
            #print(len(myRMContributions) - len(myComponents))
            skew = False
            if (len(myRMContributions) - len(myComponents)) > 0:
                skew = True
                #print(f"Base ProductList RM members: {len(baseRMContributions)}")
            if skew:
                print(f"Warning: Component Skew detected: {len(myRMContributions) - len(myComponents)}")
            myInfo.update({"RMComponents":len(myComponents)})
            myInfo.update({"RMComponentSkew":(len(myRMContributions) - len(myComponents))})
    return myInfo

def getRMConfigurationsFromProductRoot(gcConfigurationContext, myGCConnection, myRMConnection):
    myProductItems = getFlatProductItemList(gcConfigurationContext, myGCConnection)
    myRMLocalConfigurations = fromProductItemsGetRMlocalConfigurations(myProductItems) # [{configurationUri:ComponentUri}]
    myLCTreeMembers = fetchRMTreeMemberInfoList(myRMConnection, myRMLocalConfigurations) # ConfigurationObjects
    moduleListForConfiguration = fetchModuleListForConfiguration(myRMConnection, myLCTreeMembers) # List of ModuleUris
    modulesInProductTreeForConfigurationContext = fetchModulesInProductTree(myRMConnection, moduleListForConfiguration) # Modules with artifacts in configurationContext
    return modulesInProductTreeForConfigurationContext

### Common Info

def getBaseOnlyConfigurations(baseConfigurations={}, currentConfigurations={}):
    baseOnlyConfigurations = baseConfigurations.copy()
    for cnf in currentConfigurations.keys():
        if cnf in baseConfigurations:
            baseOnlyConfigurations.pop(cnf) # remove
    return baseOnlyConfigurations

def getCurrentOnlyConfigurations(baseConfigurations={}, currentConfigurations={}):
    currentOnlyConfigurations = currentConfigurations.copy()
    for cnf in baseConfigurations.keys():
        if cnf in currentConfigurations:
            currentOnlyConfigurations.pop(cnf) # remove
    return currentOnlyConfigurations

def getCommonConfigurationsInfo(baseLCTreeMembers=[], currentLCTreeMembers=[], myInfo=None):
    if myInfo is None:
        myInfo={}
    newConfigurations = {} # new in currentConfigurations as compared to baseConfigurations
    removedConfigurations = {} # removed in currentConfigurations as compared to baseConfigurations
    commonConfigurations = {} # configurations contained in both
    mergedConfigurations = {} # both together
    currentConfigurations = {}
    baseConfigurations = {}

    for m in currentLCTreeMembers:
        #print(type(m))
        #print(m)
        #print(m['componentName'])
        cnf = str(m['localConfiguration'])
        componentName = m['componentName']
        mergedConfigurations.update({cnf:m})
        currentConfigurations.update({cnf:m})
    for m in baseLCTreeMembers:
        cnf = str(m['localConfiguration'])
        componentName = m['componentName']
        mergedConfigurations.update({cnf:m})
        baseConfigurations.update({cnf:m})
    
    newConfigurations = getCurrentOnlyConfigurations(baseConfigurations, currentConfigurations)
    removedConfigurations = getBaseOnlyConfigurations(baseConfigurations, currentConfigurations)
    commonConfigurations = mergedConfigurations.copy()
    
    for cnf in mergedConfigurations.keys():
        if cnf in newConfigurations:
            commonConfigurations.pop(cnf) # remove
        if cnf in removedConfigurations:
            commonConfigurations.pop(cnf) # remove
        
    myInfo.update({"RMConfigurationsTotal":len(currentConfigurations)})
    myInfo.update({"RMConfigurationsNew": newConfigurations})
    myInfo.update({"RMConfigurationsRemoved": removedConfigurations})
    myInfo.update({"RMConfigurationsCommon": commonConfigurations})
    
    return myInfo




class GCMUtilities:
    def __init__(self):
        pass
        
    def normalizePvName(pvName):
        pvName = str(pvName)
        """
        newPvName = str(self.pvName).replace(" ","_")
        newPvName = str(self.pvName).replace("-","_")
        newPvName = str(self.pvName).replace("!","_")
        newPvName = str(self.pvName).replace(".","_")
        newPvName = str(self.pvName).replace("(","_")
        newPvName = str(self.pvName).replace(")","_")
        newPvName = str(self.pvName).replace("]","_")
        newPvName = str(self.pvName).replace("[","_")
        newPvName = str(self.pvName).replace("{","_")
        newPvName = str(self.pvName).replace("}","_")
        """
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

        #print(newPvName)
        return pvName

       
