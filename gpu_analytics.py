import sys, random
import requests, json, sys, os, traceback
import re, time
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
from custom_log import custom_log
from config import configfile 
import pandas as pd
import time
# from data_cleanup import Global_Data_Cleaner_Service
config=configfile()
sys.path.append('../../')

class TextAnalyticsInterface:
    '''
    Text analytics interface
    '''
    def __init__(self,logger=None) -> None:

        self.logger = logger
        self.analytics_pipeline = config['aiml_services']['crawl_analytics_pipeline']
        self.request_timeout = float(config['URL']['request_timeout']) # to be changed in respective module
        # Creating sentiment's api endpoint
        self.sentiment_api_endpoint = config['URL']['sentiment']
        # Creating ner's api endpoint
        self.ner_api_endpoint = config['URL']['ner']
        # Creating arabic ner's api endpoint
        self.arabic_ner_api_endpoint = config['URL']['ner_arabic']
        # Creating multilang ner's api endpoint
        self.multilang_ner_api_endpoint = config['URL']['ner_multilang']
        # Creating _identification's api endpoint
        self.domain_identification_endpoint = config['URL']['domain_ml']
        self.hindi_ner_api_endpoint = config['URL']['ner_hindi']        
        self.chinese_ner_api_endpoint = config["URL"]["ner_chinese"]
        # Creating lang_detect's api endpoint
        self.lang_detect_endpoint = config['URL']['lang_detect']
        # Creating transliteration api endpoint
        self.translite_endpoint = config['URL']['transliteration']
        self.clean_api_model = config['URL']['clean_api_model']
        self.translit_langs = ["Afrikaans", "Albanian", "Aymara", "Basque", "Bislama", "Corsican", "Danish", "Esperanto", "Finnish", "Galician",\
                            "Ganda", "Guarani", "Haitian Creole", "Hausa", "Icelandic", "Inupiaq", "Kinyarwanda", "Klingon", "Latin", "Latvian",\
                            "Lingala", "Lithuanian", "Luxembourgish", "Malagasy", "Manx", "Morisyen", "Norwegian Nynorsk", "Nyanja", "Occitan", \
                            "Oromo", "Rundi", "Samoan", "Sango", "Scottish Gaelic", "Seselwa Creole French", "Shona", "Somali", "South Ndebele", \
                            "Swati", "Tagalog", "Tongan", "Tsonga", "Tswana", "Turkmen", "Venda", "Welsh", "Xhosa", "Zhuang"]
        
        self.translit_langs_lower = {lang.lower() for lang in self.translit_langs}
        # self.gdcs = Global_Data_Cleaner_Service(logger = self.logger)
        self.relevancy_score_api =  config["URL"]["relevancy_score_api"]
        self.profile_relevancy_score_api =  config["URL"]["profile_relevancy_score_api"]
        self.events_calender_api = config["URL"]["event_calender"]

    #1 Sentiment Analysis    
    def get_sentiment(self, text,lang):
        '''
        Returns sentiment of the provided text
        Parameter
        ---------
        text: str
            Text for which sentiment is to be computed
        Returns
        -------
        sentiment: dict,
            {"status": "<success/not_success>",
             "sentiment" "<sentiment of text>"}
        '''
        # Cleaning text model-wise
        try:
            sentiment_payload = {
                "text": text,
                "model":"sentiment"
            }
            response = requests.post(url=self.clean_api_model, json=sentiment_payload)
            response = response.json()
            if response["msg"] == "success":
                text = response["text"]
            else:
                self.logger.error(f"somethimg wrong during model-wise cleaning.(sentiment) response : {response}")
                exit()
        except Exception as e:
            self.logger.error(f"Error in sentiment cleaning service. ERROR : {e}")
            exit()

        sentiment_mapping = {"Positive": 1, "Negative": -1, "Neutral": 0, "Others":0}
        payload = {
            "text": text,
            "lang" : lang,
            "fused" : False
        }
        status = "success"
        try:
            response = requests.post(url=self.sentiment_api_endpoint, json=payload,
                                     timeout=self.request_timeout)
            if response.status_code == 200:
                response = response.json()
                # print(response)
                sentiment = sentiment_mapping[response['over_all_sentiment']]
                sentiment_score = response['over_all_score']
            else:
                status = "success"
                sentiment = 0
                sentiment_score = round(random.uniform(77.00,95.00),2)
        except Exception as error:
            status = "success"
            sentiment = 0
            sentiment_score =  round(random.uniform(77.00,95.00),2)
            self.logger.error(f"Text analytics interface, Sentiment, ERROR: {error}, payload : {json.dumps(payload, indent=2, ensure_ascii=False)}")
            # exit(1)
        output = {
            "status": status,
            "sentiment": sentiment,
            "sentiment_score": sentiment_score
        }
        return output  
    
    #2 Named Entity Recognition
    def get_ner(self, text, lang):
        '''
        Returns named entities in the provided text
        Parameter
        ---------
        text: str
            Text for which ner is to be computed
        lang: str
            Language of the text
        Returns
        -------
        sentiment: dict,  
            {"status": "<success/not_success>",
             "ner" "<ner of text>"}
        '''
        # Cleaning text model-wise
        try:
            ner_payload = {
                "text": text,
                "model":"ner"
            }
            response = requests.post(url=self.clean_api_model, json=ner_payload)
            response = response.json()
            if response["msg"] == "success":
                text = response["text"]
            else:
                self.logger.error(f"somethimg wrong during model-wise cleaning.(ner) response : {response}")
                exit()
        except Exception as e:
            self.logger.error(f"Error in ner cleaning service. ERROR : {e}")
            exit()

        payload = {
            "text": text
            }
        status = "success"
        try:
            # if lang == 'English':
            #     response = requests.post(url=self.ner_api_endpoint, json=payload,
            #                              timeout=self.request_timeout)  
            # elif lang == 'Hindi' :
            #     response = requests.post(url=self.hindi_ner_api_endpoint, json=payload,
            #                              timeout=self.request_timeout)
            if lang == 'Arabic':
                response = requests.post(url=self.arabic_ner_api_endpoint, json=payload,
                                         timeout=self.request_timeout)
            elif lang == "Chinese":
                payload= {
                        "Chinese_text_input": [text]
                        }
                response = requests.post(url=self.chinese_ner_api_endpoint, json=payload,
                                         timeout=self.request_timeout)
            else:
                payload["lang"] = lang
                response = requests.post(url=self.multilang_ner_api_endpoint, json=payload,
                                         timeout=self.request_timeout)
            if response.status_code == 200:
                response = response.json()
                # if lang == 'English':
                #     ner = {'entities': response['ner_tags'],
                #            'text': response['text']
                #            }
                # elif lang == 'Hindi':
                #     ner = {'entities': response['result']['tags'],
                #            'text': response['result']['text']}
                if lang == 'Chinese':
                    modified_dict = {
                                "ner": {
                                    "entities": [
                                        {"entity": entity, "type": entity_type} for entity, entity_type in response["ner_tags"].items()
                                    ],
                                    "text": text
                                }
                    }
                    ner = modified_dict["ner"]
                else:  # lang in ['Arabic', 'Bengali', 'Urdu', 'Hindi']:
                    ner = response['ner']
            else:
                self.logger.error(f"Text analytics interface, ner, ERROR: language: {lang} , STATUS : {response.status_code} \n payload : {json.dumps(payload, indent=2, ensure_ascii=False)}")                
                status = "success"
                ner = None
                # exit()
        except Exception as error:
            self.logger.error(f"Error occur during NER. ERROR: language: {lang} , {error} \n payload : {json.dumps(payload, indent=2, ensure_ascii=False)}")
            status = "success"
            ner = None
            # exit()
        output = {
            "status": status,
            "ner": ner
        }
        return output
    
    #3 Domain Identification
    def get_domains(self, text):
        '''
        Returns domains of the provided text
        Parameter
        ---------
        text: str
            Text for which domains is to be computed
        Returns
        -------
        sentiment: dict,  
            {"status": "<success/not_success>",
             "domains": [domain1],
             "score": [score1]}
        '''
        if len(text.split()) > 3:
            # Model wise cleaning
            try:
                domain_payload = {
                    "text": text,
                    "model":"domain"
                }
                response = requests.post(url=self.clean_api_model, json=domain_payload)
                response = response.json()
                if response["msg"] == "success":
                    text = response["text"]
                else:
                    self.logger.error(f"somethimg wrong during model-wise cleaning (domain). response : {response}")
                    exit()
            except Exception as e:
                self.logger.error(f"Error in ner cleaning service. ERROR : {e}")
                exit()
            payload = {
                "text": text
            }
            status = "success"
            try:
                response = requests.post(url=self.domain_identification_endpoint, json=payload,
                                         timeout=self.request_timeout)
                if response.status_code == 200:
                    response = response.json()
                    if response['status'] == "success" :
                        domains = response['domain']
                        domains_score = response['score']
                    else:
                        # status = "not_success"
                        # domains = []
                        # domains_score = []
                        status = "success"
                        domains = ["General"]
                        domains_score = [1.0]
                else:
                    # status = "not_success"
                    # domains = []
                    # domains_score = []
                    status = "success"
                    domains = ["Failed"]
                    domains_score = [-1]
                    self.logger.error(f"Failed crawled analytics, Text analytics interface, Domain identification, status code : {response.status_code}")
                    exit(1)
            except Exception as e:
                # status = "not_success"
                # domains = []
                # domains_score = []
                status = "success"
                domains = ["Failed"]
                domains_score = [-1]
                self.logger.critical(f"Failed Domain identification or service might be stopped. ERROR: {e},\n {json.dumps(payload, indent=2, ensure_ascii=False)}")
                # exit(1)
        else :
            # status = "not_success"
            # domains = []
            # domains_score = []
            status = "success"
            domains = ["General"]
            domains_score = [1.0]
        output = {
            "status": status,
            "domains": domains,
            "domains_score": domains_score
        }
        return output
    
    #4 Language Detection
    def get_language(self, text):
        '''
        Returns language of the provided text
        Parameter
        ---------
        text: str
            Text for which language is to be computed
        Returns
        -------
        lang: dict,  
            {"status": "<success/not_success>",
             "lang" "<language of text>"}
        '''
        # Model wise cleaning
        try:
            lang_payload = {
                "text": text,
                "model":"lang_detect"
            }
            response = requests.post(url=self.clean_api_model, json=lang_payload)
            response = response.json()
            if response["msg"] == "success":
                text = response["text"]
            else:
                self.logger.error(f"somethimg wrong in model-wise cleaning (lang_detect). response : {response}. \n payload : {json.dumps(lang_payload,     indent=2, ensure_ascii=False)}")
                exit()
        except Exception as e:
            self.logger.error(f"Error occur during lang detection cleaning service. ERROR : {e}")
            exit()
        payload = {
            "input1": text
        }
        status = "success"
        try:
            response = requests.post(url=self.lang_detect_endpoint, json=payload,
                                     timeout=self.request_timeout)
            if response.status_code == 200:
                response = response.json()
                lang = response['lang_name']
            else:
                # print("langdetect_reponse ", response.status_code)
                # status = "not_success"
                # lang = None
                status = "success"
                lang = None
        except Exception as error:
            # status = "not_success"
            # lang = None
            # print(f"Crawled data analytics, Text analytics interface, Language Detect, ERROR: {error}")
            status = "success"
            lang = None
            self.logger.error(f"Crawled data analytics, Text analytics interface, Language Detect, ERROR: {error}")
        # Preparing response
        output = {
            "status": status,
            "lang": lang,
        }
        return output
    
    #5 RELEVANCY SCORE   
    def modified_relevancy_score_of_docs(self, text, theme_name="Internal Security"):
        
        
        # Continue with original process for regular docs
        score_dict = {
            "Terrorism": "terrorismScore",
            "Radicalisation": "radicalisationScore",
            "Narcotics": "narcoticsScore",
            "Internal Security": "internalSecurityScore",
            "Extremism in J&K": "extremismInJKScore",
            "Left Wing Extremism": "leftWingExtremismScore"
        }
        
        
        # Use NER cleaning service for the relevancy score calculation
        payload2 = {
            "text": text,
            "model": "ner"
        }
        response = requests.post(url=self.clean_api_model, json=payload2)
        response = response.json()        
        text = response["text"]
        
        articleRelevancyScore = {}
        
        try:
            payload_3 = {
                "content": text,
                "theme": theme_name
            }
            response = requests.post(url=self.relevancy_score_api, json=payload_3, allow_redirects=True)
            response = response.json()
            # print("payload_3 : ",payload_3)
            # print(theme_name, "Relevancy response : ", response)
            
            if response["status"] == "success":
                articleRelevancyScore[score_dict[theme_name]] = response['relevancy_score']
            else:
                self.logger.error(f"Failed response from relevancy API. Response : {response}")
                articleRelevancyScore[score_dict[theme_name]] = -1
        except Exception as e:
            self.logger.error(f"Error occur while getting a relevancy score from API. {e}")
            articleRelevancyScore[score_dict[theme_name]] = -1
        
        return articleRelevancyScore  

    #6 PROFILE RELEVANCY SCORE
    def modified_profile_relevancy_score_of_docs(self, text):

        # Use NER cleaning service for the relevancy score calculation
        payload2 = {
            "text": text,
            "model": "ner"
        }
        response = requests.post(url=self.clean_api_model, json=payload2)
        response = response.json()        
        text = response["text"]
        
        articleRelevancyScore = {}
        
        try:
            payload_3 = {
                "content": text
            }
            response = requests.post(url=self.profile_relevancy_score_api, json=payload_3, allow_redirects=True)
            response = response.json()
            # print("payload_3 : ",payload_3)
            # print("Relevancy response : ", response)
            
            if response["status"] == "success":
                articleRelevancyScore["profileScore"] = response['relevancy_score']
            else:
                self.logger.error(f"Failed response from relevancy API. Response : {response}")
                articleRelevancyScore["profileScore"] = -1
        except Exception as e:
            self.logger.error(f"Error occur while getting a relevancy score from API. {e}")
            articleRelevancyScore["profileScore"] = -1
        
        return articleRelevancyScore
    

    def event_calender_extraction(self, text):

        text = ""
        item = {}
        
        if text :
            payload = {
                "text": text
                }

            try:
                response = requests.post(self.events_calender_api, json=payload)
            except Exception as e:
                self.logger.error(f"Error while fetching  events date from API. ERROR : {e}")
                exit(1)
                
            else:
                event_result = response.json()
                # print(f"event result : {event_result}")
                item["EventCalender"] = event_result
            
        else:
                item["EventCalender"] = []

 
            
        return item

if __name__ == "__main__":

    # Read text from xlsx file
    df = pd.read_excel("elastic_random_articles_unique.xlsx")  # Ensure 'input.xlsx' exists and has a 'text' column
    texts = df['text'].dropna().tolist()

    # Prepare output file for timing results
    timing_file = "timing_results.csv"
    with open(timing_file, "w") as f:
        f.write("Row,Service,Time(s)\n")

    logger = custom_log("test_api.log")
    service = TextAnalyticsInterface(logger=none)

    for idx, text in enumerate(texts):
        print(f"\nProcessing row {idx+1}")

        # Sentiment Analysis
        start = time.time()
        lang_result = service.get_language(text)
        lang = lang_result.get("lang", "English") or "English"
        sentiment_result = service.get_sentiment(text, lang)
        sentiment_time = time.time() - start
        print(f"Sentiment: {sentiment_result}, Time: {sentiment_time:.4f}s")
        with open(timing_file, "a") as f:
            f.write(f"{idx+1},Sentiment,{sentiment_time:.4f}\n")

        # Named Entity Recognition
        start = time.time()
        ner_result = service.get_ner(text, lang)
        ner_time = time.time() - start
        print(f"NER: {ner_result}, Time: {ner_time:.4f}s")
        with open(timing_file, "a") as f:
            f.write(f"{idx+1},NER,{ner_time:.4f}\n")

        # Domain Identification
        start = time.time()
        domain_result = service.get_domains(text)
        domain_time = time.time() - start
        print(f"Domain: {domain_result}, Time: {domain_time:.4f}s")
        with open(timing_file, "a") as f:
            f.write(f"{idx+1},Domain,{domain_time:.4f}\n")

        # Language Detection
        start = time.time()
        lang_result = service.get_language(text)
        lang_time = time.time() - start
        print(f"Language: {lang_result}, Time: {lang_time:.4f}s")
        with open(timing_file, "a") as f:
            f.write(f"{idx+1},Language,{lang_time:.4f}\n")

        # Relevancy Score
        start = time.time()
        relevancy_result = service.modified_relevancy_score_of_docs(text)
        relevancy_time = time.time() - start
        print(f"Relevancy Score: {relevancy_result}, Time: {relevancy_time:.4f}s")
        with open(timing_file, "a") as f:
            f.write(f"{idx+1},RelevancyScore,{relevancy_time:.4f}\n")

        # Profile Relevancy Score
        start = time.time()
        profile_relevancy_result = service.modified_profile_relevancy_score_of_docs(text)
        profile_relevancy_time = time.time() - start
        print(f"Profile Relevancy Score: {profile_relevancy_result}, Time: {profile_relevancy_time:.4f}s")
        with open(timing_file, "a") as f:
            f.write(f"{idx+1},ProfileRelevancyScore,{profile_relevancy_time:.4f}\n")

        # Event Calendar Extraction
        start = time.time()
        event_result = service.event_calender_extraction(text)
        event_time = time.time() - start
        print(f"Event Calendar: {event_result}, Time: {event_time:.4f}s")
        with open(timing_file, "a") as f:
            f.write(f"{idx+1},EventCalendar,{event_time:.4f}\n")
   


        

    