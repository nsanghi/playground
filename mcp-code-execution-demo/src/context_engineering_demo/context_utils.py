"""
Context Engineering Utilities

This module provides utilities for implementing context engineering patterns:
- Compaction: Summarizing conversations to fit within context limits
- Note-taking: Persisting memory outside the context window
- Token estimation: Understanding context usage
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


# ============================================================================
# Token Estimation
# ============================================================================

def estimate_tokens(text: str) -> int:
    """
    Rough token estimation (approximately 4 characters per token for English).

    Context Engineering Note:
    Accurate token counting requires the actual tokenizer, but this provides
    a quick estimate for demonstration purposes.
    """
    return len(text) // 4


def print_token_usage(label: str, content: Any):
    """Print estimated token usage for content."""
    if isinstance(content, str):
        text = content
    else:
        text = json.dumps(content, indent=2)

    tokens = estimate_tokens(text)
    print(f"\n[Tokens] {label}: ~{tokens:,} tokens ({len(text):,} characters)")


# ============================================================================
# Compaction
# ============================================================================

class ConversationCompactor:
    """
    Implements conversation compaction to manage context window limits.

    Context Engineering Principle:
    When approaching context limits, summarize the conversation while preserving:
    - Key decisions and architectural choices
    - Critical facts and data
    - Current task context and goals

    Discard:
    - Redundant outputs (e.g., error messages from fixed bugs)
    - Verbose tool outputs that are no longer relevant
    - Exploratory discussions that led to dead ends
    """

    def __init__(self, max_tokens: int = 100000):
        self.max_tokens = max_tokens
        self.messages: List[Dict[str, str]] = []

    def add_message(self, role: str, content: str):
        """Add a message to the conversation history."""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })

    def estimate_current_tokens(self) -> int:
        """Estimate current token usage."""
        total = 0
        for msg in self.messages:
            total += estimate_tokens(msg["content"])
        return total

    def needs_compaction(self, threshold: float = 0.8) -> bool:
        """Check if compaction is needed based on token threshold."""
        current = self.estimate_current_tokens()
        return current >= (self.max_tokens * threshold)

    def compact(self, preserve_recent: int = 5) -> str:
        """
        Compact the conversation, preserving recent messages.

        Args:
            preserve_recent: Number of recent messages to keep verbatim

        Returns:
            Summary of compacted messages
        """
        if len(self.messages) <= preserve_recent:
            return "No compaction needed - conversation is short."

        # Keep recent messages
        recent = self.messages[-preserve_recent:]

        # Summarize older messages
        older = self.messages[:-preserve_recent]

        summary_parts = [
            "=== CONVERSATION SUMMARY ===\n",
            f"Compacted {len(older)} messages into summary.\n",
            f"Preserved {len(recent)} recent messages.\n\n",
            "Key Points:\n"
        ]

        # Extract key information (simplified - in production, use LLM for this)
        for msg in older:
            if any(keyword in msg["content"].lower()
                   for keyword in ["decision", "critical", "important", "error", "solved"]):
                summary_parts.append(f"- [{msg['role']}] {msg['content'][:100]}...\n")

        summary = "".join(summary_parts)

        # Replace old messages with summary
        self.messages = [
            {"role": "system", "content": summary, "timestamp": datetime.now().isoformat()}
        ] + recent

        return summary


# ============================================================================
# Structured Note-Taking
# ============================================================================

class MemoryStore:
    """
    Persistent memory store for agents.

    Context Engineering Principle:
    Store knowledge outside the context window to maintain persistent memory
    with minimal token overhead. Reference notes by identifiers instead of
    including full content in every message.
    """

    def __init__(self, workspace_dir: str = "./workspace"):
        self.workspace_dir = Path(workspace_dir)
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.notes_file = self.workspace_dir / "agent_notes.json"
        self.notes = self._load_notes()

    def _load_notes(self) -> Dict[str, Any]:
        """Load notes from disk."""
        if self.notes_file.exists():
            with open(self.notes_file, 'r') as f:
                return json.load(f)
        return {}

    def _save_notes(self):
        """Save notes to disk."""
        with open(self.notes_file, 'w') as f:
            json.dump(self.notes, f, indent=2)

    def save_note(self, key: str, content: Any, metadata: Optional[Dict[str, Any]] = None):
        """
        Save a note with optional metadata.

        Example:
            memory.save_note("customer_analysis", {
                "total_customers": 150,
                "high_value": 23,
                "pending_followups": 8
            }, metadata={"created": "2025-11-12", "source": "crm_export"})
        """
        self.notes[key] = {
            "content": content,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat()
        }
        self._save_notes()
        print(f"[Memory] Saved note: {key}")

    def get_note(self, key: str) -> Optional[Any]:
        """Retrieve a note by key."""
        note = self.notes.get(key)
        if note:
            return note["content"]
        return None

    def list_notes(self) -> List[str]:
        """List all note keys."""
        return list(self.notes.keys())

    def search_notes(self, query: str) -> List[Dict[str, Any]]:
        """
        Search notes by query string.

        Returns note keys and metadata (not full content) to minimize tokens.
        """
        results = []
        query_lower = query.lower()

        for key, note in self.notes.items():
            if query_lower in key.lower() or query_lower in str(note.get("metadata", {})).lower():
                results.append({
                    "key": key,
                    "metadata": note.get("metadata", {}),
                    "timestamp": note.get("timestamp")
                })

        return results

    def get_summary(self) -> Dict[str, Any]:
        """
        Get a token-efficient summary of stored memory.

        Context Engineering: Return metadata and keys, not full content.
        This allows the agent to know what's available without consuming
        excessive tokens.
        """
        return {
            "total_notes": len(self.notes),
            "note_keys": list(self.notes.keys()),
            "workspace_dir": str(self.workspace_dir)
        }


# ============================================================================
# Data Persistence
# ============================================================================

def save_data(filename: str, data: Any, workspace_dir: str = "./workspace"):
    """
    Save data to workspace for persistence across sessions.

    Context Engineering: Store intermediate results so they don't need
    to be regenerated or passed through the context window multiple times.
    """
    workspace = Path(workspace_dir)
    workspace.mkdir(parents=True, exist_ok=True)

    filepath = workspace / filename

    if isinstance(data, (dict, list)):
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    else:
        with open(filepath, 'w') as f:
            f.write(str(data))

    print(f"[Storage] Saved data to: {filepath}")
    return str(filepath)


def load_data(filename: str, workspace_dir: str = "./workspace") -> Any:
    """Load data from workspace."""
    filepath = Path(workspace_dir) / filename

    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    with open(filepath, 'r') as f:
        if filename.endswith('.json'):
            return json.load(f)
        else:
            return f.read()


# ============================================================================
# Context Window Helpers
# ============================================================================

def create_compact_summary(data: List[Dict[str, Any]], max_items: int = 5) -> Dict[str, Any]:
    """
    Create a compact summary of a large dataset.

    Context Engineering: Instead of passing all data through the model,
    provide statistics and a few examples.
    """
    return {
        "total_items": len(data),
        "sample_items": data[:max_items],
        "summary": f"Dataset contains {len(data)} items. Showing first {min(max_items, len(data))}."
    }


def filter_large_dataset(
    data: List[Dict[str, Any]],
    filter_fn,
    return_summary: bool = True
) -> Dict[str, Any]:
    """
    Filter a large dataset and return a compact result.

    Context Engineering: Process data locally and return only relevant subset.

    Args:
        data: The full dataset
        filter_fn: Function to filter items
        return_summary: If True, return summary stats + sample instead of all filtered items

    Returns:
        Filtered results or summary
    """
    filtered = [item for item in data if filter_fn(item)]

    if return_summary:
        return {
            "total_matching": len(filtered),
            "total_processed": len(data),
            "match_rate": f"{(len(filtered) / len(data) * 100):.1f}%",
            "sample_results": filtered[:5]
        }
    else:
        return {"results": filtered, "count": len(filtered)}
