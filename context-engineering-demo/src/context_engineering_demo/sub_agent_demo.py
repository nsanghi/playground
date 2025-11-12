"""
Sub-Agent Architecture

Demonstrates how specialized sub-agents handle focused tasks with clean contexts,
returning condensed summaries to the main coordinator.

This is similar to how a manager delegates tasks to specialists, receiving only
the essential results rather than every detail of the work.
"""

from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from enum import Enum


class AgentType(Enum):
    """Types of specialized agents."""

    COORDINATOR = "coordinator"  # Main agent that coordinates sub-agents
    CODE_ANALYZER = "code_analyzer"  # Analyzes code for issues
    TEST_RUNNER = "test_runner"  # Runs tests
    DOCUMENTATION = "documentation"  # Handles documentation tasks
    SEARCH = "search"  # Searches codebase


@dataclass
class AgentTask:
    """A task to be executed by a sub-agent."""

    task_id: str
    agent_type: AgentType
    description: str
    context: Dict[str, Any]  # Minimal context needed


@dataclass
class AgentResult:
    """
    Result from a sub-agent execution.

    Key principle: Results are CONDENSED (1000-2000 tokens),
    not the full detailed output.
    """

    task_id: str
    agent_type: AgentType
    success: bool
    summary: str  # Condensed summary, not full output
    key_findings: List[str]
    tokens_used: int
    raw_output_size: int  # Size of actual work done


class SubAgent:
    """
    Base class for specialized sub-agents.

    Each sub-agent:
    1. Receives a focused task with minimal context
    2. Executes in isolation (clean context)
    3. Returns a condensed summary to coordinator
    """

    def __init__(self, agent_type: AgentType):
        self.agent_type = agent_type

    def execute(self, task: AgentTask) -> AgentResult:
        """Execute the task and return condensed results."""
        raise NotImplementedError


class CodeAnalyzerAgent(SubAgent):
    """Specialized agent for analyzing code quality and issues."""

    def __init__(self):
        super().__init__(AgentType.CODE_ANALYZER)

    def execute(self, task: AgentTask) -> AgentResult:
        """
        Analyze code and return condensed findings.

        Real implementation would:
        - Read and analyze files
        - Run linters
        - Check for patterns
        - Generate detailed report (10,000+ tokens)

        But returns only:
        - High-level summary
        - Key issues found
        - Actionable recommendations
        """
        # Simulate analysis of files
        files = task.context.get("files", [])

        # Simulate finding issues (in real implementation, this would be actual analysis)
        key_findings = [
            "Found 3 security vulnerabilities in authentication.py:45-67",
            "Detected 5 code quality issues (complexity, duplication)",
            "Missing error handling in 2 critical paths",
            "12 style violations (auto-fixable)"
        ]

        # The actual analysis might generate 10,000 tokens of detailed output
        # But we return only a condensed summary
        summary = f"""Analyzed {len(files)} files.
Critical Issues: 3 security vulnerabilities require immediate attention.
Quality Issues: 5 moderate complexity/duplication issues.
Style: 12 minor violations (auto-fixable).

Recommend: Fix security issues first, then refactor complex functions."""

        return AgentResult(
            task_id=task.task_id,
            agent_type=self.agent_type,
            success=True,
            summary=summary,
            key_findings=key_findings,
            tokens_used=len(summary) // 4,  # Condensed result
            raw_output_size=10000  # Actual work done
        )


class TestRunnerAgent(SubAgent):
    """Specialized agent for running tests."""

    def __init__(self):
        super().__init__(AgentType.TEST_RUNNER)

    def execute(self, task: AgentTask) -> AgentResult:
        """
        Run tests and return condensed results.

        Real implementation generates massive output:
        - Individual test results
        - Stack traces
        - Coverage reports
        - Timing information

        Returns only:
        - Pass/fail summary
        - Failed test names
        - Key error messages
        """
        test_suite = task.context.get("test_suite", "all")

        # Simulate test execution
        key_findings = [
            "127 tests passed",
            "3 tests failed: test_auth_token, test_user_create, test_api_rate_limit",
            "Code coverage: 78%",
            "Test suite completed in 45.3 seconds"
        ]

        summary = f"""Test Results for {test_suite}:
Passed: 127/130 (97.7%)
Failed: 3 tests (auth and rate limiting modules)
Coverage: 78% (target: 80%)

Action needed: Fix auth token validation and rate limit counter."""

        return AgentResult(
            task_id=task.task_id,
            agent_type=self.agent_type,
            success=False,  # Some tests failed
            summary=summary,
            key_findings=key_findings,
            tokens_used=len(summary) // 4,
            raw_output_size=50000  # Full test output would be huge
        )


class SearchAgent(SubAgent):
    """Specialized agent for searching codebase."""

    def __init__(self):
        super().__init__(AgentType.SEARCH)

    def execute(self, task: AgentTask) -> AgentResult:
        """
        Search codebase and return condensed results.

        Could find hundreds of matches across many files,
        but returns only the most relevant findings.
        """
        query = task.context.get("query", "")

        key_findings = [
            "Found 47 occurrences across 12 files",
            "Primary usage: src/auth/tokens.py (15 occurrences)",
            "Also used in: middleware, api routes, tests",
            "Pattern: Mostly used in authentication flow"
        ]

        summary = f"""Search for '{query}':
Total: 47 matches in 12 files
Primary location: auth module (15 matches)
Usage pattern: Authentication and authorization

Most relevant files:
- src/auth/tokens.py (15 matches)
- src/middleware/auth.py (8 matches)
- tests/test_auth.py (12 matches)"""

        return AgentResult(
            task_id=task.task_id,
            agent_type=self.agent_type,
            success=True,
            summary=summary,
            key_findings=key_findings,
            tokens_used=len(summary) // 4,
            raw_output_size=25000  # Full search results
        )


class CoordinatorAgent:
    """
    Main coordinator agent that delegates to specialized sub-agents.

    Benefits:
    1. Each sub-agent has clean, focused context
    2. Coordinator only keeps condensed summaries (not full details)
    3. Can handle complex multi-step workflows without context overflow
    """

    def __init__(self):
        self.sub_agents: Dict[AgentType, SubAgent] = {
            AgentType.CODE_ANALYZER: CodeAnalyzerAgent(),
            AgentType.TEST_RUNNER: TestRunnerAgent(),
            AgentType.SEARCH: SearchAgent(),
        }
        self.task_results: List[AgentResult] = []

    def delegate_task(self, task: AgentTask) -> AgentResult:
        """Delegate a task to the appropriate sub-agent."""
        agent = self.sub_agents.get(task.agent_type)
        if not agent:
            raise ValueError(f"No agent available for {task.agent_type}")

        result = agent.execute(task)
        self.task_results.append(result)
        return result

    def execute_workflow(self, tasks: List[AgentTask]) -> Dict[str, Any]:
        """
        Execute a multi-step workflow using sub-agents.

        Each sub-agent works in isolation and returns only condensed results.
        """
        results = []
        for task in tasks:
            result = self.delegate_task(task)
            results.append(result)

        # Calculate efficiency
        total_condensed = sum(r.tokens_used for r in results)
        total_raw = sum(r.raw_output_size for r in results)
        efficiency = (1 - total_condensed / total_raw) * 100 if total_raw > 0 else 0

        return {
            "results": results,
            "total_tasks": len(tasks),
            "successful": sum(1 for r in results if r.success),
            "tokens_used": total_condensed,
            "tokens_saved": total_raw - total_condensed,
            "efficiency_percent": efficiency
        }


def demonstrate_sub_agents():
    """
    Demonstrates sub-agent architecture for complex workflows.
    """
    print("=" * 80)
    print("SUB-AGENT ARCHITECTURE DEMO")
    print("=" * 80)
    print()

    coordinator = CoordinatorAgent()

    # Define a complex workflow
    tasks = [
        AgentTask(
            task_id="task_1",
            agent_type=AgentType.SEARCH,
            description="Find all authentication-related code",
            context={"query": "authenticate"}
        ),
        AgentTask(
            task_id="task_2",
            agent_type=AgentType.CODE_ANALYZER,
            description="Analyze authentication code for issues",
            context={"files": ["auth.py", "tokens.py", "middleware.py"]}
        ),
        AgentTask(
            task_id="task_3",
            agent_type=AgentType.TEST_RUNNER,
            description="Run authentication test suite",
            context={"test_suite": "tests/auth"}
        ),
    ]

    print("Workflow: Code Review for Authentication Module")
    print("-" * 80)
    print("Steps:")
    for i, task in enumerate(tasks, 1):
        print(f"  {i}. {task.description} [{task.agent_type.value}]")
    print()

    # Execute workflow
    print("Executing workflow with sub-agents...")
    print("=" * 80)
    print()

    workflow_result = coordinator.execute_workflow(tasks)

    # Display results
    for i, result in enumerate(workflow_result["results"], 1):
        print(f"Task {i}: {result.agent_type.value}")
        print("-" * 80)
        print(f"Status: {'✓ SUCCESS' if result.success else '✗ FAILED'}")
        print()
        print("Summary:")
        print(result.summary)
        print()
        print("Key Findings:")
        for finding in result.key_findings:
            print(f"  • {finding}")
        print()
        print(f"Condensed output: {result.tokens_used} tokens")
        print(f"Full output size: {result.raw_output_size} tokens")
        print(f"Compression: {((result.raw_output_size - result.tokens_used) / result.raw_output_size * 100):.1f}%")
        print("=" * 80)
        print()

    # Show overall efficiency
    print("WORKFLOW SUMMARY")
    print("-" * 80)
    print(f"Total tasks: {workflow_result['total_tasks']}")
    print(f"Successful: {workflow_result['successful']}")
    print(f"Coordinator context used: {workflow_result['tokens_used']:,} tokens")
    print(f"Actual work performed: {workflow_result['tokens_used'] + workflow_result['tokens_saved']:,} tokens")
    print(f"Context efficiency: {workflow_result['efficiency_percent']:.1f}%")
    print()
    print("KEY INSIGHT:")
    print("Coordinator maintains only condensed summaries (~2000 tokens total)")
    print("while sub-agents performed ~85,000 tokens worth of work.")
    print("This enables complex multi-step workflows without context overflow!")
    print("=" * 80)


if __name__ == "__main__":
    demonstrate_sub_agents()
