class SCMProjectArea:
    def __init__(self, serviceProviderUri): # def __init__(self,name,hostUri,projectAreaId):
        self.hostUri = "" # hostUri # "https://rb-alm-12-d.de.bosch.com"
        self.name = "" #str(name) # e.g. "BEG OX-004558 Modularer Feature Baukasten (GC)
        #self.projectAreaUri = hostUri + "/gc/process/project-areas/" + projectAreaId # e.g. "https://rb-alm-02-t3.de.bosch.com/gc/process/project-areas/_rYgwYKPmEemBOr27eOttwg"
        self.projectAreaId = "" # projectAreaId # e.g. "_rYgwYKPmEemBOr27eOttwg"
        #self.SCMcomponentCreationFactoryUri = self.hostUri +  "/gc/component?x-gc-project-id=" + self.projectAreaId # "https://rb-alm-12-d.de.bosch.com/gc/component?x-gc-project-id=_rYgwYKPmEemBOr27eOttwg"
        self.serviceProviderUri = str(serviceProviderUri)
    def __str__(self):
        # do some useful things with label
        return self.name       
    def about():
        print(self.name, type(self.name))
        print(self.hostUri, type(self.hostUri))
        #print(self.SCMcomponentCreationFactoryUri, type(self.SCMcomponentCreationFactoryUri))
        print(self.serviceProviderUri, type(self.serviceProviderUri))