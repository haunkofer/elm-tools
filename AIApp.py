import rdflib
from rdflib import Graph
from rdflib import Literal
from rdflib import URIRef
#from rdflib import BNode
#from rdflib.namespace import FOAF, XSD, DC, DCTERMS, OWL, RDF, RDFS, TIME, XMLNS, XSD, PROV
from elm_tools._RDFDefinitions import JAZZ_RM, NAV, DCTERMS, RDF, PUBLIC_RM_10
from lxml import etree

import requests
import json
import urllib3
import logging

try:
    from langchain_text_splitters import CharacterTextSplitter
except ImportError:
    # Fallback for older langchain versions
    from langchain.text_splitter import CharacterTextSplitter
#from transformers import T5Tokenizer

# Import the ibm-generative-ai library and local server extension
#from genai.extensions.localserver import CustomModel, LocalLLMServer
#from genai.model import Model
#from genai.schemas import GenerateParams, GenerateResult, TokenizeResult, TokenParams
#from genai.extensions.langchain import LangChainInterface
#from genai.credentials import Credentials
#from genai.prompt_pattern import PromptPattern

#from genai.client import Client
#from genai.credentials import Credentials
#from genai.schema import DecodingMethod, LengthPenalty, TextGenerationParameters, TextGenerationReturnOptions
#from genai.text.generation import DecodingMethod, LengthPenalty, TextGenerationParameters, TextGenerationReturnOptions

#from transformers import T5ForConditionalGeneration, T5Tokenizer



logger = logging.getLogger()
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s', 
                              '%m-%d-%Y %H:%M:%S')
#stdout_handler = logging.StreamHandler(sys.stdout)
#stdout_handler.setLevel(logging.DEBUG)
#stdout_handler.setFormatter(formatter)
file_handler = logging.FileHandler('RMTools.log')
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)
#logger.addHandler(stdout_handler)


def translateSentences(translator,primaryTextString, fromLang, toLang):
    rawDataset = []
    targetRoot = etree.fromstring(primaryTextString)
    
    for element in targetRoot.iter():
        if element.tag == "{http://www.w3.org/1999/xhtml}span":
            pText = ""
            pureText2translate = element.text
            if pureText2translate != None:
                #print(20*"-")
                sentences = pureText2translate.split(". ") # TBD "!","?"
                #print(f"Sentences found: {len(sentences)}")
                i = 0
                for s in sentences:
                    i = i+1
                    #print(f"Sentence: {i}\n")
                    s = s.strip()
                    if s.endswith("."):
                        s = s + " "
                    else:
                        s = s + ". "
                    #print(s)
                    tr = translator(s)
                    pureTranslatedSentence = tr[0]['translation_text']
                    entity = {fromLang : s, toLang: pureTranslatedSentence}
                    rawDataset.append(entity)
                    #print(f"Sentence length: {len(pureTranslatedSentence)} \n{pureTranslatedSentence}")
                    pText = pText + pureTranslatedSentence + " "
                    #print(20*"-")
                #print(f"Full Translated Text (Span): \n{pText}")
                element.text = pText

    return rawDataset        



#@out.capture()
def translateXMLTranslation(myConnection,translator,requirementResourceList,trProgress,trSelection,ptw, ptw_out):
    
    primaryTextList = []
    #logger.info(len(requirementResourceList))
    i=0
    artifactTypes = {}
    
    for requirementResourceUri in requirementResourceList:
        trProgress.value = i
        print(80*"=")
        myConnection.response = myConnection.session.get(requirementResourceUri,allow_redirects=True, verify=False, cookies=myConnection.session.cookies)
        logger.info(f"Reading item {i} from {len(requirementResourceList)} Reading: {requirementResourceUri} with result {myConnection.response.status_code}")
       
        if myConnection.response.status_code == 200:
            g = rdflib.Graph()
            g.parse(data=myConnection.response.text,format='application/rdf+xml')
            
            for resourceUri, p, o in g.triples((None,  None, None)):
                #rawPrimaryText = g.value(URIRef(resourceUri),JAZZ_RM.primaryText)
                primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))
                parentFolder = str(g.value(URIRef(resourceUri),NAV.parent))
                id = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
                title = str(g.value(URIRef(resourceUri),DCTERMS.title))
                artifactSubType =str(g.value(URIRef(resourceUri), RDF.type))
                artifactTypes.update({artifactSubType:0})
                wrappedResource = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.WrapperResource))
                contentType = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.wrappedResourceContentType))
            
            if contentType != "image/png": # Assuming text type for artifact
                text2translate = primaryText
                # NoneType
                if type(text2translate) == "NoneType":
                    #print(len(text2translate))
                    logger.info(f"Warning: Nothing to translate!")
                    pass
                else:
                    #print(f"something else: {text2translate}")
                    #pass
                    if parentFolder == "None":
                        logger.info(parentFolder)
                        pass
                        #translator_de(text2translate)
                    else:
                        print("------ Translate - Primary Text Mode ------")
                        text2translate = primaryText
                        # Do translation
                        translatedText = translateXMLFormatedText(translator,text2translate) # HuggingFace
                        #translatedText = translateXMLFormatedText1(translator,text2translate) # XML
                        #translatedText = translateXMLFormatedText2(translator,text2translate) # XML
                        targetRoot = etree.fromstring(translatedText)
                        translatedPrimaryText = Literal(translatedText)
                        rawTranslatedText = targetRoot.xpath("string()")
                        
                        ptw.value = primaryText
                        ptw_out.value = translatedText
                        trSelection.value=i
                        primaryTextList.append(tuple((primaryText,translatedText)))

                        g.set((URIRef(resourceUri),JAZZ_RM.title,Literal(None)))
                        g.set((URIRef(resourceUri),DCTERMS.description,Literal(rawTranslatedText)))
                        g.set((URIRef(resourceUri),JAZZ_RM.primaryText, translatedPrimaryText))


                        for h in myConnection.response.headers:
                            pass
                            #print(h)
                            etag = myConnection.response.headers['ETag']
                    
                        # Update artifact
                        logger.info(f"ID: {id} Title: {title}")
                        logger.info(f"ArtifactType: {artifactTypes}") #http://jazz.net/ns/rm#Text
                        logger.info(f"ArtifactType wrapped resource: {wrappedResource}") #http://jazz.net/ns/rm#Text
                        logger.info(f"Artifactype wrapperContentType: {contentType}") #http://jazz.net/ns/rm#Text
                        #print(f"Type Primarytext: {type(primaryText)}")
                        #print(f"Length Primarytext: {len(primaryText)}")
                        logger.info(translatedText)
                        logger.info(80*"-")
                        myConnection.session.headers.update({'If-Match': etag})
                        myConnection.session.headers.update({'Content-Type': 'application/rdf+xml'})
                        myConnection.session.headers.update({'Accept':'application/rdf+xml'})
                        myConnection.response = myConnection.session.put(resourceUri, allow_redirects=True, auth=(myConnection.uid,myConnection.pw), data=g.serialize(format='application/rdf+xml',encoding='utf-8'), verify=False, cookies=myConnection.session.cookies)
                        #myConnection.response = myConnection.session.put(resourceUri, allow_redirects=True, auth=(user,pw), data=g.serialize(format='application/rdf+xml',encoding='unicode'), verify=False, cookies=myConnection.session.cookies)
                        
                        logger.info(f"ETAG: {etag}")
                        logger.info(f"PUT Response Status Code: {myConnection.response.status_code}")
                        logger.info(myConnection.response.text)




            
            else:
                logger.info(f"Warning, not a text type: {requirementResourceUri}")
                logger.info(f"WrappedResource: {wrappedResource}")
                logger.info(f"Artifactype wrapperContentType: {contentType}")
        else: # response code != 200
            for h in myConnection.response.headers:
                logger.info(h, myConnection.response.headers[h])
                logger.info(myConnection.response.text)
        i = i+1 # next
        
    return primaryTextList

def translateXMLTranslationBAM(myConnection, translator, requirementResourceList, trProgress, trSelection, ptw, ptw_out):


    primaryTextList = []
    #logger.info(len(requirementResourceList))
    i=0
    artifactTypes = {}
    
    for requirementResourceUri in requirementResourceList:
        trProgress.value = i
        print(80*"=")
        myConnection.response = myConnection.session.get(requirementResourceUri,allow_redirects=True, verify=False, cookies=myConnection.session.cookies)
        logger.info(f"Reading item {i} from {len(requirementResourceList)} Reading: {requirementResourceUri} with result {myConnection.response.status_code}")
       
        if myConnection.response.status_code == 200:
            g = rdflib.Graph()
            g.parse(data=myConnection.response.text,format='application/rdf+xml')
            
            for resourceUri, p, o in g.triples((None,  None, None)):
                #rawPrimaryText = g.value(URIRef(resourceUri),JAZZ_RM.primaryText)
                primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))
                parentFolder = str(g.value(URIRef(resourceUri),NAV.parent))
                id = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
                title = str(g.value(URIRef(resourceUri),DCTERMS.title))
                artifactSubType =str(g.value(URIRef(resourceUri), RDF.type))
                artifactTypes.update({artifactSubType:0})
                wrappedResource = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.WrapperResource))
                contentType = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.wrappedResourceContentType))
            
            if contentType != "image/png": # Assuming text type for artifact
                text2translate = primaryText
                # NoneType
                if type(text2translate) == "NoneType":
                    #print(len(text2translate))
                    logger.info(f"Warning: Nothing to translate!")
                    pass
                else:
                    #print(f"something else: {text2translate}")
                    #pass
                    if parentFolder == "None":
                        logger.info(parentFolder)
                        pass
                        #translator_de(text2translate)
                    else:
                        print("------ Translate - Primary Text Mode ------")
                        text2translate = primaryText
                        # Do translation
                        translatedText = translateXMLFormatedTextBAM(translator, text2translate) # BAM
                        
                        print(f"Output: {translatedText}")
                        #translatedText = translateXMLFormatedText1(translator,text2translate) # XML
                        #translatedText = translateXMLFormatedText2(translator,text2translate) # XML
                        targetRoot = etree.fromstring(translatedText)
                        translatedPrimaryText = Literal(translatedText)
                        rawTranslatedText = targetRoot.xpath("string()")
                        
                        ptw.value = primaryText
                        ptw_out.value = translatedText
                        trSelection.value=i
                        primaryTextList.append(tuple((primaryText,translatedText)))

                        g.set((URIRef(resourceUri),JAZZ_RM.title,Literal(None)))
                        g.set((URIRef(resourceUri),DCTERMS.description,Literal(rawTranslatedText)))
                        g.set((URIRef(resourceUri),JAZZ_RM.primaryText, translatedPrimaryText))


                        for h in myConnection.response.headers:
                            pass
                            #print(h)
                            etag = myConnection.response.headers['ETag']
                    
                        # Update artifact
                        logger.info(f"ID: {id} Title: {title}")
                        logger.info(f"ArtifactType: {artifactTypes}") #http://jazz.net/ns/rm#Text
                        logger.info(f"ArtifactType wrapped resource: {wrappedResource}") #http://jazz.net/ns/rm#Text
                        logger.info(f"Artifactype wrapperContentType: {contentType}") #http://jazz.net/ns/rm#Text
                        #print(f"Type Primarytext: {type(primaryText)}")
                        #print(f"Length Primarytext: {len(primaryText)}")
                        logger.info(translatedText)
                        logger.info(80*"-")
                        myConnection.session.headers.update({'If-Match': etag})
                        myConnection.session.headers.update({'Content-Type': 'application/rdf+xml'})
                        myConnection.session.headers.update({'Accept':'application/rdf+xml'})
                        myConnection.response = myConnection.session.put(resourceUri, allow_redirects=True, auth=(myConnection.uid,myConnection.pw), data=g.serialize(format='application/rdf+xml',encoding='utf-8'), verify=False, cookies=myConnection.session.cookies)
                        #myConnection.response = myConnection.session.put(resourceUri, allow_redirects=True, auth=(user,pw), data=g.serialize(format='application/rdf+xml',encoding='unicode'), verify=False, cookies=myConnection.session.cookies)
                        
                        logger.info(f"ETAG: {etag}")
                        logger.info(f"PUT Response Status Code: {myConnection.response.status_code}")
                        logger.info(myConnection.response.text)
                
            else:
                logger.info(f"Warning, not a text type: {requirementResourceUri}")
                logger.info(f"WrappedResource: {wrappedResource}")
                logger.info(f"Artifactype wrapperContentType: {contentType}")
        else: # response code != 200
            for h in myConnection.response.headers:
                logger.info(h, myConnection.response.headers[h])
                logger.info(myConnection.response.text)
        i = i+1 # next
        
    return primaryTextList

def translateXMLFormatedTextBAM(translator, primaryTextString):

    #print(primaryTextString)
    targetRoot = etree.fromstring(primaryTextString)

    promptTemplate = """
        Translate from {{input_language}} to {{output_language}}: {{mySentence}}
    """
    #prompt = PromptPattern.from_str(promptTemplate)
    #prompt.sub("input_language", "English").sub("output_language", "German").sub("input_text", )
    
    for element in targetRoot.iter():
        #logger.info(element)
        if element.tag == "{http://www.w3.org/1999/xhtml}span":
            pText = ""
            print(20*"=")
            #print(f"Element Tag: {element.tag}")
            #print(f"Element Text: {element.text}")
            #print(f"Element Text Length: {len(element.text)}")
            #print(f"Element Text to translate: \n{element.text}")
            pureText2translate = element.text
            if pureText2translate != None:
                #print(20*"-")
                output = translator.translate(pureText2translate)
                #output = output.strip()
                #output = output.lstrip("Output:")
                #output = output.lstrip("Ausgabe:")
                #output = output.strip()
                element.text = output

    newPrimaryText = etree.tostring(targetRoot, encoding='unicode', method='xml', pretty_print=True) # return an XML string
    #print(newPrimaryText)
    return newPrimaryText




def translateXMLFormatedText(translator, primaryTextString):
    #print(primaryTextString)
    targetRoot = etree.fromstring(primaryTextString)
    
    for element in targetRoot.iter():
        #logger.info(element)
        if element.tag == "{http://www.w3.org/1999/xhtml}span":
            pText = ""
            print(20*"=")
            print(f"Element Tag: {element.tag}")
            print(f"Element Text: {element.text}")
            #print(f"Element Text Length: {len(element.text)}")
            #print(f"Element Text to translate: \n{element.text}")
            pureText2translate = element.text
            if pureText2translate != None:
                #print(20*"-")
                tr = translator(pureText2translate)
                pureTranslatedSentence = tr[0]['translation_text']
                element.text = pureTranslatedSentence

    newPrimaryText = etree.tostring(targetRoot, encoding='unicode', method='xml', pretty_print=True) # return an XML string
    return newPrimaryText



def translateXMLFormatedText1(translator, primaryTextString):
    #print(primaryTextString)
    targetRoot = etree.fromstring(primaryTextString)
    
    for element in targetRoot.iter():
        print(element)
        if element.tag == "{http://www.w3.org/1999/xhtml}span":
            pText = ""
            print(20*"=")
            print(f"Element Tag: {element.tag}")
            print(f"Element Tag: {element.text}")
            
            #print(f"Element Text Length: {len(element.text)}")
            #print(f"Element Text to translate: \n{element.text}")
            pureText2translate = element.text
            if pureText2translate != None:
                #print(20*"-")
                sentences = pureText2translate.split(". ") # TBD "!","?"
                #print(f"Sentences found: {len(sentences)}")
                i = 0
                for s in sentences:
                    i = i+1
                    #print(f"Sentence: {i}\n")
                    if s.endswith("."):
                        s = s + " "
                        pass
                    else:
                        s = s + "."
                        pass
                    #print(s)
                    tr = translator(s)
                    pureTranslatedSentence = tr[0]['translation_text']
                    #print(f"Sentence length: {len(pureTranslatedSentence)} \n{pureTranslatedSentence}")
                    pText = pText + pureTranslatedSentence + " "
                    #print(20*"-")
                #print(f"Full Translated Text (Span): \n{pText}")
                element.text = pText

    newPrimaryText = etree.tostring(targetRoot, encoding='unicode', method='xml', pretty_print=True) # return an XML string
    return newPrimaryText

#@out.capture()
def translateXMLFormatedText2(translator, primaryTextString):
    #print(primaryTextString)
    targetRoot = etree.fromstring(primaryTextString)
    #print(len(targetRoot))
    for element in targetRoot.iter():
        #print(element)
        if (element.tag == "{http://www.w3.org/1999/xhtml}div") or (element.tag == "{http://www.w3.org/1999/xhtml}span"):
            pText = ""
            #print(20*"=")
            #print(f"Element Tag: {element.tag}")
            #print(f"Element Text: {element.text}")
            
            #print(f"Element Text Length: {len(element.text)}")
            #print(f"Element Text to translate: \n{element.text}")
            pureText2translate = element.text
            if pureText2translate != None:
                #print(20*"-")
                sentences = pureText2translate.split(". ") # TBD "!","?"
                #print(f"Sentences found: {len(sentences)}")
                i = 0
                for s in sentences:
                    #print(f"Sentence: {i}\n{s}")
                    s = s.strip()
                    if s.endswith("."):
                        s = s + " "
                        pass
                    else:
                        s = s + "."
                        pass
                    #print(s)
                    tr = translator(s)
                    pureTranslatedSentence = tr[0]['translation_text']
                    #print(f"Sentence length: {len(pureTranslatedSentence)} \n{pureTranslatedSentence}")
                    pText = pText + pureTranslatedSentence + " "
                    #print(20*"-")
                    i = i+1
                #print(f"Full Translated Text (Span): \n{pText}")
                element.text = pText

    newPrimaryText = etree.tostring(targetRoot, encoding='unicode', method='xml', pretty_print=True) # return an XML string
    return newPrimaryText        







def translate():
    rawTrainingDataset = []
    
    #print(len(myRMTool.requirementResources))
    i=0
    artifactTypes = {}
    verbose = False
    titleMode = False
    primaryTextMode = True
    prepareTraingDataMode = False
    
    #for requirementResourceUri in short_requirementsList:
    for requirementResourceUri in myRMTool.requirementResources:
        i = i+1
        print(80*"=")
        myConnection.response = myConnection.session.get(requirementResourceUri,allow_redirects=True, verify=False, cookies=myConnection.session.cookies)
        print(f"Reading item {i} from {len(myRMTool.requirementResources)} Reading: {requirementResourceUri} with result {myConnection.response.status_code}")
       
        if myConnection.response.status_code == 200:
            g = rdflib.Graph()
            for h in myConnection.response.headers:
                if verbose:
                    print(h, myConnection.response.headers[h])
            g.parse(data=myConnection.response.text,format='application/rdf+xml')
            if verbose:
                print(f"Length: {len(g)}")
            for resourceUri, p, o in g.triples((None,  None, None)):
                if verbose:
                    print(f"{resourceUri} {p} {o}")
                #rawPrimaryText = g.value(URIRef(resourceUri),JAZZ_RM.primaryText)
                primaryText = str(g.value(URIRef(resourceUri),JAZZ_RM.primaryText))
                parentFolder = str(g.value(URIRef(resourceUri),NAV.parent))
                id = str(g.value(URIRef(resourceUri),DCTERMS.identifier))
                title = str(g.value(URIRef(resourceUri),DCTERMS.title))
                artifactSubType =str(g.value(URIRef(resourceUri), RDF.type))
                artifactTypes.update({artifactSubType:0})
                wrappedResource = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.WrapperResource))
                contentType = str(g.value(URIRef(resourceUri), PUBLIC_RM_10.wrappedResourceContentType))
                #http://www.ibm.com/xmlns/rm/public/1.0/wrappedResourceContentType image/png
            if verbose:
                print(f"ID: {id} Title: {title}")
                print(f"ArtifactType: {artifactTypes}") #http://jazz.net/ns/rm#Text
                print(f"ArtifactType wrapped resource: {wrappedResource}") #http://jazz.net/ns/rm#Text
                print(f"Artifactype wrapperContentType: {contentType}") #http://jazz.net/ns/rm#Text
                
                print(f"Type Primarytext: {type(primaryText)}")
                print(f"Length Primarytext: {len(primaryText)}")
                print(f"Original Primary Text:\n{primaryText}")
                #print()
                #print(f"Type rawPrimarytext: {type(rawPrimaryText)}")
                #print(f"Length rawPrimarytext: {len(rawPrimaryText)}")
                #print(rawPrimaryText)
                #print()
                #print(parentFolder)
    
            if contentType != "image/png": # Assuming text type for artifact
                text2translate = primaryText
                # NoneType
                if type(text2translate) == "NoneType":
                    #print(len(text2translate))
                    print(f"Warning: Nothing to translate!")
                    pass
                else:
                    #print(f"something else: {text2translate}")
                    #pass
                    if parentFolder == "None":
                        #print(parentFolder)
                        pass
                        #translator_de(text2translate)
                    else:
                        #print(f"Folder: {parentFolder}")
    
                        if titleMode:
                            print("------ Translate - Title ------")
                            # Title -> Description
                            text2translate = title
                            print(f"Translate: {text2translate}")
                            myTranslation = (translator(text2translate))
                            print(type(myTranslation))
                            print(type(myTranslation[0]))
                            myNewText = myTranslation[0]
                            print(myNewText['translation_text'])
                            translatedText = myNewText['translation_text']
                            myDescription = Literal(translatedText, datatype= RDF.XMLLiteral)
                            g.set((resourceUri,DCTERMS.description,myDescription))
                        
                        # Primary Text
                        if primaryTextMode:
                            print("------ Translate - Primary Text Mode ------")
                            text2translate = primaryText
                            translatedText = translateXMLFormatedText(text2translate) # XML
                            targetRoot = etree.fromstring(translatedText)
                            print(targetRoot.xpath("string()"))
                            rawTranslatedText = targetRoot.xpath("string()")
                            #translatedPrimaryText = Literal(translatedText, datatype=RDF.XMLLiteral)
                            translatedPrimaryText = Literal(translatedText)
                            if verbose:
                                print("------ Translate - PrimaryText ------")
                                print(f"Translate: {text2translate}")
                                #translatedPrimaryText = Literal(translatedText)
                                print(f"The translated Text: \n{translatedText}")
                                print(f"The translated Text (Literal): \n{translatedPrimaryText}")
                            g.set((URIRef(resourceUri),JAZZ_RM.title,Literal(None)))
                            g.set((URIRef(resourceUri),DCTERMS.description,Literal(rawTranslatedText)))
                            g.set((URIRef(resourceUri),JAZZ_RM.primaryText, translatedPrimaryText))
    
                        # Generate training data only
                        if prepareTraingDataMode:
                            text2translate = primaryText
                            fromLang = "en"
                            toLang = "de"
                            sentencesFromArtifact = translateSentences(text2translate,fromLang, toLang)
                            rawTrainingDataset = rawTrainingDataset + sentencesFromArtifact
                            if verbose:
                                print("------ Translate - PrimaryText Traing Dataset ------")
                                print(f"Translate: {text2translate}")
                                print(f"The translated Text: \n{sentencesFromArtifact}")
                                
                    #print(80*"-")
                
                #Now Do the update
                # Just for Now, tbd
                prepareTraingDataMode = False
                if prepareTraingDataMode:
                    #print()
                    pass
                else:
                    for h in myConnection.response.headers:
                        pass
                        #print(h)
                    etag = myConnection.response.headers['ETag']
                    
                    # Update artifact
                    print(f"ID: {id} Title: {title}")
                    print(f"ArtifactType: {artifactTypes}") #http://jazz.net/ns/rm#Text
                    print(f"ArtifactType wrapped resource: {wrappedResource}") #http://jazz.net/ns/rm#Text
                    print(f"Artifactype wrapperContentType: {contentType}") #http://jazz.net/ns/rm#Text
                    #print(f"Type Primarytext: {type(primaryText)}")
                    #print(f"Length Primarytext: {len(primaryText)}")
                    print(translatedText)
                    print(80*"-")
                    myConnection.session.headers.update({'If-Match': etag})
                    myConnection.session.headers.update({'Content-Type': 'application/rdf+xml'})
                    myConnection.session.headers.update({'Accept':'application/rdf+xml'})
                    myConnection.response = myConnection.session.put(resourceUri, allow_redirects=True, auth=(user,pw), data=g.serialize(format='application/rdf+xml',encoding='utf-8'), verify=False, cookies=myConnection.session.cookies)
                    #myConnection.response = myConnection.session.put(resourceUri, allow_redirects=True, auth=(user,pw), data=g.serialize(format='application/rdf+xml',encoding='unicode'), verify=False, cookies=myConnection.session.cookies)
                    
                    print(f"ETAG: {etag}")
                    print(f"PUT Response Status Code: {myConnection.response.status_code}")
                    print(myConnection.response.text)
                
            else:
                print(f"Warning, not a text type: {requirementResourceUri}")
                print(f"WrappedResource: {wrappedResource}")
                print(f"Artifactype wrapperContentType: {contentType}")
                #for h in myConnection.response.headers:
                #    print(h, myConnection.response.headers[h])
                #print(myConnection.response.text)
        else: # response code != 200
            for h in myConnection.response.headers:
                print(h, myConnection.response.headers[h])
                print(myConnection.response.text)
# Translators


class LocalOllamaTranslator:
    def __init__(self, input, llm, params, inputLanguage=None,outputLanguage=None):
        # Note: for translations other then english to german, other models may be needed
        self.outputString = ""
        #self.model_id = "llama3.1"
        self.stop_sequences=["\n\n"]
        self.num_ctx=1024
        self.temperature = 0.3
        self.repetition_penalty=1.2
        self.top_k = 50
        self.top_p = float(0.8)
        self.keep_alive = -1 # True
        self.num_predict = 1024

        self.llm = llm
        
        self.instruction = "Translate from englisch to german: "
        #self.credentials = credentials
        #self.modelId = modelId
        self.inputString = input
        
        if inputLanguage is None:
            self.inputLanguage = "English"
        else:
            self.inputLanguage = inputLanguage

        if inputLanguage is None:
            self.outputLanguage = "German"
        else:
            self.outputLanguage = outputLanguage
            
        self.instruction = "Translate from " + self.inputLanguage + " to " + self.outputLanguage + ":"
        
        #langchain v0.2

    def translate(self, input):
        self.inputString = input
        messages = [
            ("system", "You are a helpful translator. Translate the user sentence to German."),
            #("system", "You are a helpful translator. Translate the user sentence to French."),
            #("human", text2translate_de),
            ("human", self.inputString)
            #("human",fullText)
            #('human','The control computer shall be capable of operating in a normal office environment using normal office power supply. Uninterruptible Power Supply; the control computer shall include a UPS of at least 4 hours.'),
        ]
        myResponse = self.llm.invoke(messages)
        self.outputString = myResponse.content
        return self.outputString

#BAMTranslator_google_falcon_40b_8lang_instruct
#BAMTranslator_ibm_falcon_40b_8lang_instruct
class BAMTranslator_ibm_falcon_40b_8lang_instruct:
    def __init__(self, input, client, params, inputLanguage=None,outputLanguage=None):
        #self.server = LocalLLMServer(models=[FlanT5Model])
        # Note: for translations other then english to german, other models may be needed
        #self.model_id = 'google/flan-ul2'
        self.model_id = 'ibm/falcon-40b-8lang-instruct'
        self.instruction = "Translate from englisch to german: "
        #self.credentials = credentials
        #self.modelId = modelId
        self.inputString = input
        
        if inputLanguage is None:
            self.inputLanguage = "English"
        else:
            self.inputLanguage = inputLanguage

        if inputLanguage is None:
            self.outputLanguage = "German"
        else:
            self.outputLanguage = outputLanguage
            
        self.instruction = "Translate from " + self.inputLanguage + " to " + self.outputLanguage + ":"
        self.params=params
        
        
        
        # Instantiate parameters for text generation
        #self.params = TextGenerationParameters(max_new_tokens=50,
        #                                       return_options=TextGenerationReturnOptions(
        #                                       # if ordered is False, you can use return_options to retrieve the corresponding prompt
        #                                            input_text=False,
         #                                       ),
         #                                   )

         # Instantiate a model proxy object to send your requests
        #self.model = Model(self.modelId, params=self.params, credentials=self.credentials)
        #self.client = Client(credentials=Credentials.from_env())
        self.client = client
        
    def translate(self, input):
        #self.inputString = input
        #self.prompts=[]
        #self.response=[]
        #self.prompt = PromptPattern.from_str(self.systemPrompt)
        #self.prompt.sub("input_language", self.inputLanguage).sub("output_language", self.outputLanguage).sub("mySentence", self.inputString )
        #print(self.prompt)
        #self.prompts.append(self.prompt)
        #self.response= self.model.generate(self.prompts)
        #print(f"Input token count: {self.response[0].input_token_count}")
        #print(f"Generated token count:: {self.response[0].generated_token_count}")
        #print(f"Stop reason: {self.response[0].stop_reason}")
        #print(f"Number of responses: {len(self.response)} - Number of prompts: {len(self.prompts)}")
        #output = self.response[len(self.response)-1].generated_text
        mySentences = [self.instruction + input]
        #myData={'examples': [], 'instruction': 'translate from englisch to german', 'input_prefix': 'Input:', 'output_prefix': 'Output:'}
        [myResponse]=self.client.text.generation.create(
            model_id=self.model_id,
            #data=myData,
            #prompt_id=prompt_id,
            inputs=mySentences,
            # set to ordered to True if you need results in the same order as prompts
            #execution_options={"ordered": False},
            parameters=self.params
        )
        #print(type(myResponse))
        #print(myResponse)
        #print(len(myResponse))
        #print(myResponse.results)
        print(myResponse.results[0].generated_text)
        output = myResponse.results[0].generated_text
        #output = output.strip()
        #output = output.lstrip("Output:")
        #output = output.lstrip("Ausgabe:")
        #output = output.strip()
        #output = self.response[len(self.response)-1].generated_text
        
        return output

class BAMTranslator_google_flan_ul2:
    def __init__(self, input, client, params, inputLanguage=None,outputLanguage=None):
        #self.server = LocalLLMServer(models=[FlanT5Model])
        # Note: for translations other then english to german, other models may be needed
        self.model_id = 'google/flan-ul2'
        self.instruction = "Translate from englisch to german: "
        #self.credentials = credentials
        #self.modelId = modelId
        self.inputString = input
        
        if inputLanguage is None:
            self.inputLanguage = "English"
        else:
            self.inputLanguage = inputLanguage

        if inputLanguage is None:
            self.outputLanguage = "German"
        else:
            self.outputLanguage = outputLanguage
            
        self.instruction = "Translate from " + self.inputLanguage + " to " + self.outputLanguage + ":"
        self.params=params
        
        
        # Instantiate parameters for text generation
        #self.params = TextGenerationParameters(max_new_tokens=50,
        #                                       return_options=TextGenerationReturnOptions(
        #                                       # if ordered is False, you can use return_options to retrieve the corresponding prompt
        #                                            input_text=False,
         #                                       ),
         #                                   )

         # Instantiate a model proxy object to send your requests
        #self.model = Model(self.modelId, params=self.params, credentials=self.credentials)
        #self.client = Client(credentials=Credentials.from_env())
        self.client = client
        
    def translate(self, input):
        #self.inputString = input
        #self.prompts=[]
        #self.response=[]
        #self.prompt = PromptPattern.from_str(self.systemPrompt)
        #self.prompt.sub("input_language", self.inputLanguage).sub("output_language", self.outputLanguage).sub("mySentence", self.inputString )
        #print(self.prompt)
        #self.prompts.append(self.prompt)
        #self.response= self.model.generate(self.prompts)
        #print(f"Input token count: {self.response[0].input_token_count}")
        #print(f"Generated token count:: {self.response[0].generated_token_count}")
        #print(f"Stop reason: {self.response[0].stop_reason}")
        #print(f"Number of responses: {len(self.response)} - Number of prompts: {len(self.prompts)}")
        #output = self.response[len(self.response)-1].generated_text
        mySentences = [self.instruction + input]
        #myData={'examples': [], 'instruction': 'translate from englisch to german', 'input_prefix': 'Input:', 'output_prefix': 'Output:'}
        [myResponse]=self.client.text.generation.create(
            model_id=self.model_id,
            #data=myData,
            #prompt_id=prompt_id,
            inputs=mySentences,
            # set to ordered to True if you need results in the same order as prompts
            #execution_options={"ordered": False},
            parameters=self.params
        )
        #print(type(myResponse))
        #print(myResponse)
        #print(len(myResponse))
        #print(myResponse.results)
        print(myResponse.results[0].generated_text)
        output = myResponse.results[0].generated_text
        #output = output.strip()
        #output = output.lstrip("Output:")
        #output = output.lstrip("Ausgabe:")
        #output = output.strip()
        #output = self.response[len(self.response)-1].generated_text
        
        return output
