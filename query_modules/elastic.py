import mgp
import time
from elasticsearch import Elasticsearch
from typing import Optional

# --- CONFIG ---
ES_HOST = "http://elasticsearch:9200"

# --- CONNECT ---
es = Elasticsearch(ES_HOST)


def retrieve_text_by_id(es_client: Elasticsearch, index_name: str, doc_id: str) -> Optional[dict]:
    """
    Retrieves a single document from Elasticsearch by ID.

    Args:
        es_client (Elasticsearch): The Elasticsearch client instance.
        index_name (str): The name of the index to search.
        doc_id (str): The ID of the document to retrieve.

    Returns:
        dict or None: The retrieved document, or None if not found or on error.
    """
    if not doc_id:
        return None

    try:
        start_time = time.time()
        response = es_client.get(index=index_name, id=doc_id)
        elapsed_time = time.time() - start_time

        print(f"Time taken for retrieval: {elapsed_time:.4f} seconds")

        return response.get('_source', None)
    except Exception as e:
        print(f"Error retrieving data: {e}")
        return None



@mgp.function
def get_text(
    context: mgp.FuncCtx,
    doc_id: str,
    index_name: str
) -> mgp.Any:
    """
    Retrieve the text content from a single Elasticsearch document by ID.

    Args:
        doc_id (str): Document ID to retrieve.
        index_name (str): The name of the Elasticsearch index.

    Returns:
        str or None: The text field from the retrieved document, or None if not found.
    """
    document = retrieve_text_by_id(es, index_name, doc_id)

    # Return only the text field from the document
    return document.get("text", None) if document else None


@mgp.function
def get_embedding(
    context: mgp.FuncCtx,
    doc_id: str,
    index_name: str
) -> mgp.Any:
    """
    Retrieve the text content from a single Elasticsearch document by ID.

    Args:
        doc_id (str): Document ID to retrieve.
        index_name (str): The name of the Elasticsearch index.

    Returns:
        str or None: The text field from the retrieved document, or None if not found.
    """
    document = retrieve_text_by_id(es, index_name, doc_id)

    # Return only the text field from the document
    return document.get("embedding", None) if document else None
