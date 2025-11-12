"""
Context Engineering Demo

Demonstrates effective context management techniques for AI agents
based on Anthropic's blog post on effective context engineering.
"""

from .system_prompt_optimization import (
    create_structured_prompt,
    demonstrate_prompt_optimization
)
from .just_in_time_context import (
    DocumentIndex,
    demonstrate_jit_retrieval
)
from .compaction_notes import (
    ConversationCompactor,
    NoteManager,
    demonstrate_compaction
)
from .sub_agent_demo import (
    CoordinatorAgent,
    AgentType,
    demonstrate_sub_agents
)

__version__ = "0.1.0"

__all__ = [
    "create_structured_prompt",
    "demonstrate_prompt_optimization",
    "DocumentIndex",
    "demonstrate_jit_retrieval",
    "ConversationCompactor",
    "NoteManager",
    "demonstrate_compaction",
    "CoordinatorAgent",
    "AgentType",
    "demonstrate_sub_agents",
]
