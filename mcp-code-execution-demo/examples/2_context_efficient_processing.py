#!/usr/bin/env python3
"""
Example 2: Context-Efficient Data Processing

This example demonstrates how to process large datasets locally without passing
all data through the model's context window multiple times.

Context Engineering Principle:
Data should be filtered, aggregated, and transformed locally (in the execution
environment) before results flow back through the model. This avoids the "intermediate
result bloat" problem where the same data passes through the context multiple times.

Real-World Scenario:
- Fetch a 100-row spreadsheet from Google Sheets (could be 50,000+ tokens)
- Filter for specific criteria locally
- Calculate statistics locally
- Return only a summary to the model (< 500 tokens)

Token Savings: 99%+

Based on: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from context_engineering_demo.servers import google_drive
from context_engineering_demo.context_utils import (
    print_token_usage,
    filter_large_dataset,
    create_compact_summary
)


async def main():
    print("=" * 70)
    print("Example 2: Context-Efficient Data Processing")
    print("=" * 70)
    print()

    # ========================================================================
    # Stage 1: Fetch large dataset (happens in execution environment)
    # ========================================================================

    print("Stage 1: Fetching Large Dataset")
    print("-" * 70)
    print("Fetching sales data from Google Sheets...\n")

    sheet_data = await google_drive.get_sheet("sales_pipeline_2025")
    all_rows = sheet_data["rows"]

    print(f"✅ Retrieved {len(all_rows)} rows from Google Sheets")
    print(f"Sample row: {all_rows[0]}\n")

    # Calculate token cost if this data went through the model
    import json
    full_data_str = json.dumps(all_rows, indent=2)
    print_token_usage("Full dataset (if sent to model)", full_data_str)

    # ========================================================================
    # Stage 2: Local Processing - Filter data
    # ========================================================================

    print("\n\nStage 2: Local Data Processing")
    print("-" * 70)
    print("Processing data LOCALLY (not through model context)...\n")

    # Filter for high-priority pending orders
    high_priority_pending = [
        row for row in all_rows
        if row["status"] == "pending" and row["priority"] == "high"
    ]

    print(f"✅ Filtered {len(all_rows)} rows → {len(high_priority_pending)} high-priority pending")

    # Calculate statistics locally
    total_amount = sum(row["amount"] for row in high_priority_pending)
    avg_amount = total_amount / len(high_priority_pending) if high_priority_pending else 0

    # Group by customer
    by_customer = {}
    for row in high_priority_pending:
        customer = row["customer"]
        if customer not in by_customer:
            by_customer[customer] = {"count": 0, "total": 0}
        by_customer[customer]["count"] += 1
        by_customer[customer]["total"] += row["amount"]

    # ========================================================================
    # Stage 3: Return compact summary to model
    # ========================================================================

    print("\n\nStage 3: Compact Summary (This is what the model sees)")
    print("-" * 70)

    summary = {
        "analysis": "High-Priority Pending Orders",
        "statistics": {
            "total_orders": len(high_priority_pending),
            "total_amount": f"${total_amount:,.2f}",
            "average_amount": f"${avg_amount:,.2f}",
            "unique_customers": len(by_customer)
        },
        "top_customers": sorted(
            [{"customer": k, **v} for k, v in by_customer.items()],
            key=lambda x: x["total"],
            reverse=True
        )[:3],
        "sample_orders": high_priority_pending[:3]
    }

    print(json.dumps(summary, indent=2))

    print_token_usage("Summary sent to model", summary)

    # ========================================================================
    # Stage 4: Demonstrate the token savings
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Token Savings Analysis")
    print("=" * 70)

    # Calculate tokens for different approaches
    full_tokens = len(full_data_str) // 4
    summary_tokens = len(json.dumps(summary)) // 4

    print(f"""
Approach Comparison:

Traditional Approach (loading all data into context):
  1. Fetch data: {full_tokens:,} tokens
  2. Model processes data: {full_tokens:,} tokens (data in context)
  3. Model generates summary: {full_tokens:,} tokens (data still in context)
  4. Update Salesforce: {full_tokens:,} tokens (data still in context)
  ───────────────────────────────────────────────
  Total: {full_tokens * 4:,} tokens

Context-Efficient Approach (local processing):
  1. Fetch data: (stays in execution environment, 0 context tokens)
  2. Process locally: (0 context tokens)
  3. Return summary: {summary_tokens:,} tokens
  4. Model works with summary: {summary_tokens:,} tokens
  ───────────────────────────────────────────────
  Total: {summary_tokens * 2:,} tokens

SAVINGS: {((full_tokens * 4 - summary_tokens * 2) / (full_tokens * 4) * 100):.1f}%
    """)

    # ========================================================================
    # Stage 5: Advanced pattern - Progressive filtering
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Advanced Pattern: Progressive Filtering")
    print("=" * 70)
    print("""
For even better efficiency, use progressive filtering:

1. First, get counts and metadata (minimal tokens)
2. If needed, get a sample of results (moderate tokens)
3. Only load full data if absolutely necessary (maximum tokens)
    """)

    # Example: Use the helper function for automatic summarization
    filtered_summary = filter_large_dataset(
        all_rows,
        lambda row: row["status"] == "pending",
        return_summary=True
    )

    print("\nAutomatic summary with filter_large_dataset():")
    print(json.dumps(filtered_summary, indent=2))

    print("\n\n" + "=" * 70)
    print("Key Takeaways")
    print("=" * 70)
    print("""
1. ✅ Process data locally, not through the model
2. ✅ Return summaries and statistics, not raw data
3. ✅ Use progressive disclosure: metadata → sample → full data
4. ✅ Filter and aggregate at the source when possible

Best Practice:
"Find the smallest set of high-signal tokens that maximize the
likelihood of the desired outcome."

In this example:
- We processed 100 rows (25,000+ tokens if passed through model)
- Returned a 500-token summary
- Saved 98%+ tokens while providing all necessary information
    """)


if __name__ == "__main__":
    asyncio.run(main())
