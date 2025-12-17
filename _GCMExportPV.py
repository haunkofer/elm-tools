class PVRowElement:
    def __init__(self):
        self.rowNumber = 0
        self.parentRowNumber = 0
        self.uniqueId = "" # for pv
        self.uniqueName = "" # for pv
        self.visibleName = "" # for pv
        self.typePv = "" # for pv, e.g. GC:Component
        self.variationType = ""
        self.parentUniqueId = ""
        self.parentUniqueName = ""
        self.parentVisibleName = ""
        self.parentTypePv = ""
        self.description = ""
        self.classPv = ""
        self.level = ""
        self.relations = ""
        self.restriction = ""
        self.constraint = ""
        self.row = {
            #"Unique ID" : self.uniqueId,
            "Unique Name" : self.uniqueName,
            "Visible Name" : self.visibleName,
            "Type" : self.typePv,
            "Variation Type" : self.variationType,
            #"Parent Unique ID" : self.parentUniqueId,
            "Parent Unique Name" : self.parentUniqueName,
            "Parent Visible Name" : self.parentVisibleName,
            #"ParentType" : self.parentTypePv,
            "Description" : self.description,
            "Class" : self.classPv,
            #"Level" : self.level,
            "Relations" : self.relations,
            "Restriction" : self.restriction,
            "Constraint" : self.constraint
        }