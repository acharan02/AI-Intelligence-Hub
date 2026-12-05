
from datetime import datetime, timezone, timedelta


def build_metadata_filter(
    source=None,
    document_type=None,
    days=None
):

    conditions = []

    # Source filtering
    if source is not None:

        if not isinstance(source, str) or not source.strip():

            raise ValueError("Invalid source.")

        conditions.append({
            "source": {"$eq": source.strip()}
        })

    # Document type filtering
    if document_type is not None:

        if document_type not in ("news", "research"):

            raise ValueError(
                "Document type must be news or research."
            )

        conditions.append({
            "type": {"$eq": document_type}
        })

    # Publication date filtering
    if days is not None:

        if type(days) is not int or days <= 0:

            raise ValueError(
                "Days must be a positive integer."
            )

        current_time = datetime.now(timezone.utc)

        cutoff_time = current_time - timedelta(
            days=days
        )

        conditions.append({
            "published_timestamp": {
                "$gte": int(cutoff_time.timestamp())
            }
        })

        conditions.append({
            "published_timestamp": {
                "$lte": int(current_time.timestamp())
            }
        })

        conditions.append({
            "published_timestamp": {"$ne": -1}
        })

    # No filters
    if not conditions:

        return None

    # Single filter
    if len(conditions) == 1:

        return conditions[0]

    # Multiple filters
    return {"$and": conditions}


if __name__ == "__main__":

    print(
        build_metadata_filter(
            source="OpenAI",
            document_type="news",
            days=7
        )
    )
