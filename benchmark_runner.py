import time
import configparser
import pandas as pd
from payload_loader import PayloadLoader
from logger_util import LatencyLogger
from gpu_analytics import TextAnalyticsInterface  # your original fully-featured interface

# Load config
config = configparser.ConfigParser()
config.read("config.ini")

mode = config["GENERAL"]["mode"].lower()
batch_size = int(config["GENERAL"]["batch_size"])
num_requests = 1000

# Load payloads (Excel or Elasticsearch)
loader = PayloadLoader(config)
payloads = loader.load_payloads(num_requests=num_requests)

# Initialize logger and service interface
logger = LatencyLogger(gpu_server="172.23.7.64", user="admin2")
service = TextAnalyticsInterface(logger=None)
#speech_analytics = SpeechAnalyticsInterface()
#translation = translation_interface()
#Summary = summary_interface()

# Start CPU/GPU monitoring
logger.start_monitoring()

# File for per-service timing
timing_file = "timing_results.csv"
with open(timing_file, "w") as f:
    f.write("Row,Service,Time(s)\n")

def benchmark_single(text, row_idx):
    # Language Detection
    start = time.time()
    lang_result = service.get_language(text)
    lang = lang_result.get("lang", "English") or "English"
    logger.log_latency(row_idx, "Language", time.time()-start)

    # Sentiment
    start = time.time()
    sentiment_result = service.get_sentiment(text, lang)
    logger.log_latency(row_idx, "Sentiment", time.time()-start)

    # Named Entity Recognition
    start = time.time()
    ner_result = service.get_ner(text, lang)
    logger.log_latency(row_idx, "NER", time.time()-start)

    # Domain Identification
    start = time.time()
    domain_result = service.get_domains(text)
    logger.log_latency(row_idx, "Domain", time.time()-start)

    # Relevancy Score
    start = time.time()
    relevancy_result = service.modified_relevancy_score_of_docs(text)
    logger.log_latency(row_idx, "RelevancyScore", time.time()-start)

    # Profile Relevancy Score
    start = time.time()
    profile_result = service.modified_profile_relevancy_score_of_docs(text)
    logger.log_latency(row_idx, "ProfileRelevancyScore", time.time()-start)

    # Event Calendar
    start = time.time()
    event_result = service.event_calender_extraction(text)
    logger.log_latency(row_idx, "EventCalendar", time.time()-start)

def benchmark_batch(batch, start_idx):
    for offset, text in enumerate(batch):
        benchmark_single(text, start_idx + offset)

# Run benchmarks
if mode == "single":
    for idx, text in enumerate(payloads):
        benchmark_single(text, idx+1)
elif mode == "batch":
    for i in range(0, len(payloads), batch_size):
        batch = payloads[i:i+batch_size]
        benchmark_batch(batch, i+1)

# Stop CPU/GPU monitoring
logger.stop_monitoring()
