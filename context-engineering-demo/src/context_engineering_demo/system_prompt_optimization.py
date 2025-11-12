"""
System Prompt Optimization

Demonstrates structured prompt organization using XML tags and markdown headers
for effective context management. The key is finding the right balance between
overly specific hardcoded logic and vague guidance.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class PromptSection:
    """Represents a structured section of a system prompt."""

    tag: str
    content: str
    subsections: Optional[List['PromptSection']] = None


def create_structured_prompt(
    background: str,
    instructions: List[str],
    tool_guidance: Dict[str, str],
    few_shot_examples: Optional[List[Dict[str, str]]] = None
) -> str:
    """
    Create a well-structured system prompt using XML tags.

    This demonstrates the principle of organizing prompts into clear sections:
    - Background information provides context
    - Instructions provide clear directives
    - Tool guidance helps with tool selection
    - Few-shot examples demonstrate expected behavior

    Args:
        background: Context and background information
        instructions: List of instruction items
        tool_guidance: Dictionary mapping tool names to usage guidance
        few_shot_examples: Optional list of example interactions

    Returns:
        A structured prompt string with XML tags
    """
    prompt_parts = []

    # Background section
    prompt_parts.append("<background_information>")
    prompt_parts.append(background)
    prompt_parts.append("</background_information>")
    prompt_parts.append("")

    # Instructions section
    prompt_parts.append("<instructions>")
    for i, instruction in enumerate(instructions, 1):
        prompt_parts.append(f"{i}. {instruction}")
    prompt_parts.append("</instructions>")
    prompt_parts.append("")

    # Tool guidance section (using Markdown headers)
    if tool_guidance:
        prompt_parts.append("## Tool Guidance")
        prompt_parts.append("")
        for tool_name, guidance in tool_guidance.items():
            prompt_parts.append(f"### {tool_name}")
            prompt_parts.append(guidance)
            prompt_parts.append("")

    # Few-shot examples section
    if few_shot_examples:
        prompt_parts.append("<examples>")
        for example in few_shot_examples:
            prompt_parts.append("<example>")
            if "user" in example:
                prompt_parts.append(f"User: {example['user']}")
            if "assistant" in example:
                prompt_parts.append(f"Assistant: {example['assistant']}")
            prompt_parts.append("</example>")
            prompt_parts.append("")
        prompt_parts.append("</examples>")

    return "\n".join(prompt_parts)


def demonstrate_prompt_optimization():
    """
    Demonstrates creating an optimized system prompt for a code review agent.

    This example shows:
    1. Clear background context
    2. Structured instructions
    3. Tool-specific guidance
    4. Canonical few-shot examples (not exhaustive edge cases)
    """
    background = """You are a code review assistant. Your role is to analyze code
changes and provide constructive feedback focusing on:
- Code quality and maintainability
- Potential bugs or security issues
- Performance considerations
- Best practices adherence"""

    instructions = [
        "Analyze the provided code diff carefully",
        "Identify specific issues with line references",
        "Provide actionable suggestions, not just criticism",
        "Prioritize high-impact issues over minor style points",
        "Keep feedback concise and token-efficient"
    ]

    tool_guidance = {
        "read_file": """Use this tool to examine the full file context when the diff
alone is insufficient. Avoid reading files unnecessarily as this consumes tokens.
Only read files when you need to understand broader context or dependencies.""",

        "search_codebase": """Use this to find similar patterns or usage examples.
This is valuable for understanding conventions, but limit searches to specific,
targeted queries rather than broad explorations.""",

        "run_tests": """Execute relevant tests to verify behavior. Focus on tests
directly related to the changes rather than running the entire test suite."""
    }

    few_shot_examples = [
        {
            "user": "Review this function that processes user input",
            "assistant": """Line 23: The user input is not sanitized before database insertion.
This creates a SQL injection vulnerability.

Suggestion: Use parameterized queries:
```python
cursor.execute("INSERT INTO users (name) VALUES (?)", (user_input,))
```

Line 31: Consider adding input length validation to prevent DoS attacks."""
        },
        {
            "user": "Is this code change safe?",
            "assistant": """I need more context. Using read_file to examine the
full implementation..."""
        }
    ]

    prompt = create_structured_prompt(
        background=background,
        instructions=instructions,
        tool_guidance=tool_guidance,
        few_shot_examples=few_shot_examples
    )

    print("=" * 80)
    print("OPTIMIZED SYSTEM PROMPT EXAMPLE")
    print("=" * 80)
    print(prompt)
    print("\n" + "=" * 80)
    print("\nKey Principles Demonstrated:")
    print("1. Structured organization with XML tags and Markdown headers")
    print("2. Clear, actionable instructions at the right 'altitude'")
    print("3. Token-efficient tool guidance (when to use, when to avoid)")
    print("4. Canonical examples showing expected behavior patterns")
    print("=" * 80)

    return prompt


if __name__ == "__main__":
    demonstrate_prompt_optimization()
