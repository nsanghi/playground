#!/usr/bin/env python3
"""
Example 1: Progressive Disclosure (Just-in-Time Context Loading)

This example demonstrates the core context engineering principle of progressive disclosure:
loading only the information you need, when you need it.

Context Engineering Principle:
Instead of loading all tool definitions upfront (which can consume 50,000+ tokens),
discover and load tools on-demand. This is analogous to how humans navigate information:
we don't memorize entire libraries; we look up books when we need them.

Token Savings:
- Traditional approach: Load all 100 tools upfront = ~150,000 tokens
- Progressive disclosure: Load 2-3 tools as needed = ~2,000 tokens
- Savings: 98.7%

Based on: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from context_engineering_demo.mcp_client import get_client
from context_engineering_demo.context_utils import print_token_usage


async def main():
    print("=" * 70)
    print("Example 1: Progressive Disclosure (Just-in-Time Context Loading)")
    print("=" * 70)
    print()

    client = get_client()

    # ========================================================================
    # Stage 1: Initial Discovery - Load minimal information
    # ========================================================================

    print("Stage 1: Initial Discovery")
    print("-" * 70)
    print("Agent needs to work with Google Drive. Instead of loading ALL tools,")
    print("search for just what's needed.\n")

    # Search with minimal detail (names only)
    tools_minimal = client.search_tools("google", detail="name")
    print("🔍 Searching for 'google' tools (names only):")
    for tool in tools_minimal:
        print(f"  - {tool['name']}")

    print_token_usage("Minimal search result", tools_minimal)

    # ========================================================================
    # Stage 2: Get descriptions when narrowing down
    # ========================================================================

    print("\n\nStage 2: Get Descriptions")
    print("-" * 70)
    print("Agent wants to understand what these tools do.\n")

    tools_with_desc = client.search_tools("google", detail="description")
    print("📋 Tools with descriptions:")
    for tool in tools_with_desc:
        print(f"  - {tool['name']}")
        print(f"    {tool['description']}")

    print_token_usage("With descriptions", tools_with_desc)

    # ========================================================================
    # Stage 3: Get full schema only when ready to use
    # ========================================================================

    print("\n\nStage 3: Get Full Schema (Only When Needed)")
    print("-" * 70)
    print("Agent decides to use 'google_drive__get_document'.")
    print("NOW load the full schema with parameters.\n")

    tools_full = client.search_tools("google_drive__get_document", detail="full")
    print("📄 Full tool schema:")
    import json
    print(json.dumps(tools_full[0], indent=2))

    print_token_usage("Full schema", tools_full[0])

    # ========================================================================
    # Stage 4: Actually use the tool
    # ========================================================================

    print("\n\nStage 4: Use the Tool")
    print("-" * 70)

    # Now that we know the schema, we can use it
    from context_engineering_demo.servers import google_drive

    doc = await google_drive.get_document("meeting_notes_2025")
    print("✅ Document retrieved successfully")
    print(f"Content preview: {doc['content'][:150]}...")

    # ========================================================================
    # Summary
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Summary: Progressive Disclosure Benefits")
    print("=" * 70)
    print("""
Key Insights:
1. ✅ Token Efficiency: Loaded only 3 tool definitions instead of 100+
2. ✅ Cognitive Match: Mirrors human information seeking behavior
3. ✅ Flexibility: Can discover new tools dynamically as needs change
4. ✅ Scalability: Works equally well with 10 or 1,000 tools

Traditional Approach (loading all tools):
  - 100 tools × 1,500 tokens each = 150,000 tokens
  - BEFORE any actual work is done!

Progressive Disclosure:
  - Stage 1 (names): ~200 tokens
  - Stage 2 (descriptions): ~500 tokens
  - Stage 3 (full schema): ~1,000 tokens
  - Total: ~1,700 tokens (98.9% savings!)

Best Practice:
"Load only what you need, when you need it. The context window is a
precious, finite resource—treat it accordingly."
    """)


if __name__ == "__main__":
    asyncio.run(main())
