import rdflib
from rdflib import Graph
from rdflib import Literal
from rdflib import RDF
from rdflib import RDFS
from rdflib import URIRef
from rdflib import BNode
from rdflib.namespace import FOAF, XSD, DC, DCTERMS, OWL, RDF, RDFS, TIME, XMLNS, XSD, PROV


### Define Namespaces
OSLC = rdflib.Namespace('http://open-services.net/ns/core#')
OSLC_ACC = rdflib.Namespace('http://open-services.net/ns/acc#')
ACP = rdflib.Namespace('http://jazz.net/ns/acp#')
ACC = rdflib.Namespace('http://open-services.net/ns/acc#')

OSLC_CONFIG = rdflib.Namespace('http://open-services.net/ns/config#')
OSLC_CONFIG_EXT = rdflib.Namespace('http://open-services.net/ns/config_ext#')
PROCESS = rdflib.Namespace('http://jazz.net/ns/process#')
OSLC_AUTO = rdflib.Namespace('http://open-services.net/ns/auto#')
OSLC_DISC = rdflib.Namespace('http://open-services.net/xmlns/discovery/1.0/')
DCTERMS = rdflib.Namespace('http://purl.org/dc/terms/')
RDF = rdflib.Namespace('http://www.w3.org/1999/02/22-rdf-syntax-ns#')
RDFS = rdflib.Namespace('http://www.w3.org/2000/01/rdf-schema#')
### GCM
GC_PART =  rdflib.Namespace('https://rb-alm-02-t3.de.bosch.com/gc/part/')
#
PROV = rdflib.Namespace('http://www.w3.org/ns/prov#')
LDP = rdflib.Namespace('http://www.w3.org/ns/ldp#')
PROCESS = rdflib.Namespace('http://jazz.net/ns/process#')
OWL = rdflib.Namespace('http://www.w3.org/2002/07/owl#')

#CONFIG_EXT = rdflib.Namespace('http://jazz.net/ns/config_ext#')
### RM
RM = rdflib.Namespace('http://www.ibm.com/xmlns/rdm/rdf/')
RMTYPES=rdflib.Namespace("http://www.ibm.com/xmlns/rdm/types/")
NAV = rdflib.Namespace('http://jazz.net/ns/rm/navigation#')
CALM = rdflib.Namespace('http://jazz.net/xmlns/prod/jazz/calm/1.0/')
OSLC_RM = rdflib.Namespace('http://open-services.net/ns/rm#')
PUBLIC_RM_10 = rdflib.Namespace('http://www.ibm.com/xmlns/rm/public/1.0/')
RM_ACC = rdflib.Namespace('http://open-services.net/ns/core/acc#')
DNG_TASK = rdflib.Namespace('http://jazz.net/ns/rm/dng/task#')
J_0 = rdflib.Namespace('https://acme.example.com/rm/attribute#')
J1_RM = rdflib.Namespace('http://jazz.net/ns/rm/dng/module#')
JAZZ_RM = rdflib.Namespace('http://jazz.net/ns/rm#')
JAZZ_RM_DNG_VIEW = rdflib.Namespace('http://jazz.net/ns/rm/dng/view#')

# QM
OSLC_QM = rdflib.Namespace('http://open-services.net/ns/qm#')

# CM
OSLC_CM = rdflib.Namespace('http://open-services.net/ns/cm#')
OSLC_SCM = rdflib.Namespace('http://open-services.net/xmlns/scm/1.0/')
OSLC_CM_10 = rdflib.Namespace('http://open-services.net/xmlns/cm/1.0/') # cmServiceProviders
RTC_CM = rdflib.Namespace('http://open-services.net/ns/cm#')
JFS_PROC = rdflib.Namespace('http://jazz.net/xmlns/prod/jazz/process/1.0/')
JAZZ_DISC = rdflib.Namespace("http://jazz.net/ns/discovery#")
OSLC_CMX = rdflib.Namespace("http://open-services.net/ns/cm-x#")
OSLC_PL=rdflib.Namespace("http://open-services.net/ns/pl#")

# AM
OSLC_AM = rdflib.Namespace('http://open-services.net/ns/am#')

# LQE
LQE = rdflib.Namespace('http://jazz.net/ns/lqe#')
TRS = rdflib.Namespace('http://jazz.net/ns/trs#')
TRS2 = rdflib.Namespace('http://open-services.net/ns/core/trs#')
SKOS = rdflib.Namespace('http://www.w3.org/2004/02/skos/core#')

# JFS
JFS_PROC = rdflib.Namespace('http://jazz.net/xmlns/prod/jazz/process/1.0/')
JFS = rdflib.Namespace('http://jazz.net/xmlns/prod/jazz/jfs/1.0/')
JD = rdflib.Namespace('http://jazz.net/xmlns/prod/jazz/discovery/1.0/')
JDB = rdflib.Namespace('http://jazz.net/xmlns/prod/jazz/dashboard/1.0/')
JP06 = rdflib.Namespace('http://jazz.net/xmlns/prod/jazz/process/0.6/')
JP = rdflib.Namespace('http://jazz.net/xmlns/prod/jazz/process/1.0/')
JTP = rdflib.Namespace('http://jazz.net/xmlns/prod/jazz/jtp/0.6/')
JU = rdflib.Namespace('http://jazz.net/ns/ui#')


