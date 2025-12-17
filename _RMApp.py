from _RMConnection import RMConnection
from _RMArtifact import RMFolder
from _RDFDefinitions import *


#
from anytree import RenderTree

#start Logging

#class AnalysisTool(RMTool):
class AnalysisTool:
    def __init__(self, projectAreaName):
        super().__init__(RMConnection)
        #self.RMComponent = RMComponent
        #self.RMConnection = RMConnection
        #self.RMFolder = None
        self.response = None
        self.navFolders = {}
        self.configurationContextUri = configurationContextUri
        self.oslcFolderQueryBase = oslcFolderQueryBase
        self.lookupFolders = {}
        if self.configurationContextUri == None:
            #self.RMConnection.removeConfigurationContextHeader()
            pass
        else:
            self.RMConnection.setConfigurationContextHeader(self.configurationContextUri)
            
            
    def getFolders(self):
        lookupNavFolders = {}
        # Get component configurations
        self.response = self.RMConnection.session.get(self.oslcFolderQueryBase,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies)
        g = rdflib.Graph()
        g.parse(data=self.response.text,format='application/rdf+xml')
        for folder, p, o in g.triples((None,  None, NAV.folder)):
            folderTitle = g.value(URIRef(folder),DCTERMS.title)
            folderSubFolderQuery = g.value(URIRef(folder),NAV.subfolders)
            print(f"{folder} {folderTitle} {folderSubFolderQuery}")
            myRootFolder = RMFolder(str(folder))
            myRootFolder.parent = None
            myRootFolder.parentFolderUri = None
            myRootFolder.title = str(folderTitle)
            myRootFolder.subFolderQuery = str(folderSubFolderQuery)

        if (myRootFolder != None):
            print("Rootfolder: ")
            print(myRootFolder.resourceUri)
            print(myRootFolder.parent)
            print(myRootFolder.parentFolderUri)
            print(myRootFolder.title)
            print(myRootFolder.subFolderQuery)
            print()
            folderUri = myRootFolder.resourceUri
            if (folderUri != None):
                self.navFolders = self._getNavFolders(str(folderUri), myRootFolder)
                
    def renderFolderTree(self):
        for folderUri, myFolder in self.navFolders.items():
            if (myFolder.title == "root"):
                rootFolder = myFolder
                rootFolder.parent = None
            #print(myFolder.title, myFolder.resourceUri, myFolder.parent , type(myFolder))
            #self.lookupFolders.update({myFolder.resourceUri:myFolder.title})
        print(80*"-") 
        print(RenderTree(rootFolder).by_attr('title'))
        print(80*"-") 
        return
        
    def _getNavFolders(self,folderQuery, parentFolder):
    
        navFolders = {}
        childFolders = {}
        resourceUri = parentFolder.resourceUri
        myParentFolderUri = parentFolder.parentFolderUri

        self.response = self.RMConnection.session.get(folderQuery,allow_redirects=True, verify=False, cookies=self.RMConnection.session.cookies)
        g = rdflib.Graph()
        g.parse(data=self.response.text,format='application/rdf+xml')

        for resourceInfo, p, member in g.triples((None, None,OSLC.ResponseInfo)):
            queryTitle = str(g.value(URIRef(resourceInfo),DCTERMS.title))
        for folder, p, o in g.triples((None,  None, NAV.folder)):
            folderTitle = str(g.value(URIRef(folder),DCTERMS.title))
            folderSubFolders = str(g.value(URIRef(folder),NAV.subfolders))
            #print(f"{folder} {folderTitle} {folderSubFolders}")
            self.lookupFolders.update({str(folder):str(folderTitle)})
            myFolder = RMFolder(folder)
            myFolder.title = str(folderTitle)
            if (folderSubFolders != "None"):
                myFolder.subFolderQuery = str(folderSubFolders)
            myFolder.parent = parentFolder
            myFolder.parentFolderUri = myParentFolderUri
            navFolders.update({str(folder):myFolder})    

            myNewParentFolder = myFolder
            myNewFolderQuery = myFolder.subFolderQuery
            if (myNewParentFolder != None):
                if (myNewFolderQuery != None):
                    childFolders = self._getNavFolders(myNewFolderQuery,myNewParentFolder)
                    #print("ChildFolders: ", len(childFolders))
                    if (len(childFolders) > 0):
                        for childUri,childFolder in childFolders.items():
                            navFolders.update({str(childUri):childFolder})

        return navFolders
    
"""   
class RMComponentAnalysisTool(AnalysisTool):
    def __init__(self, oslcFolderQueryBase=None, configurationContextUri=None):
"""