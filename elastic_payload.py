import configparser
from elasticsearch import Elasticsearch, exceptions
import pandas as pd

# ------------------------------
# 1. Read config.ini
# ------------------------------
config = configparser.ConfigParser()
config.read("config.ini")  # make sure config.ini is in same folder

es_host = config.get("elastic_processed", "host")
es_port = config.getint("elastic_processed", "port")
es_scheme = config.get("elastic_processed", "scheme")
es_user = config.get("elastic_processed", "els_prcu")
es_pass = config.get("elastic_processed", "els_prc_")
index_name = config.get("elastic_processed", "index_processed")

num_docs_per_source = 250  # number of docs per source (adjust as needed)

# Certificate path (optional)
cert_path = config.get("certificates", "_es_ctr", fallback=None)

# List of articleSource types
sources = ["article", "tw", "wp", "insta"]

# Languages to filter
languages_covered = ["hindi" , "english" , "tamil"]

# ------------------------------
# 2. Connect to Elasticsearch
# ------------------------------
try:
    es = Elasticsearch(
        [f"{es_scheme}://{es_user}:{es_pass}@{es_host}:{es_port}"],
        request_timeout=1200,
        retry_on_timeout=True,
        ca_certs=cert_path  # set None if not using certs
    )
    print("Connected to Elasticsearch")
except exceptions.ConnectionError as e:
    print(f"Error connecting to Elasticsearch: {e}")
    exit()

# ------------------------------
# 3. Function to get random docs for a source + languages
# ------------------------------
def get_random_docs(es_client, idx, source, size=50, langs=None):
    if langs is None:
        langs = []

    must_clauses = [
        {"terms": {"articleLanguage": langs}},  # filter by multiple langs
        {"term": {"articleSource.keyword": source}}
    ]

    query = {
        "size": size,
        "_source": ["articleSource", "articleBigContent", "articleLanguage"],
        "query": {
            "function_score": {
                "query": {
                    "bool": {"must": must_clauses}
                },
                "random_score": {}
            }
        }
    }

    res = es_client.search(index=idx, body=query)
    return [hit["_source"] for hit in res["hits"]["hits"]]

# ------------------------------
# 4. Loop through sources and collect data without duplicates
# ------------------------------
all_data = []
seen_contents = set()  # to track duplicates
sno = 1

for src in sources:
    docs = get_random_docs(
        es, index_name, src, size=num_docs_per_source*3, langs=languages_covered
    )
    for doc in docs:
        content = doc.get("articleBigContent", "")
        if content and content not in seen_contents:
            all_data.append({
                "S.no": sno,
                "articleSource": doc.get("articleSource", ""),
                "articleLanguage": doc.get("articleLanguage", ""),
                "articleBigContent": content
            })
            seen_contents.add(content)
            sno += 1
        if len([d for d in all_data if d["articleSource"] == src]) >= num_docs_per_source:
            break  # stop when we have enough docs per source

# ------------------------------
# 5. Write to Excel
# ------------------------------
df = pd.DataFrame(all_data)
excel_file = "elastic_random_articles_unique.xlsx"
df.to_excel(excel_file, index=False)

print(f"Saved {len(df)} documents to {excel_file}")
