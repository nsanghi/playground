"""
Compaction and Structured Note-Taking

Demonstrates two key strategies for long-horizon tasks:
1. Compaction: Summarizing conversation history when nearing context limits
2. Structured Note-Taking: Persisting information externally for later retrieval
"""

from typing import List, Dict, Optional
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass
class Message:
    """Represents a conversation message."""

    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    tokens: int = 0

    def __post_init__(self):
        # Rough token estimation
        if self.tokens == 0:
            self.tokens = len(self.content) // 4


@dataclass
class CompactionResult:
    """Result of compacting conversation history."""

    summary: str
    original_tokens: int
    compressed_tokens: int
    savings_percent: float


class ConversationCompactor:
    """
    Manages conversation history compaction.

    When context window fills up, summarize older messages while preserving
    critical information (architectural decisions, key facts, etc.)
    """

    def __init__(self, max_tokens: int = 100000):
        self.max_tokens = max_tokens
        self.messages: List[Message] = []
        self.compaction_history: List[CompactionResult] = []

    def add_message(self, role: str, content: str):
        """Add a message to the conversation."""
        msg = Message(role=role, content=content)
        self.messages.append(msg)

    def get_total_tokens(self) -> int:
        """Calculate total tokens in conversation."""
        return sum(msg.tokens for msg in self.messages)

    def needs_compaction(self, threshold: float = 0.8) -> bool:
        """
        Check if compaction is needed based on the current token usage.

        Args:
            threshold (float): Proportion of max_tokens at which compaction is triggered.
                Should be between 0.0 and 1.0. For example, a threshold of 0.8 means
                compaction will be triggered when total tokens exceed 80% of max_tokens.

        Returns:
            bool: True if compaction is needed, False otherwise.
        """
        return self.get_total_tokens() > (self.max_tokens * threshold)

    def compact_conversation(
        self,
        keep_recent_count: int = 10
    ) -> CompactionResult:
        """
        Compact conversation history by summarizing older messages.

        Strategy:
        1. Keep the most recent N messages intact (they're most relevant)
        2. Summarize older messages into a compact form
        3. Preserve critical information (decisions, key facts, errors)

        Args:
            keep_recent_count: Number of recent messages to keep uncompressed

        Returns:
            CompactionResult with summary and token savings
        """
        if len(self.messages) <= keep_recent_count:
            return CompactionResult(
                summary="No compaction needed",
                original_tokens=self.get_total_tokens(),
                compressed_tokens=self.get_total_tokens(),
                savings_percent=0.0
            )

        # Split messages into old (to compact) and recent (to keep)
        old_messages = self.messages[:-keep_recent_count]
        recent_messages = self.messages[-keep_recent_count:]

        original_tokens = sum(msg.tokens for msg in old_messages)

        # Create summary of old messages
        summary = self._create_summary(old_messages)
        summary_msg = Message(role="system", content=summary)

        # Update message list
        self.messages = [summary_msg] + recent_messages

        # Calculate savings
        new_tokens = self.get_total_tokens()
        savings = ((original_tokens - summary_msg.tokens) / original_tokens * 100
                   if original_tokens > 0 else 0)

        result = CompactionResult(
            summary=summary,
            original_tokens=original_tokens,
            compressed_tokens=summary_msg.tokens,
            savings_percent=savings
        )

        self.compaction_history.append(result)
        return result

    def _create_summary(self, messages: List[Message]) -> str:
        """
        Create a token-efficient summary of messages.

        Preserves:
        - Key architectural decisions
        - Important context and facts
        - Errors and their resolutions
        - Critical user requirements

        Discards:
        - Verbose explanations
        - Redundant information
        - Intermediate debugging output
        """
        summary_parts = ["<conversation_summary>", ""]

        # Extract key information
        decisions = []
        errors = []
        requirements = []

        for msg in messages:
            content_lower = msg.content.lower()

            # Identify key decisions
            if any(keyword in content_lower for keyword in
                   ["decided to", "will use", "architecture", "approach"]):
                decisions.append(f"- {msg.content[:200]}")

            # Identify errors and resolutions
            if any(keyword in content_lower for keyword in
                   ["error", "failed", "fixed", "resolved"]):
                errors.append(f"- {msg.content[:200]}")

            # Identify requirements
            if msg.role == "user" and any(keyword in content_lower for keyword in
                                          ["need", "want", "should", "must", "require"]):
                requirements.append(f"- {msg.content[:200]}")

        if requirements:
            summary_parts.append("Key Requirements:")
            summary_parts.extend(requirements[:5])  # Keep top 5
            summary_parts.append("")

        if decisions:
            summary_parts.append("Key Decisions:")
            summary_parts.extend(decisions[:5])
            summary_parts.append("")

        if errors:
            summary_parts.append("Issues Encountered:")
            summary_parts.extend(errors[:3])
            summary_parts.append("")

        summary_parts.append(f"Summarized {len(messages)} messages.")
        summary_parts.append("</conversation_summary>")

        return "\n".join(summary_parts)


class NoteManager:
    """
    Manages structured note-taking for long-horizon tasks.

    Instead of keeping everything in conversation context, persist
    notes externally and retrieve them as needed.
    """

    def __init__(self, notes_file: Optional[Path] = None):
        self.notes_file = notes_file or Path("NOTES.md")
        self.notes: Dict[str, List[str]] = {
            "decisions": [],
            "todos": [],
            "context": [],
            "learnings": []
        }

    def add_note(self, category: str, content: str):
        """Add a note to a specific category."""
        if category not in self.notes:
            self.notes[category] = []

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.notes[category].append(f"[{timestamp}] {content}")

    def get_notes(self, category: Optional[str] = None) -> Dict[str, List[str]]:
        """Retrieve notes, optionally filtered by category."""
        if category:
            return {category: self.notes.get(category, [])}
        return self.notes

    def save_to_file(self):
        """Persist notes to a markdown file."""
        content_parts = ["# Project Notes", ""]

        for category, items in self.notes.items():
            if items:
                content_parts.append(f"## {category.title()}")
                content_parts.append("")
                content_parts.extend(items)
                content_parts.append("")

        self.notes_file.write_text("\n".join(content_parts))

    def load_from_file(self):
        """Load notes from file."""
        if not self.notes_file.exists():
            return

        # Simple parsing - in real implementation, use proper markdown parser
        content = self.notes_file.read_text()
        print(f"Loaded notes from {self.notes_file}")

    def get_summary(self) -> str:
        """Get a token-efficient summary of notes."""
        summary_parts = []
        for category, items in self.notes.items():
            if items:
                summary_parts.append(f"{category.title()}: {len(items)} items")
        return " | ".join(summary_parts)


def demonstrate_compaction():
    """
    Demonstrates conversation compaction and note-taking strategies.
    """
    print("=" * 80)
    print("COMPACTION AND NOTE-TAKING DEMO")
    print("=" * 80)
    print()

    # Part 1: Conversation Compaction
    print("PART 1: Conversation Compaction")
    print("-" * 80)

    compactor = ConversationCompactor(max_tokens=10000)

    # Simulate a long conversation
    conversation = [
        ("user", "I need to build a REST API for a task management system"),
        ("assistant", "I'll help you build that. Let's start with the architecture. " * 20),
        ("user", "What database should we use?"),
        ("assistant", "I recommend PostgreSQL for its reliability... " * 30),
        ("user", "Let's use FastAPI for the framework"),
        ("assistant", "Great decision. FastAPI is excellent for APIs... " * 25),
        ("user", "I'm getting an error with the database connection"),
        ("assistant", "Let me help debug that. The error suggests... " * 35),
        ("user", "That fixed it, thanks!"),
        ("assistant", "Glad it's working. Now let's implement authentication... " * 40),
        ("user", "Should we use JWT tokens?"),
        ("assistant", "Yes, JWT is a good approach. Here's how to implement it... " * 45),
    ]

    for role, content in conversation:
        compactor.add_message(role, content)

    print(f"Total messages: {len(compactor.messages)}")
    print(f"Total tokens: {compactor.get_total_tokens():,}")
    print(f"Needs compaction: {compactor.needs_compaction()}")
    print()

    # Perform compaction
    print("Performing compaction (keeping 3 most recent messages)...")
    result = compactor.compact_conversation(keep_recent_count=3)
    print()
    print(f"Original tokens: {result.original_tokens:,}")
    print(f"Compressed tokens: {result.compressed_tokens:,}")
    print(f"Savings: {result.savings_percent:.1f}%")
    print()
    print("Summary created:")
    print(result.summary)
    print()

    # Part 2: Structured Note-Taking
    print("=" * 80)
    print("PART 2: Structured Note-Taking")
    print("-" * 80)

    note_mgr = NoteManager()

    # Add notes during a long workflow
    note_mgr.add_note("decisions", "Using FastAPI framework for REST API")
    note_mgr.add_note("decisions", "PostgreSQL as primary database")
    note_mgr.add_note("decisions", "JWT for authentication")

    note_mgr.add_note("context", "Client needs task management with user auth")
    note_mgr.add_note("context", "Database schema: users, tasks, projects tables")

    note_mgr.add_note("learnings", "Database connection error was due to missing env var")
    note_mgr.add_note("learnings", "FastAPI requires python 3.8+")

    note_mgr.add_note("todos", "Implement task CRUD endpoints")
    note_mgr.add_note("todos", "Add rate limiting")
    note_mgr.add_note("todos", "Write API documentation")

    print("Notes summary:", note_mgr.get_summary())
    print()

    print("Detailed notes by category:")
    print()
    for category, items in note_mgr.get_notes().items():
        if items:
            print(f"{category.upper()}:")
            for item in items:
                print(f"  {item}")
            print()

    print("=" * 80)
    print("KEY INSIGHTS")
    print("=" * 80)
    print("1. Compaction: Summarize old conversations to free up context")
    print("   - Keep recent messages intact (most relevant)")
    print("   - Preserve critical info: decisions, errors, requirements")
    print("   - Can achieve 70-90% token reduction")
    print()
    print("2. Note-Taking: Persist information externally")
    print("   - Agent can work for hours without keeping everything in context")
    print("   - Retrieve specific notes on-demand")
    print("   - Structured categories make retrieval efficient")
    print("=" * 80)


if __name__ == "__main__":
    demonstrate_compaction()
