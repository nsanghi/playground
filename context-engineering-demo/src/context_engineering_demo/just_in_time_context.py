"""
Just-In-Time Context Retrieval

Demonstrates maintaining lightweight identifiers and loading data dynamically
rather than pre-loading everything into context. This mirrors human cognition:
we use file systems and indexing rather than memorizing entire corpuses.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from pathlib import Path
import json


@dataclass
class DocumentMetadata:
    """Lightweight metadata about a document - NOT the full content."""

    doc_id: str
    title: str
    path: str
    summary: str
    size_kb: float
    tags: List[str]


class DocumentIndex:
    """
    Maintains a lightweight index of documents with metadata only.
    Full content is loaded on-demand via get_document().

    This is the core principle: Keep identifiers and metadata in context,
    load actual data only when needed.
    """

    def __init__(self):
        self.index: Dict[str, DocumentMetadata] = {}
        self._content_cache: Dict[str, str] = {}

    def add_document(
        self,
        doc_id: str,
        title: str,
        path: str,
        content: str,
        tags: List[str]
    ):
        """
        Add a document to the index.
        Only metadata is stored in the index; content is cached separately.
        """
        # Generate summary (first 200 chars) instead of storing full content
        summary = content[:200] + "..." if len(content) > 200 else content
        size_kb = len(content.encode('utf-8')) / 1024

        metadata = DocumentMetadata(
            doc_id=doc_id,
            title=title,
            path=path,
            summary=summary,
            size_kb=size_kb,
            tags=tags
        )

        self.index[doc_id] = metadata
        self._content_cache[doc_id] = content

    def search_by_tags(self, tags: List[str]) -> List[DocumentMetadata]:
        """
        Search documents by tags - returns only metadata, not content.
        This is token-efficient: you can search through many documents
        without loading their full content.
        """
        results = []
        for doc_meta in self.index.values():
            if any(tag in doc_meta.tags for tag in tags):
                results.append(doc_meta)
        return results

    def get_document(self, doc_id: str) -> Optional[str]:
        """
        Load the full document content on-demand.
        This is where actual data loading happens - only when needed.
        """
        return self._content_cache.get(doc_id)

    def list_documents(self) -> List[DocumentMetadata]:
        """
        List all documents (metadata only).
        Agent can browse through many documents efficiently.
        """
        return list(self.index.values())

    def get_index_size(self) -> int:
        """Calculate approximate token count of index (metadata only)."""
        # Rough estimation: sum of all metadata string lengths
        total_chars = sum(
            len(doc.doc_id) + len(doc.title) + len(doc.summary) + len(str(doc.tags))
            for doc in self.index.values()
        )
        return total_chars // 4  # Rough chars-to-tokens conversion

    def get_content_size(self) -> int:
        """Calculate total size if all content was loaded."""
        total_chars = sum(len(content) for content in self._content_cache.values())
        return total_chars // 4  # Rough chars-to-tokens conversion


def demonstrate_jit_retrieval():
    """
    Demonstrates the efficiency of just-in-time context retrieval.

    Without JIT: Load all 1000 documents into context = massive token usage
    With JIT: Keep 1000 lightweight metadata entries, load only the 3 you need
    """
    print("=" * 80)
    print("JUST-IN-TIME CONTEXT RETRIEVAL DEMO")
    print("=" * 80)
    print()

    # Create an index with multiple documents
    index = DocumentIndex()

    # Simulate a large document corpus
    documents = [
        {
            "id": "doc_001",
            "title": "Python Best Practices",
            "content": "Python best practices include..." + ("x" * 5000),
            "tags": ["python", "programming", "best-practices"]
        },
        {
            "id": "doc_002",
            "title": "JavaScript Async Patterns",
            "content": "Asynchronous programming in JavaScript..." + ("x" * 7000),
            "tags": ["javascript", "async", "programming"]
        },
        {
            "id": "doc_003",
            "title": "Database Indexing Strategies",
            "content": "Effective database indexing requires..." + ("x" * 6000),
            "tags": ["database", "performance", "sql"]
        },
        {
            "id": "doc_004",
            "title": "API Design Guidelines",
            "content": "RESTful API design principles..." + ("x" * 4500),
            "tags": ["api", "rest", "design"]
        },
        {
            "id": "doc_005",
            "title": "Python Async Programming",
            "content": "Python's asyncio module provides..." + ("x" * 8000),
            "tags": ["python", "async", "programming"]
        },
    ]

    for doc in documents:
        index.add_document(
            doc_id=doc["id"],
            title=doc["title"],
            path=f"/docs/{doc['id']}.md",
            content=doc["content"],
            tags=doc["tags"]
        )

    # Demonstrate efficient searching
    print("Step 1: Search for Python-related documents (metadata only)")
    print("-" * 80)
    python_docs = index.search_by_tags(["python"])
    for doc_meta in python_docs:
        print(f"  ID: {doc_meta.doc_id}")
        print(f"  Title: {doc_meta.title}")
        print(f"  Summary: {doc_meta.summary}")
        print(f"  Size: {doc_meta.size_kb:.2f} KB")
        print(f"  Tags: {', '.join(doc_meta.tags)}")
        print()

    print("=" * 80)
    print("Step 2: Load only the specific document needed")
    print("-" * 80)
    # Only now do we load the actual content
    doc_content = index.get_document("doc_001")
    print(f"Loaded document 'doc_001': {len(doc_content)} characters")
    print()

    # Show the efficiency gains
    print("=" * 80)
    print("EFFICIENCY COMPARISON")
    print("=" * 80)
    index_tokens = index.get_index_size()
    full_content_tokens = index.get_content_size()

    print(f"Index (metadata only): ~{index_tokens:,} tokens")
    print(f"All content loaded: ~{full_content_tokens:,} tokens")
    print(f"Savings: ~{full_content_tokens - index_tokens:,} tokens "
          f"({((full_content_tokens - index_tokens) / full_content_tokens * 100):.1f}%)")
    print()
    print("Key Insight: Agent can browse through dozens/hundreds of documents")
    print("using only lightweight metadata, then load specific content on-demand.")
    print("=" * 80)


class LazyDataLoader:
    """
    Another pattern: Lazy loading with data references.

    Instead of loading all data upfront, maintain references and load on access.
    """

    def __init__(self):
        self.data_refs: Dict[str, str] = {}  # id -> file path
        self._loaded_data: Dict[str, Any] = {}

    def register_data_source(self, data_id: str, file_path: str):
        """Register a data source without loading it."""
        self.data_refs[data_id] = file_path

    def get_data(self, data_id: str) -> Any:
        """Load data only when accessed."""
        if data_id not in self._loaded_data:
            # Simulate loading from file
            # In real implementation: self._loaded_data[data_id] = load_from_file(path)
            self._loaded_data[data_id] = f"Data loaded from {self.data_refs[data_id]}"

        return self._loaded_data[data_id]

    def list_available_data(self) -> List[str]:
        """List available data sources without loading them."""
        return list(self.data_refs.keys())


if __name__ == "__main__":
    demonstrate_jit_retrieval()
