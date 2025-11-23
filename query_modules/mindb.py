import mgp
import requests

@mgp.read_proc
def mindb_search(
    context: mgp.ProcCtx,
    db_name: mgp.Nullable[str],
    query_vector: mgp.Nullable[list],
    final_top_k: mgp.Nullable[int] = 100
) -> mgp.Record(external_id=str, score=float):
    """
    Lightweight Memgraph procedure that queries an external vector DB (MindB)
    and returns the matched external IDs with their similarity scores.
    """

    if db_name is None or query_vector is None:
        raise ValueError("Missing required arguments: db_name or query_vector")

    url = f"http://mindb:8019/db/{db_name}/query"
    payload = {
        "query_vector": query_vector,
        "preliminary_top_k": 500,
        "final_top_k": final_top_k,
    }

    try:
        response = requests.post(url, json=payload, timeout=5)
        response.raise_for_status()
        result_data = response.json()
    except Exception as e:
        raise RuntimeError(f"Request to MindB failed: {e}")

    metadata_list = result_data.get("metadata", [])
    similarity_list = result_data.get("cosine_similarity", [])

    if not isinstance(metadata_list, list) or not isinstance(similarity_list, list):
        raise ValueError("Invalid MindB response: expected list fields")

    results = []
    for meta, score in zip(metadata_list, similarity_list):
        ext_id = meta.get("id")
        if ext_id is not None:
            results.append(mgp.Record(external_id=ext_id, score=float(score)))

    return results
