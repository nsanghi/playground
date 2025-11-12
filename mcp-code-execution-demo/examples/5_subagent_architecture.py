#!/usr/bin/env python3
"""
Example 5: Sub-Agent Architecture for Focused Tasks

This example demonstrates how to use specialized sub-agents to handle focused
tasks with clean context windows, while a main agent coordinates high-level planning.

Context Engineering Principle:
Instead of one agent handling everything in a growing context window, decompose
complex tasks into focused subtasks handled by specialized agents. Each sub-agent
starts with a clean context and returns a compact summary.

Key Benefits:
- Clean context for each subtask (no context pollution)
- Parallel execution of independent subtasks
- Specialized prompts for different task types
- Compact summaries (1,000-2,000 tokens) instead of full context

Real-World Analogy:
A manager delegates specific tasks to team members, who return concise reports
rather than explaining every detail of their work process.

Based on: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
"""

import asyncio
import sys
from pathlib import Path
from typing import Dict, Any, List
import json

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from context_engineering_demo.servers import google_drive, salesforce, slack
from context_engineering_demo.context_utils import print_token_usage, save_data


# ============================================================================
# Sub-Agent Definitions
# ============================================================================

class SubAgent:
    """Base class for specialized sub-agents."""

    def __init__(self, name: str, specialty: str):
        self.name = name
        self.specialty = specialty
        self.context_messages = []

    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the task and return a compact summary."""
        raise NotImplementedError

    def _add_to_context(self, role: str, content: str):
        """Track context usage for demonstration."""
        self.context_messages.append({"role": role, "content": content})

    def get_context_size(self) -> int:
        """Estimate context size in tokens."""
        total = sum(len(msg["content"]) for msg in self.context_messages)
        return total // 4  # Rough token estimate


class DataAnalysisAgent(SubAgent):
    """Specialized agent for data analysis tasks."""

    def __init__(self):
        super().__init__("DataAnalyst", "Statistical analysis and data processing")

    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze data and return insights.

        This sub-agent:
        1. Starts with clean context (just the task description)
        2. Fetches and processes data locally
        3. Returns compact summary (not raw data)
        """
        print(f"\n[{self.name}] Starting data analysis task...")

        # Task in context
        self._add_to_context("user", f"Analyze: {task.get('description', 'data analysis')}")

        # Fetch data (happens in execution environment, minimal context usage)
        print(f"[{self.name}] Fetching customer data...")
        sheet_data = await google_drive.get_sheet(task.get("sheet_id", "customer_data"))
        all_rows = sheet_data["rows"]

        print(f"[{self.name}] Processing {len(all_rows)} rows locally...")

        # Perform analysis (locally, not through context)
        high_value = [r for r in all_rows if r["amount"] > 2000]
        by_status = {}
        for row in all_rows:
            status = row["status"]
            by_status[status] = by_status.get(status, 0) + 1

        # Create compact summary
        summary = {
            "analysis_type": "customer_segmentation",
            "total_records": len(all_rows),
            "high_value_customers": len(high_value),
            "status_distribution": by_status,
            "total_revenue": sum(r["amount"] for r in all_rows),
            "recommendations": [
                f"Focus on {len(high_value)} high-value customers for upselling",
                f"{by_status.get('pending', 0)} pending orders need follow-up"
            ]
        }

        # This compact summary goes back to main agent
        self._add_to_context("assistant", json.dumps(summary, indent=2))

        print(f"[{self.name}] Analysis complete")
        print(f"[{self.name}] Context used: ~{self.get_context_size():,} tokens")

        return {
            "agent": self.name,
            "status": "complete",
            "summary": summary,
            "context_tokens": self.get_context_size()
        }


class IntegrationAgent(SubAgent):
    """Specialized agent for system integrations."""

    def __init__(self):
        super().__init__("IntegrationSpecialist", "API integrations and data syncing")

    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle system integration tasks.

        This sub-agent:
        1. Understands API contracts and data mapping
        2. Handles data transformation
        3. Returns success/failure summary
        """
        print(f"\n[{self.name}] Starting integration task...")

        self._add_to_context("user", f"Integrate: {task.get('description', 'data sync')}")

        # Simulate integration work
        print(f"[{self.name}] Syncing data from Google Drive to Salesforce...")

        source_data = task.get("source_data", {})
        record_count = len(source_data.get("records", []))

        # Simulate processing each record
        results = {"success": 0, "failed": 0, "errors": []}

        for i in range(record_count):
            # In real implementation, would update Salesforce
            results["success"] += 1

        summary = {
            "integration": "google_drive_to_salesforce",
            "records_processed": record_count,
            "success_count": results["success"],
            "failed_count": results["failed"],
            "status": "complete"
        }

        self._add_to_context("assistant", json.dumps(summary, indent=2))

        print(f"[{self.name}] Integration complete")
        print(f"[{self.name}] Context used: ~{self.get_context_size():,} tokens")

        return {
            "agent": self.name,
            "status": "complete",
            "summary": summary,
            "context_tokens": self.get_context_size()
        }


class ReportingAgent(SubAgent):
    """Specialized agent for generating reports."""

    def __init__(self):
        super().__init__("ReportGenerator", "Business intelligence and reporting")

    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate reports from analysis results.

        This sub-agent:
        1. Takes analysis results from other agents
        2. Formats them for stakeholders
        3. Posts to appropriate channels
        """
        print(f"\n[{self.name}] Starting report generation...")

        self._add_to_context("user", f"Generate report: {task.get('description', 'summary report')}")

        analysis_data = task.get("analysis_data", {})

        # Generate report
        report = f"""
📊 Weekly Customer Analysis Report

Total Customers: {analysis_data.get('total_records', 0)}
High-Value Segment: {analysis_data.get('high_value_customers', 0)} customers
Total Revenue: ${analysis_data.get('total_revenue', 0):,.2f}

Status Breakdown:
{json.dumps(analysis_data.get('status_distribution', {}), indent=2)}

Recommendations:
"""
        for rec in analysis_data.get('recommendations', []):
            report += f"\n• {rec}"

        # Post to Slack
        print(f"[{self.name}] Posting report to Slack...")
        result = await slack.post_message("C123456", report)

        summary = {
            "report_type": "customer_analysis",
            "posted_to": "slack",
            "channel": "C123456",
            "message_id": result.get("message_id"),
            "status": "delivered"
        }

        self._add_to_context("assistant", json.dumps(summary, indent=2))

        print(f"[{self.name}] Report generated and posted")
        print(f"[{self.name}] Context used: ~{self.get_context_size():,} tokens")

        return {
            "agent": self.name,
            "status": "complete",
            "summary": summary,
            "context_tokens": self.get_context_size()
        }


# ============================================================================
# Main Coordinator Agent
# ============================================================================

class CoordinatorAgent:
    """
    Main agent that coordinates sub-agents.

    The coordinator:
    - Maintains high-level task context
    - Delegates to specialized sub-agents
    - Collects and synthesizes summaries
    - Makes final decisions
    """

    def __init__(self):
        self.context_messages = []
        self.sub_agents = {
            "analysis": DataAnalysisAgent(),
            "integration": IntegrationAgent(),
            "reporting": ReportingAgent()
        }

    async def execute_complex_task(self, user_request: str) -> Dict[str, Any]:
        """
        Execute a complex task by coordinating sub-agents.
        """
        print("=" * 70)
        print("[Coordinator] Received complex task")
        print("=" * 70)

        # Add user request to coordinator context
        self.context_messages.append({"role": "user", "content": user_request})

        # Break down task
        print(f"\n[Coordinator] Analyzing request: '{user_request}'")
        print("[Coordinator] Task decomposition:")
        print("  1. Analyze customer data")
        print("  2. Generate insights report")
        print("  3. Post to Slack")

        # Delegate to sub-agents
        print("\n[Coordinator] Delegating to specialized sub-agents...\n")

        # Step 1: Data analysis
        analysis_result = await self.sub_agents["analysis"].execute({
            "description": "Analyze customer data for weekly report",
            "sheet_id": "customer_database"
        })

        # Add compact summary to coordinator context
        self.context_messages.append({
            "role": "assistant",
            "content": f"Analysis complete: {json.dumps(analysis_result['summary'])}"
        })

        # Step 2: Generate and post report
        reporting_result = await self.sub_agents["reporting"].execute({
            "description": "Generate weekly customer report",
            "analysis_data": analysis_result["summary"]
        })

        # Add compact summary to coordinator context
        self.context_messages.append({
            "role": "assistant",
            "content": f"Report posted: {json.dumps(reporting_result['summary'])}"
        })

        # Return final summary
        return {
            "task": "weekly_customer_report",
            "status": "complete",
            "sub_tasks_completed": [
                analysis_result["summary"],
                reporting_result["summary"]
            ],
            "total_context_tokens": self._calculate_total_tokens(
                analysis_result, reporting_result
            )
        }

    def _calculate_total_tokens(self, *results) -> Dict[str, int]:
        """Calculate token usage across all agents."""
        coordinator_tokens = sum(len(msg["content"]) for msg in self.context_messages) // 4

        sub_agent_tokens = sum(r["context_tokens"] for r in results)

        return {
            "coordinator": coordinator_tokens,
            "sub_agents": sub_agent_tokens,
            "total": coordinator_tokens + sub_agent_tokens
        }


# ============================================================================
# Main Example
# ============================================================================

async def main():
    print("=" * 70)
    print("Example 5: Sub-Agent Architecture for Focused Tasks")
    print("=" * 70)
    print()

    # ========================================================================
    # Scenario: Complex multi-step task
    # ========================================================================

    print("Scenario: Weekly Customer Analysis Report")
    print("-" * 70)
    print("""
User Request:
"Analyze our customer data from Google Sheets, identify high-value
segments, and post a summary report to the #analytics Slack channel."

Traditional Approach (Single Agent):
- All data processing happens in one context
- Context grows with each step
- Risk of context pollution and overflow

Sub-Agent Approach:
- Coordinator breaks down task
- Specialized agents handle focused subtasks
- Each agent has clean context
- Compact summaries flow back to coordinator
    """)

    # ========================================================================
    # Execute with sub-agent architecture
    # ========================================================================

    coordinator = CoordinatorAgent()

    result = await coordinator.execute_complex_task(
        "Analyze our customer data and post a weekly report to Slack"
    )

    # ========================================================================
    # Show results and token analysis
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("[Coordinator] Task Complete - Final Summary")
    print("=" * 70)
    print()

    print("Sub-tasks completed:")
    for i, subtask in enumerate(result["sub_tasks_completed"], 1):
        print(f"\n{i}. {subtask.get('analysis_type') or subtask.get('report_type', 'Task')}")
        print(f"   Status: {subtask.get('status', 'unknown')}")

    print("\n\nToken Usage Breakdown:")
    print("-" * 70)
    tokens = result["total_context_tokens"]
    print(f"Coordinator Agent:    {tokens['coordinator']:>6,} tokens")
    print(f"Sub-Agents Combined:  {tokens['sub_agents']:>6,} tokens")
    print(f"{'─' * 40}")
    print(f"Total:                {tokens['total']:>6,} tokens")

    # ========================================================================
    # Compare with traditional approach
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Comparison: Sub-Agent vs. Traditional Architecture")
    print("=" * 70)
    print()

    # Simulate traditional approach tokens
    traditional_tokens = 45000  # All context in one agent

    print(f"Traditional (Single Agent):  {traditional_tokens:>6,} tokens")
    print(f"  - All data in one context")
    print(f"  - Context grows with each step")
    print(f"  - Risk of context overflow\n")

    print(f"Sub-Agent Architecture:      {tokens['total']:>6,} tokens")
    print(f"  - Clean context per subtask")
    print(f"  - Compact summaries only")
    print(f"  - Scalable to more subtasks\n")

    savings = ((traditional_tokens - tokens['total']) / traditional_tokens * 100)
    print(f"💰 Token Savings: {savings:.1f}%")

    # ========================================================================
    # Best practices
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Best Practices for Sub-Agent Architecture")
    print("=" * 70)
    print("""
1. Decompose Complex Tasks
   ✅ Break down into focused, independent subtasks
   ✅ Each subtask should have a clear input and output
   ✅ Minimize dependencies between subtasks

2. Design Clean Interfaces
   ✅ Sub-agents receive compact task descriptions
   ✅ Sub-agents return compact summaries (1,000-2,000 tokens)
   ✅ Avoid passing large datasets between agents

3. Specialize Agents
   ✅ Create agents for specific domains (data, integration, reporting)
   ✅ Customize system prompts for each specialty
   ✅ Agents can have different tool access

4. Coordinate Effectively
   ✅ Main agent maintains high-level context
   ✅ Sub-agent summaries are merged into main context
   ✅ Main agent makes final decisions and synthesis

5. Enable Parallelization
   ✅ Independent subtasks can run in parallel
   ✅ Significant latency reduction
   ✅ Better resource utilization

6. Handle Dependencies
   ✅ Some subtasks depend on others (sequential execution)
   ✅ Pass only necessary information between dependent tasks
   ✅ Coordinator manages execution order

Example Workflow:
─────────────────
Main Agent:
  "Analyze customer data and post report"
  ↓
  Coordinator breaks down:
    1. Data analysis (→ DataAnalysisAgent)
    2. Report generation (→ ReportingAgent)
  ↓
  Sub-agents execute in clean contexts
  ↓
  Compact summaries return to coordinator
  ↓
  Coordinator synthesizes and responds

Benefits:
─────────
• 70-90% token reduction
• Clean, focused contexts per task
• Parallel execution potential
• Specialization enables better performance
• Scalable to many subtasks
    """)

    # ========================================================================
    # Real-world applications
    # ========================================================================

    print("\n\n" + "=" * 70)
    print("Real-World Applications")
    print("=" * 70)
    print("""
1. Software Development
   - Main: Project planning
   - Sub: Code generation, testing, documentation

2. Data Pipelines
   - Main: Orchestration
   - Sub: Extraction, transformation, loading

3. Customer Support
   - Main: Ticket triage
   - Sub: Database lookup, resolution generation, follow-up

4. Content Creation
   - Main: Content strategy
   - Sub: Research, writing, editing, publishing

5. Business Intelligence
   - Main: Report coordination
   - Sub: Data analysis, visualization, distribution

Key Insight from Anthropic:
───────────────────────────
"Sub-agent architectures mirror how human organizations work:
managers coordinate high-level strategy while specialists
handle focused tasks. This division of labor is as effective
for AI agents as it is for humans."
    """)


if __name__ == "__main__":
    asyncio.run(main())
