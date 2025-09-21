import pandas as pd
from elasticsearch import Elasticsearch
import random

class PayloadLoader:
    def __init__(self, config):
        self.config = config

    def load_payloads(self, num_requests=1000):
        source_type = self.config["INPUT"]["source_type"].lower()
        if source_type == "xlsx":
            return self._load_from_xlsx()
        elif source_type == "elastic":
            return self._load_from_es(num_requests)
        else:
            raise ValueError(f"Unsupported source_type: {source_type}")

    def _load_from_xlsx(self):
        df = pd.read_excel(self.config["INPUT"]["xlsx_file"])
        texts = df['text'].dropna().tolist()
        return texts

    def _load_from_es(self, num_requests):
        es_host = self.config["INPUT"]["elastic_host"]
        index_name = self.config["INPUT"]["elastic_index"]
        es = Elasticsearch(es_host)
        resp = es.search(
            index=index_name,
            size=num_requests,
            query={"match_all": {}}
        )
        docs = [hit["_source"]["text"] for hit in resp["hits"]["hits"]]
        random.shuffle(docs)
        return docs

