import os
from pathlib import Path
import chromadb
from chromadb.api.types import EmbeddingFunction, Documents, Embeddings
from openai import OpenAI
from dotenv import load_dotenv
from .schema_metadata import TABLE_SCHEMAS, FEW_SHOT_EXAMPLES

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent
CHROMA_DIR = ROOT_DIR / "chroma_db"


class CloudflareEmbeddingFunction(EmbeddingFunction):
    def __init__(self):
        account_id = os.getenv("CF_ACCOUNT_ID")
        self.client = OpenAI(
            api_key=os.getenv("CF_API_TOKEN"),
            base_url=f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1"
        )
        self.model = os.getenv("CF_EMBEDDING_MODEL", "@cf/baai/bge-base-en-v1.5")

    def __call__(self, input: Documents) -> Embeddings:
        response = self.client.embeddings.create(
            model=self.model,
            input=list(input)
        )
        return [item.embedding for item in response.data]


class SchemaRAG:
    def __init__(self, persist_dir=CHROMA_DIR):
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.embed_fn = CloudflareEmbeddingFunction()

        self.schema_col = self.client.get_or_create_collection(
            name="table_schemas",
            embedding_function=self.embed_fn
        )
        self.examples_col = self.client.get_or_create_collection(
            name="sql_examples",
            embedding_function=self.embed_fn
        )
        self._index_if_empty()

    def _index_if_empty(self):
        if self.schema_col.count() == 0:
            self.schema_col.add(
                ids=[t["table_name"] for t in TABLE_SCHEMAS],
                documents=[t["description"] for t in TABLE_SCHEMAS],
                metadatas=[{"table_name": t["table_name"]} for t in TABLE_SCHEMAS]
            )
        if self.examples_col.count() == 0:
            self.examples_col.add(
                ids=[f"ex_{i}" for i in range(len(FEW_SHOT_EXAMPLES))],
                documents=[ex["question"] for ex in FEW_SHOT_EXAMPLES],
                metadatas=[{"sql": ex["sql"].strip()} for ex in FEW_SHOT_EXAMPLES]
            )

    def retrieve_context(self, user_question: str, top_k_tables: int = 4, top_k_examples: int = 3):
        table_res = self.schema_col.query(query_texts=[user_question], n_results=top_k_tables)
        retrieved_tables = table_res["documents"][0] if table_res["documents"] else []
        table_names = [m["table_name"] for m in table_res["metadatas"][0]] if table_res["metadatas"] else []

        ex_res = self.examples_col.query(query_texts=[user_question], n_results=top_k_examples)
        retrieved_examples = []
        if ex_res["documents"] and ex_res["metadatas"]:
            for q, meta in zip(ex_res["documents"][0], ex_res["metadatas"][0]):
                retrieved_examples.append({"question": q, "sql": meta["sql"]})

        return {
            "table_names": table_names,
            "schemas": "\n---\n".join(retrieved_tables),
            "examples": retrieved_examples
        }