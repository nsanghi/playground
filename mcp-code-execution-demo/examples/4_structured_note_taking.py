#!/usr/bin/env python3
"""
Example 4: Structured Note-Taking for Persistent Memory

This example demonstrates how agents can maintain persistent memory outside
the context window by writing structured notes to storage.

Context Engineering Principle:
Instead of keeping all information in the context window, agents can write
notes to persistent storage. These notes act as an external memory system,
allowing the agent to "remember" across sessions while using minimal tokens.

Key Insight:
- Storing a note's key/identifier in context: ~10 tokens
- Storing the full note in context: potentially thousands of tokens
- Savings: 99%+ for large knowledge bases

Real-World Analogy:
Humans don't keep everything in working memory. We write notes, create
documentation, and refer back to it when needed. AI agents should do the same.

Based on: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
"""

import asyncio
import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from context_engineering_demo.servers import google_drive, salesforce
from context_engineering_demo.context_utils import MemoryStore, print_token_usage


async def main():
    print("=" * 70)
    print("Example 4: Structured Note-Taking for Persistent Memory")
    print("=" * 70)
    print()

    # ========================================================================
    # Stage 1: Initialize memory store
    # ========================================================================

    print("Stage 1: Initialize Persistent Memory")
    print("-" * 70)
    print()

    memory = MemoryStore(workspace_dir="./mcp-code-execution-demo/workspace")

    print(f"Memory initialized at: {memory.workspace_dir}")
    print(f"Notes file: {memory.notes_file}\n")

    # ========================================================================
    # Stage 2: Analyze data and save findings
    # ========================================================================

    print("\nStage 2: Analyze Customer Data and Save Findings")
    print("-" * 70)
    print()

    print("Fetching customer data from Google Sheets...")
    sheet_data = await google_drive.get_sheet("customer_database")
    all_customers = sheet_data["rows"]

    print(f"Retrieved {len(all_customers)} customer records\n")

    # Perform analysis locally (not through model context)
    high_value_customers = [c for c in all_customers if c["amount"] > 2000]
    pending_followups = [c for c in all_customers if c["status"] == "pending"]

    # Calculate various metrics
    analysis = {
        "total_customers": len(all_customers),
        "high_value_count": len(high_value_customers),
        "pending_followups": len(pending_followups),
        "total_revenue": sum(c["amount"] for c in all_customers),
        "average_order_value": sum(c["amount"] for c in all_customers) / len(all_customers),
        "high_value_customers": [
            {"id": c["id"], "customer": c["customer"], "amount": c["amount"]}
            for c in sorted(high_value_customers, key=lambda x: x["amount"], reverse=True)[:5]
        ],
        "analysis_date": "2025-11-12"
    }

    print("Analysis complete. Saving to memory...\n")

    # Save analysis to memory (instead of keeping in context)
    memory.save_note(
        "customer_analysis_2025_q4",
        analysis,
        metadata={
            "type": "analysis",
            "quarter": "2025-Q4",
            "source": "google_sheets"
        }
    )

    print("✅ Analysis saved to memory")

    # ========================================================================
    # Stage 3: Demonstrate token savings
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Stage 3: Token Savings Demonstration")
    print("=" * 70)
    print()

    # Show what would be in context vs. what actually is
    full_data = {
        "all_customers": all_customers,
        "analysis": analysis
    }

    print("Option 1: Keep everything in context")
    print("-" * 70)
    print_token_usage("Full data in context", full_data)

    print("\n\nOption 2: Use memory store (just keep the key)")
    print("-" * 70)
    memory_reference = {
        "note_key": "customer_analysis_2025_q4",
        "summary": f"Analysis of {analysis['total_customers']} customers with {analysis['high_value_count']} high-value"
    }
    print_token_usage("Memory reference in context", memory_reference)

    full_tokens = len(json.dumps(full_data)) // 4
    ref_tokens = len(json.dumps(memory_reference)) // 4
    savings = ((full_tokens - ref_tokens) / full_tokens * 100) if full_tokens > 0 else 0

    print(f"\n💰 Token savings: {savings:.1f}%")

    # ========================================================================
    # Stage 4: Retrieve from memory when needed
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Stage 4: Retrieve from Memory When Needed")
    print("=" * 70)
    print()

    # Later in the conversation, retrieve the analysis
    print("Later in conversation...")
    print("User asks: 'What were our high-value customers from Q4?'\n")

    print("Agent thinks: 'I saved this as customer_analysis_2025_q4'")
    print("Retrieving from memory...\n")

    retrieved_analysis = memory.get_note("customer_analysis_2025_q4")

    print("✅ Retrieved from memory")
    print("\nHigh-value customers:")
    for customer in retrieved_analysis["high_value_customers"]:
        print(f"  - {customer['customer']}: ${customer['amount']:,.2f}")

    # ========================================================================
    # Stage 5: Search and discovery
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Stage 5: Search and Discovery")
    print("=" * 70)
    print()

    # Save a few more notes to demonstrate search
    memory.save_note(
        "product_roadmap_2025",
        {"q1": "Feature A", "q2": "Feature B", "q3": "Feature C", "q4": "Feature D"},
        metadata={"type": "roadmap", "year": "2025"}
    )

    memory.save_note(
        "bug_analysis_auth_system",
        {"issue": "OAuth timeout", "solution": "Increase timeout to 30s", "resolved": True},
        metadata={"type": "bug_analysis", "component": "auth"}
    )

    # Get memory summary (token-efficient)
    print("Getting memory summary (shows what's available without loading content):")
    summary = memory.get_summary()
    print(json.dumps(summary, indent=2))

    print_token_usage("Memory summary", summary)

    # Search for specific notes
    print("\n\nSearching for 'analysis' notes:")
    results = memory.search_notes("analysis")
    for result in results:
        print(f"  - {result['key']}")
        print(f"    Metadata: {result['metadata']}")

    # ========================================================================
    # Stage 6: Multi-session continuity
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Stage 6: Multi-Session Continuity")
    print("=" * 70)
    print("""
Notes persist across sessions, enabling:

Session 1 (Monday):
  Agent: "I've analyzed Q4 customer data and saved findings."
  [Saves customer_analysis_2025_q4]

Session 2 (Tuesday):
  User: "What were those Q4 findings?"
  Agent: "Let me check my notes... [retrieves customer_analysis_2025_q4]"
  Agent: "Found it! Here are the Q4 insights..."

Session 3 (Wednesday):
  User: "Compare Q4 to Q3"
  Agent: "I have Q4 data in my notes. Let me fetch Q3..."
  [Retrieves Q4 from notes, fetches Q3 fresh]

Benefits:
  ✅ Zero tokens needed to maintain knowledge between sessions
  ✅ Agent builds institutional memory over time
  ✅ Can reference past work without re-doing analysis
  ✅ Scales to hundreds or thousands of notes
    """)

    # ========================================================================
    # Stage 7: Best practices
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Best Practices for Structured Note-Taking")
    print("=" * 70)
    print("""
1. Use Descriptive Keys
   ✅ Good: "customer_analysis_2025_q4"
   ❌ Bad: "data1"

2. Include Metadata
   - Makes notes searchable and discoverable
   - Helps understand context without loading content
   - Example: {"type": "analysis", "date": "2025-11-12", "source": "crm"}

3. Store Summaries, Not Just Raw Data
   - Process and analyze before storing
   - Store insights, not just facts
   - Future agent should get value immediately

4. Keep Memory Summary in Context
   - Maintain a lightweight index of available notes
   - Costs ~100 tokens, saves thousands
   - Enables discovery: "What notes do I have about customers?"

5. Combine with Other Techniques
   - Use with compaction for long tasks
   - Use with progressive disclosure for tool discovery
   - Part of a comprehensive context engineering strategy

6. Design for Retrieval
   - Structure notes for easy querying
   - Use consistent schemas
   - Consider what future-you will need to know

Real-World Example: Claude Playing Pokémon
──────────────────────────────────────────
From Anthropic's research, Claude maintained strategic notes like:

  - "team_composition": Current Pokémon team and levels
  - "gym_progress": Which gyms defeated, which remain
  - "item_inventory": Important items and their locations
  - "strategy_notes": Battle strategies and type advantages

This allowed Claude to play across thousands of game steps without
exceeding context limits. The notes cost ~200 tokens total, while
keeping everything in context would have cost 50,000+ tokens.
    """)

    # ========================================================================
    # Summary
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Summary")
    print("=" * 70)
    print("""
Structured note-taking is a foundational context engineering technique:

Key Benefits:
  • 99%+ token reduction for persistent knowledge
  • Multi-session continuity (memory across conversations)
  • Scalable to large knowledge bases
  • Mirrors human cognitive patterns (external memory)

When to Use:
  • Information needed across multiple sessions
  • Analysis results that may be referenced later
  • Accumulated knowledge during long tasks
  • Any data that doesn't need to be in active context

Remember:
"The smallest set of high-signal tokens that maximize the likelihood
of the desired outcome."

In this case: Store a 10-token key instead of a 10,000-token document.
    """)


if __name__ == "__main__":
    asyncio.run(main())
