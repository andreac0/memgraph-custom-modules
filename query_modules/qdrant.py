import mgp
import os
import requests


@mgp.read_proc
def qdrant_search(
    context: mgp.ProcCtx,
    collection_name: mgp.Nullable[str],
    query_vector: mgp.Nullable[list],
    label_filter: mgp.Nullable[list] = None,
    limit: mgp.Nullable[int] = 20,
) -> mgp.Record(external_id=str, score=float):
    """
    Memgraph procedure that queries a Qdrant collection and returns
    the top matching points (with score and ID).

    Args:
        collection_name: Name of the Qdrant collection to query.
        query_vector: The vector to search with.
        label_filter: Optional list of label values to filter by
        limit: Maximum number of results to return (default = 20).
    """

    if collection_name is None or query_vector is None:
        raise ValueError("Missing required arguments: collection_name or query_vector")

    # --------------------------------------------------------------------------
    # Qdrant connection setup
    # --------------------------------------------------------------------------
    QDRANT_URL = os.getenv("QDRANT_URL", "http://qdrant:6333")

    search_url = f"{QDRANT_URL}/collections/{collection_name}/points/search"
    headers = {"Content-Type": "application/json"}

    # --------------------------------------------------------------------------
    # Construct request payload
    # --------------------------------------------------------------------------
    payload = {
        "vector": query_vector,
        "limit": limit or 20,
        "with_payload": True,
        "with_vector": False,
    }

    payload["filter"] = {
        "must": [
            {
                "key": "label",
                "match": {"any": label_filter},
            }
        ]
    }


    # --------------------------------------------------------------------------
    # Execute search
    # --------------------------------------------------------------------------
    try:
        response = requests.post(search_url, headers=headers, json=payload, timeout=10)
        response.raise_for_status()
        result_data = response.json()
    except Exception as e:
        raise RuntimeError(f"Request to Qdrant failed: {e}")

    # --------------------------------------------------------------------------
    # Parse results
    # --------------------------------------------------------------------------
    hits = result_data.get("result", [])
    if not isinstance(hits, list):
        raise ValueError("Invalid Qdrant response: expected 'result' to be a list")

    results = []
    for hit in hits:
        payload_data = hit.get("payload", {})
        original_id = payload_data.get("original_id") 
        score = hit.get("score")
        if original_id is not None and score is not None:
            results.append(mgp.Record(external_id=str(original_id), score=float(score)))

    return results