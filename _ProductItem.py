from anytree import Node, AnyNode, RenderTree
from anytree import NodeMixin
from urllib.parse import urlparse


class ProductItemPart:
    def __init__(self, name, parent=None, children=None):
        self.title = None
        self.isGlobalConfiguration = True # False for local configuration
        self.productItemComponentUri = None
        self.productItemComponentName = None # unique only within a projectArea
        self.productItemUniqueName = None # unique only within a projectArea
        self.productItemPvName = None # unique name for pure::variants
        self.productItemComponentId = None
        
class ProductItemVersion:
    def __init__(self):
        self.version = None
        self.productItemVersionUri = None
        self.isMutable = False
        
class ProductItem(NodeMixin):
    def __init__(self,name,orderID,parent=None,children=None):
        super(NodeMixin,self).__init__()
        self.orderId = int(orderID)
        self.parentOrderId = None
        self.name = str(name) + "_" + str(orderID)
        if parent:
            self.parent = parent
        if children:
            self.children = children
        self.domainType = None
        self.componentUri = str(name)
        self.configurationUri = None
        self.contributingPIVersions = None
        self.instanceCount = 1
        self.identifier = None
        self.pvType = "ps:component"
        self.pvVisibleName = self.name
        self.isGlobalConfiguration = False
    
    def getProperties(self):
        p = {}
        p.update({"orderId": str(self.orderId)})
        p.update({"parentOrderId": str(self.parentOrderId)})
        p.update({"domainType" : str(self.domainType)})
        p.update({"componentUri": str(self.componentUri) })
        p.update({"configurationUri": str(self.configurationUri)})
        p.update({"identifier": str(self.identifier)})
        p.update({"name": str(self.name) })
        p.update({"pvType": str(self.pvType) })
        p.update({"pvVisibleName": str(self.pvVisibleName) })
        p.update({"instanceCount": str(self.instanceCount) })
        return p
    
    def getPvProperties(self):
        defaultVariationType = "ps:optional"
        defaultType = "ps:component"
        defaultClass = "ps:component"
        description = "Imported from GCM"
        p = {}
        p.update({"Unique Id": "gcm_" + str(self.orderId)})
        p.update({"Unique Name": "gcm_" + str(self.orderId)})
        p.update({"Visible Name": str(self.pvVisibleName) })
        p.update({"Type" : str(self.pvType)})
        p.update({"Class" : defaultClass})
        p.update({"Variation Type" : defaultVariationType})
        p.update({"Parent Unique Id": "gcm_" + str(self.parentOrderId)})
        p.update({"Parent Unique Name": "gcm_" + str(self.parentOrderId)})
        p.update({"Parent Visible Name": "tbd"})
        p.update({"Parent Type": "tbd"})
        p.update({"Description" : description + str(self.identifier)})
        p.update({"componentUri": str(self.componentUri) })
        p.update({"configurationUri": str(self.configurationUri)})
        p.update({"instanceCount": str(self.instanceCount) })
        return p
    
    def about(self):
        p = self.getProperties()
        for label, item in p.items():
            print(f"{label}: {item}")
        
        
    def refresh(self):
        if self.componentUri is None:
            self.domainType = "no type defined, no componentUri"
        else:
            self.domainType = "no type defined"
            c = urlparse(self.componentUri)
            splittedPath = c.path.split('/')
            domainType = str(splittedPath[1])
            self.identifier = str(splittedPath[-1])
            if (domainType == 'gc'):
                self.isGlobalConfiguration = True
                self.domainType = 'GCM'
                self.identifier = "gc_" + self.identifier
                self.pvType = "GC:Component"

            if (domainType == 'rm'):
                self.isGlobalConfiguration = False
                self.domainType = 'RM'
                self.identifier = "rm_" + self.identifier
                self.pvType = "LC:Component"

            if (domainType == 'qm'):
                self.isGlobalConfiguration = False
                self.domainType = 'QM'
                self.identifier = "qm_" + self.identifier
                self.pvType = "LC:Component"

            if (domainType == 'am'):
                self.isGlobalConfiguration = False
                self.domainType = 'AM'
                self.identifier = "am_" + self.identifier
                self.pvType = "LC:Component"
                
            if (domainType == 'dm'):
                self.isGlobalConfiguration = False
                self.domainType = 'DM'
                self.identifier = "dm_" + self.identifier
                self.pvType = "LC:Component"
                
            if (domainType == 'ccm'):
                self.isGlobalConfiguration = True
                self.domainType = 'CCM'
                self.identifier = "ccm_" + self.identifier
                self.pvType = "LC:Component"
        return self

class VDMStructure:
    def __init__(self,rootConfigurationUri):
        self.projectAreaName = None
        self.flatComponentConfigurationListUri = None
        self.rootNodeUri = rootConfigurationUri
        self.getFlatListUri = None
        self.memberDictionary = {}
        return

class VDMStructureMember:
    def __init__(self):
        self.isGlobalConfiguration = True # False for local configuration
        self.productItemComponentUri = None
        #self.componentGlobalUri = "" # globally unique uri, without any server or tool dependency, currently not used
        self.productItemComponentName = None # unique only within a projectArea
        self.productItemUniqueName = None # unique only within a projectArea
        self.productItemComponentId = None
        self.parentProductComponentId = None
        self.parentProductComponentUri = None
        self.GCMConfiguration = []
        self.GCMComponent = []
        self.LCComponent = []
        self.productItemConfigurationUri = None
        self.productItemConfiguration = None
        #self.configurationGlobalUri = "" # globally unique uri, without any server or tool dependency, currently not used
        self.mutableConfiguration = False # True for baseline
        self.projectAreaUri = None # unique uri, but contains hostUri
        self.hostUri = None
        self.projectAreaID = None
        self.projectAreaName = None
        self.oslcServiceProviderUri = None # defines domain GCM, RM,QM,CCM,AM
        self.domainType = "GCM" # valid only if globalConfiguration is True
        self.treeDepth = 0 # 0 is root element, in a contributionmemberlist only one item should have a zero value
        self.orderId = 0
        self.contributionListParentMemberId = 0
        #self.streams = [] # the components streams (variants and versions)
        #self.baselines = [] # the components baselines (variants and versions)
        self.historyTreeRootNode = False
        self.memberParts = {}
        self.pvType = None
        
#name, parent=None, children=None,
class VDMStructureMemberNode(VDMStructureMember, NodeMixin):
    def __init__(self, name, parent=None, children=None):
        super(VDMStructureMember, self).__init__()
        self.name = name
        self.parent = parent
        #self.children = children
        if children:
            self.children = children

