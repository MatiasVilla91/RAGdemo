"""Thin wrapper over Qdrant. Defaults to in-memory mode so no server is needed."""
from __future__ import annotations

from typing import Dict, List, Tuple

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams


class VectorStore:
    def __init__(self, location: str, collection: str, dim: int):
        if location == ":memory:":
            self.client = QdrantClient(location=":memory:")
        else:
            self.client = QdrantClient(url=location)
        self.collection = collection
        self.dim = dim

    def reset(self) -> None:
        if self.client.collection_exists(self.collection):
            self.client.delete_collection(self.collection)
        self.client.create_collection(
            collection_name=self.collection,
            vectors_config=VectorParams(size=self.dim, distance=Distance.COSINE),
        )

    def upsert(self, vectors: List[List[float]], payloads: List[Dict]) -> None:
        points = [
            PointStruct(id=i, vector=vectors[i], payload=payloads[i])
            for i in range(len(vectors))
        ]
        self.client.upsert(collection_name=self.collection, points=points)

    def search(self, vector: List[float], top_k: int) -> List[Tuple[Dict, float]]:
        response = self.client.query_points(
            collection_name=self.collection, query=vector, limit=top_k
        )
        return [(point.payload, float(point.score)) for point in response.points]
