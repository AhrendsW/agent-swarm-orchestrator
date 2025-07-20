"""Vector memory using ChromaDB for semantic search."""

from __future__ import annotations

import uuid
from typing import Any

import structlog

logger = structlog.get_logger()


class VectorMemory:
    """Wraps ChromaDB for vector-based memory storage and retrieval."""

    def __init__(
        self,
        persist_directory: str = "./chroma_data",
        collection_name: str = "swarm",
    ) -> None:
        """Initialize the vector memory.

        Args:
            persist_directory: Directory for ChromaDB persistence.
            collection_name: Name of the ChromaDB collection.
        """
        import chromadb

        self._client = chromadb.Client()
        self._collection = self._client.get_or_create_collection(name=collection_name)
        logger.info("vector_memory_initialized", collection=collection_name)

    def store(self, text: str, metadata: dict[str, Any] | None = None) -> str:
        """Store text with optional metadata in the vector store.

        Args:
            text: The text content to store.
            metadata: Optional metadata dictionary.

        Returns:
            The generated document ID.
        """
        doc_id = str(uuid.uuid4())
        add_kwargs: dict[str, Any] = {
            "documents": [text],
            "ids": [doc_id],
        }
        if metadata:
            add_kwargs["metadatas"] = [metadata]
        self._collection.add(**add_kwargs)
        logger.debug("vector_stored", doc_id=doc_id)
        return doc_id

    def search(self, query: str, k: int = 5) -> list[dict[str, Any]]:
        """Search for similar documents.

        Args:
            query: The search query text.
            k: Number of results to return.

        Returns:
            List of result dictionaries with document, metadata, and distance.
        """
        results = self._collection.query(query_texts=[query], n_results=k)

        raw_documents = results.get("documents")
        raw_metadatas = results.get("metadatas")
        raw_distances = results.get("distances")

        documents = raw_documents[0] if raw_documents else []
        metadatas = raw_metadatas[0] if raw_metadatas else []
        distances = raw_distances[0] if raw_distances else []

        output: list[dict[str, Any]] = []
        for doc, meta, dist in zip(documents, metadatas, distances):
            output.append(
                {
                    "document": doc,
                    "metadata": meta,
                    "distance": dist,
                }
            )

        return output
