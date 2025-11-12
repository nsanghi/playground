#!/usr/bin/env python3
"""
Example 3: Compaction Strategies for Long-Running Tasks

This example demonstrates conversation compaction: a technique for managing
long-running tasks that approach context window limits.

Context Engineering Principle:
When nearing the context window limit, summarize the conversation's contents
and restart with a fresh context window containing only the summary. This allows
agents to work on tasks that would otherwise exceed context limits.

Real-World Scenario:
An agent debugging a complex issue may:
- Try multiple approaches (some fail, some succeed)
- Generate extensive error logs
- Iterate through many tool calls

Without compaction, the context fills with redundant information. With compaction,
we preserve critical decisions while discarding verbose outputs.

Key Insight:
"Context Rot" - as context grows, model performance degrades. The solution is to
periodically compact, preserving high-signal information while discarding low-signal
redundancy.

Based on: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from context_engineering_demo.context_utils import (
    ConversationCompactor,
    estimate_tokens,
    print_token_usage
)


def simulate_long_conversation(compactor: ConversationCompactor):
    """
    Simulate a long debugging session with many messages.
    This demonstrates the type of conversation that would benefit from compaction.
    """

    # Initial user request
    compactor.add_message("user", "Help me debug why the payment processing is failing for European customers.")

    # Assistant exploring the problem
    compactor.add_message("assistant", "I'll help debug the payment issue. Let me start by checking the payment logs.")

    # Verbose tool output (typical of real debugging)
    compactor.add_message("tool", """
    Payment Log Entries (1000 lines):
    [2025-11-12 10:01:23] INFO: Processing payment for customer EU_12345
    [2025-11-12 10:01:24] INFO: Validating credit card
    [2025-11-12 10:01:25] ERROR: Currency conversion failed: EUR to USD
    [2025-11-12 10:01:25] STACK TRACE:
        at CurrencyConverter.convert(converter.py:145)
        at PaymentProcessor.process(processor.py:89)
        at APIHandler.handle_payment(api.py:234)
    [2025-11-12 10:01:26] INFO: Retrying with fallback...
    [... 980 more log lines ...]
    """)

    # First hypothesis (wrong)
    compactor.add_message("assistant", "The logs show a currency conversion error. This might be a configuration issue with the currency API. Let me check the API credentials.")

    compactor.add_message("tool", "API credentials are valid. Last successful call: 2025-11-12 09:30:15")

    compactor.add_message("assistant", "Credentials are fine. Let me check if there's a rate limiting issue.")

    compactor.add_message("tool", "Rate limit status: 145/1000 requests used today. No rate limiting.")

    # Second hypothesis (wrong)
    compactor.add_message("assistant", "Not rate limiting. Let me examine the currency conversion logic in the code.")

    compactor.add_message("tool", """
    # Currency conversion code (200 lines)
    class CurrencyConverter:
        def __init__(self, api_key):
            self.api_key = api_key
            self.cache = {}

        def convert(self, amount, from_currency, to_currency):
            # ... 180 more lines of implementation details ...
    """)

    compactor.add_message("assistant", "I see the code uses a cache. Let me check if the cache has stale data.")

    # CRITICAL FINDING (this should be preserved in compaction)
    compactor.add_message("tool", "Cache inspection: EUR exchange rate last updated 2025-10-15 (28 days ago). Cache TTL is set to 30 days, but the rates have changed significantly.")

    compactor.add_message("assistant", """
    DECISION: Found the root cause! The cache TTL for exchange rates is too long (30 days).
    Given market volatility, this should be at most 24 hours.

    The payment processor is using stale exchange rates, causing validation failures
    when the actual charge amount doesn't match the quoted amount.

    Solution: Update cache TTL from 30 days to 24 hours in config.py
    """)

    # More verbose output from implementing the fix
    compactor.add_message("tool", """
    Modified config.py:
    - EXCHANGE_RATE_CACHE_TTL = 86400 * 30  # Old: 30 days
    + EXCHANGE_RATE_CACHE_TTL = 86400        # New: 24 hours

    Running tests...
    TestPaymentProcessing::test_eur_payment ... OK
    TestPaymentProcessing::test_gbp_payment ... OK
    TestPaymentProcessing::test_jpy_payment ... OK
    [... 50 more passing tests ...]
    """)

    compactor.add_message("assistant", "Fixed! Updated the cache TTL to 24 hours. All tests passing. The issue is resolved.")

    compactor.add_message("user", "Great! Can you also check if this affects other currencies?")

    compactor.add_message("assistant", "Yes, this affects all non-USD currencies. The fix applies to all currency conversions since they all use the same cache configuration.")


async def main():
    print("=" * 70)
    print("Example 3: Compaction Strategies for Long-Running Tasks")
    print("=" * 70)
    print()

    # ========================================================================
    # Stage 1: Simulate a long conversation
    # ========================================================================

    print("Stage 1: Simulating Long Debugging Session")
    print("-" * 70)
    print()

    # Create a compactor with a modest context limit for demonstration
    compactor = ConversationCompactor(max_tokens=10000)

    # Simulate the conversation
    simulate_long_conversation(compactor)

    total_messages = len(compactor.messages)
    total_tokens = compactor.estimate_current_tokens()

    print(f"Conversation contains {total_messages} messages")
    print(f"Estimated tokens: {total_tokens:,}")
    print(f"Context limit: {compactor.max_tokens:,}")
    print(f"Usage: {(total_tokens / compactor.max_tokens * 100):.1f}%")

    if compactor.needs_compaction():
        print("\n⚠️  Compaction recommended! Context is at 80%+ capacity")

    # Show a few sample messages
    print("\n\nSample messages from conversation:")
    print("-" * 70)
    for i, msg in enumerate(compactor.messages[:3], 1):
        preview = msg["content"][:100].replace("\n", " ")
        print(f"{i}. [{msg['role']}] {preview}...")

    print(f"... ({total_messages - 6} more messages) ...")

    for i, msg in enumerate(compactor.messages[-3:], total_messages - 2):
        preview = msg["content"][:100].replace("\n", " ")
        print(f"{i}. [{msg['role']}] {preview}...")

    # ========================================================================
    # Stage 2: Perform compaction
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Stage 2: Performing Compaction")
    print("=" * 70)
    print()

    print("Compacting conversation...")
    print("Preserving: 5 most recent messages (verbatim)")
    print("Summarizing: Older messages\n")

    summary = compactor.compact(preserve_recent=5)

    print("Compaction Summary:")
    print("-" * 70)
    print(summary)

    # Show new token usage
    new_tokens = compactor.estimate_current_tokens()
    tokens_saved = total_tokens - new_tokens
    percent_saved = (tokens_saved / total_tokens * 100) if total_tokens > 0 else 0

    print(f"\n\nResults:")
    print(f"  Before: {total_tokens:,} tokens")
    print(f"  After:  {new_tokens:,} tokens")
    print(f"  Saved:  {tokens_saved:,} tokens ({percent_saved:.1f}%)")

    # ========================================================================
    # Stage 3: What to preserve vs. discard
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Stage 3: What to Preserve vs. Discard")
    print("=" * 70)
    print("""
When compacting conversations, follow these guidelines:

✅ PRESERVE:
  - Critical decisions and architectural choices
  - Root cause findings and key insights
  - Current task context and goals
  - Recent conversation flow (last 5-10 messages)
  - Important error messages that led to solutions

❌ DISCARD:
  - Redundant tool outputs (e.g., logs from fixed bugs)
  - Verbose code listings that are no longer relevant
  - Dead-end explorations that didn't yield insights
  - Repetitive error messages
  - Intermediate data that's no longer needed

Example from our debugging session:
  ✅ Keep: "Found the root cause! Cache TTL is too long (30 days)"
  ❌ Discard: 1000 lines of payment logs
  ❌ Discard: Wrong hypotheses about API credentials
  ❌ Discard: 200 lines of code listing
  ✅ Keep: "Solution: Update cache TTL to 24 hours"
    """)

    # ========================================================================
    # Stage 4: Best practices
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Best Practices for Compaction")
    print("=" * 70)
    print("""
1. Monitor Context Usage
   - Track token usage throughout the conversation
   - Trigger compaction at 70-80% capacity (before hitting limits)

2. Use Smart Thresholds
   - Don't wait until 100% to compact
   - Context rot begins well before the hard limit

3. Automate When Possible
   - Use the model itself to summarize conversations
   - Prompt: "Summarize this conversation, preserving key decisions..."

4. Preserve Recent Context
   - Always keep the last 5-10 messages verbatim
   - This maintains conversation flow and immediate context

5. Test Compaction Impact
   - Verify that compacted context still enables task completion
   - Ensure critical information wasn't lost

6. Consider Alternatives
   - Structured note-taking (see Example 4)
   - Sub-agent architecture (see Example 5)
   - Hybrid approaches combining multiple techniques
    """)

    # ========================================================================
    # Stage 5: Real-world application
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Real-World Application: Claude Playing Pokémon")
    print("=" * 70)
    print("""
From the Anthropic blog:

When Claude played Pokémon, it needed to maintain state across thousands
of game steps. The solution combined:

1. Compaction: Summarizing previous gameplay when nearing context limits
2. Note-taking: Storing strategic decisions in persistent memory
3. Progressive disclosure: Loading only relevant game state

Result: Claude successfully played through extended gameplay sessions that
would have otherwise exceeded context limits.

Key insight: "Treat context as a precious, finite resource—much like
human working memory."
    """)


if __name__ == "__main__":
    asyncio.run(main())
