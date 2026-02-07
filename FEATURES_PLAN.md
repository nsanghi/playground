# Feature Plan: Context Engineering Playground

This document outlines proposed new features for the Context Engineering Demonstration Playground. Features are organized by priority and grouped into themes.

---

## Current State Summary

The project contains two sub-projects demonstrating context engineering principles:

- **context-engineering-demo/**: Foundational demos (system prompt optimization, just-in-time context, compaction/notes, sub-agents)
- **mcp-code-execution-demo/**: MCP-based examples (progressive disclosure, efficient processing, compaction strategies, structured notes, sub-agent architecture)

Both projects use simulated/mock responses. No test coverage exists. Token counting is approximate (4 chars per token heuristic).

---

## Priority 1: Foundation Improvements

### 1.1 Test Suite

**Problem**: Zero test coverage across both projects. Core logic (compaction, token estimation, document indexing, sub-agent orchestration) has no automated verification.

**Proposed work**:
- Add `tests/` directories to both projects
- Unit tests for `ConversationCompactor` (compaction thresholds, message preservation rules, token savings calculations)
- Unit tests for `DocumentIndex` (search, lazy loading, metadata accuracy)
- Unit tests for `NoteManager` (store/retrieve/list operations)
- Unit tests for sub-agent task decomposition and result aggregation
- Unit tests for `context_utils.py` (token estimation, filtering, summarization)
- Integration tests that run the example scripts end-to-end and verify expected output patterns
- Configure pytest in both `pyproject.toml` files and add a CI-friendly test runner

**Files to create/modify**:
- `context-engineering-demo/tests/test_compaction.py`
- `context-engineering-demo/tests/test_just_in_time.py`
- `context-engineering-demo/tests/test_sub_agent.py`
- `context-engineering-demo/tests/test_system_prompt.py`
- `mcp-code-execution-demo/tests/test_context_utils.py`
- `mcp-code-execution-demo/tests/test_mcp_client.py`
- `mcp-code-execution-demo/tests/test_examples.py`

### 1.2 Accurate Token Counting

**Problem**: Current estimation uses `len(text) // 4`, which is inaccurate for non-ASCII text, code, and structured data. This undermines the credibility of token savings demonstrations.

**Proposed work**:
- Integrate the `anthropic` tokenizer (via `anthropic.Anthropic().count_tokens()` or the `tiktoken` library as a fallback)
- Add a `TokenCounter` abstraction with pluggable backends: `EstimateCounter` (current heuristic, no dependencies), `AnthropicCounter` (accurate, requires API key), `TiktokenCounter` (accurate, offline)
- Default to accurate counting when dependencies are available, fall back to estimation
- Update all demos and examples to use the new `TokenCounter`
- Show comparison between estimated vs. actual counts in demo output

**Files to create/modify**:
- `context-engineering-demo/src/context_engineering_demo/token_counter.py` (new)
- `mcp-code-execution-demo/src/context_engineering_demo/token_counter.py` (new)
- Update all modules that call `estimate_tokens()`

### 1.3 Unified CLI Runner

**Problem**: The two sub-projects are run independently with different entry points. There is no single way to explore all demos.

**Proposed work**:
- Create a root-level `run.py` script that discovers and lists all demos across both projects
- Support `python run.py --list` to show all available demos
- Support `python run.py <demo-name>` to run a specific demo
- Support `python run.py --all` to run everything sequentially
- Add `--verbose` flag for detailed token breakdowns

**Files to create/modify**:
- `run.py` (new, root level)

---

## Priority 2: New Context Engineering Patterns

### 2.1 Context Window Visualization

**Problem**: Token savings percentages are printed as text, making it hard to intuitively grasp the impact. A visual representation would make the demos far more compelling.

**Proposed work**:
- Add a `visualization.py` module with terminal-based bar charts showing context window usage
- Visualize: used tokens vs. available tokens, before/after optimization comparisons
- Use Unicode block characters for rendering (no external dependencies)
- Show a "context pressure gauge" during compaction demos
- Optionally export visualizations as simple HTML reports

**Example output**:
```
Context Window Usage (200K tokens)
Before optimization: [████████████████████████████████████████] 150,000 tokens (75%)
After optimization:  [██                                      ]   2,000 tokens  (1%)
                                                        Savings: 98.7%
```

**Files to create/modify**:
- `context-engineering-demo/src/context_engineering_demo/visualization.py` (new)
- `mcp-code-execution-demo/src/context_engineering_demo/visualization.py` (new)
- Update demo output in all example scripts

### 2.2 Context-Aware Caching Layer

**Problem**: In real agent systems, the same tool results or document contents are often requested multiple times. Currently, every access costs full tokens.

**Proposed work**:
- Implement a `ContextCache` class with TTL-based expiration and LRU eviction
- Track cache hit/miss statistics and token savings from cache reuse
- Integrate with `DocumentIndex` so repeated document lookups are served from cache
- Add a new demo (`6_caching_strategies.py` in mcp-code-execution-demo) showing:
  - Naive approach: re-fetch every time (N * full_cost tokens)
  - Cached approach: fetch once, serve from cache (full_cost + N * reference_cost tokens)
  - Cache invalidation strategies (TTL, size-based, manual)
- Show how caching interacts with compaction (cached items can be evicted before compaction triggers)

**Files to create/modify**:
- `mcp-code-execution-demo/src/context_engineering_demo/cache.py` (new)
- `mcp-code-execution-demo/examples/6_caching_strategies.py` (new)
- Update `mcp_client.py` to support optional caching

### 2.3 Priority-Based Context Management

**Problem**: Current compaction treats all old messages equally. In practice, some context is more valuable than others (e.g., architectural decisions vs. debug output).

**Proposed work**:
- Add priority levels to messages: `CRITICAL`, `HIGH`, `NORMAL`, `LOW`, `EPHEMERAL`
- `CRITICAL` messages are never compacted (e.g., system constraints, user requirements)
- `EPHEMERAL` messages are discarded first (e.g., verbose tool output, intermediate calculations)
- Implement a `PriorityCompactor` that uses priority scores during compaction
- Add automatic priority inference based on message content heuristics (e.g., messages containing "error", "decision", "requirement" get higher priority)
- New demo showing priority-based compaction vs. naive chronological compaction

**Files to create/modify**:
- `context-engineering-demo/src/context_engineering_demo/priority_context.py` (new)
- Update `compaction_notes.py` to support priority-based strategies

### 2.4 Multi-Agent Communication Patterns

**Problem**: The current sub-agent demo shows simple coordinator-to-specialist delegation. Real systems need richer communication patterns.

**Proposed work**:
- Implement a message-passing protocol between agents with typed messages (`TaskAssignment`, `StatusUpdate`, `ResultSummary`, `ClarificationRequest`)
- Add a `Pipeline` pattern: Agent A output feeds into Agent B (chain)
- Add a `Fan-out/Fan-in` pattern: Coordinator sends parallel tasks, collects results
- Add a `Hierarchical` pattern: Coordinator delegates to sub-coordinators who delegate to specialists
- Each pattern demonstrates different context efficiency trade-offs
- Show token usage comparison across patterns for the same task

**Files to create/modify**:
- `context-engineering-demo/src/context_engineering_demo/agent_patterns.py` (new)
- `mcp-code-execution-demo/examples/7_agent_communication.py` (new)

---

## Priority 3: Production Readiness

### 3.1 Real LLM Integration

**Problem**: All demos use hardcoded/simulated responses. Users cannot see context engineering applied to actual LLM interactions.

**Proposed work**:
- Add an optional `--live` flag that uses the Anthropic Claude API for actual LLM calls
- Create a `LLMBackend` abstraction with two implementations: `MockBackend` (current behavior), `ClaudeBackend` (real API calls)
- When using `--live`, demonstrate actual token usage from API response metadata
- Add API key configuration via environment variable (`ANTHROPIC_API_KEY`)
- Rate limiting and cost estimation before running live demos
- Keep mock mode as the default so demos work without an API key

**Files to create/modify**:
- `context-engineering-demo/src/context_engineering_demo/llm_backend.py` (new)
- `mcp-code-execution-demo/src/context_engineering_demo/llm_backend.py` (new)
- Update all demo modules to accept a backend parameter

### 3.2 Real MCP Server Connections

**Problem**: MCP servers are simulated. Users cannot see the full end-to-end flow with real external services.

**Proposed work**:
- Add configuration for connecting to real MCP servers (filesystem, GitHub, etc.)
- Implement proper MCP client using the official `mcp` SDK
- Add a `servers.yaml` configuration file for declaring available servers
- Create a setup guide for connecting popular MCP servers (filesystem, GitHub, Slack)
- Keep simulated servers as default fallback

**Files to create/modify**:
- `mcp-code-execution-demo/src/context_engineering_demo/mcp_real_client.py` (new)
- `mcp-code-execution-demo/servers.yaml` (new)
- Update README with MCP setup instructions

### 3.3 Benchmarking Framework

**Problem**: No systematic way to measure and compare the effectiveness of different context engineering strategies.

**Proposed work**:
- Create a `benchmark.py` module that runs standardized tasks across different strategies
- Measure: token usage, latency, response quality (via self-evaluation), cost
- Generate comparison reports (terminal tables and optional JSON export)
- Predefined benchmark scenarios:
  - Large document search (100, 1000, 10000 documents)
  - Long conversation compaction (50, 200, 500 messages)
  - Multi-step task delegation (3, 5, 10 sub-tasks)
  - Tool discovery (10, 50, 100 tools)
- Support custom benchmark definitions

**Files to create/modify**:
- `mcp-code-execution-demo/src/context_engineering_demo/benchmark.py` (new)
- `mcp-code-execution-demo/benchmarks/` directory with scenario definitions

---

## Priority 4: Developer Experience

### 4.1 Interactive Tutorial Mode

**Problem**: Demos run and produce output, but don't teach the user step-by-step. An interactive tutorial would be more educational.

**Proposed work**:
- Add a `--tutorial` flag to each demo that pauses between steps with explanations
- Each pause shows: what just happened, why it matters, what comes next
- User presses Enter to advance through the tutorial
- Include "try it yourself" prompts where users can modify parameters
- Add a progress indicator (Step 3/7)

**Files to create/modify**:
- `context-engineering-demo/src/context_engineering_demo/tutorial.py` (new)
- Update `main.py` to support `--tutorial` flag

### 4.2 Configuration System

**Problem**: Demo parameters (context window size, compaction thresholds, number of documents) are hardcoded. Users cannot experiment with different settings.

**Proposed work**:
- Add a `config.yaml` (or `config.toml`) file for each project with tunable parameters
- Parameters include: context window size, compaction threshold percentage, number of simulated documents, sub-agent count, cache TTL
- Support environment variable overrides
- Support command-line overrides (`--context-window 100000`)
- Document all configurable parameters

**Files to create/modify**:
- `context-engineering-demo/config.yaml` (new)
- `mcp-code-execution-demo/config.yaml` (new)
- Configuration loading module in each project

### 4.3 Jupyter Notebook Versions

**Problem**: Python scripts are less interactive than notebooks for exploration and learning.

**Proposed work**:
- Create Jupyter notebook versions of the key demos
- Notebooks allow users to modify parameters and re-run cells
- Include rich markdown explanations between code cells
- Add inline visualizations using the visualization module from 2.1
- Target 3 notebooks:
  1. "Context Engineering Fundamentals" (covers system prompts + just-in-time)
  2. "Managing Long Conversations" (compaction + notes)
  3. "Multi-Agent Systems" (sub-agents + communication patterns)

**Files to create/modify**:
- `notebooks/01_fundamentals.ipynb` (new)
- `notebooks/02_long_conversations.ipynb` (new)
- `notebooks/03_multi_agent.ipynb` (new)

---

## Implementation Order

Recommended sequence for implementing these features:

| Phase | Features | Rationale |
|-------|----------|-----------|
| **Phase 1** | 1.1 (Tests), 1.2 (Token Counting) | Foundation: ensure correctness before adding features |
| **Phase 2** | 2.1 (Visualization), 2.3 (Priority Context) | High-impact demo improvements with low complexity |
| **Phase 3** | 1.3 (CLI Runner), 4.2 (Configuration) | Developer experience for exploring new features |
| **Phase 4** | 2.2 (Caching), 2.4 (Agent Patterns) | New context engineering patterns |
| **Phase 5** | 3.1 (Real LLM), 3.3 (Benchmarking) | Production readiness and validation |
| **Phase 6** | 3.2 (Real MCP), 4.1 (Tutorial), 4.3 (Notebooks) | Polish and education |

---

## Design Principles

All new features should follow these principles:

1. **Zero-dependency default**: Every feature must work with no additional dependencies beyond the Python standard library. Enhanced functionality (accurate token counting, real LLM calls) should be opt-in.
2. **Educational clarity**: Code should be readable and well-commented. Prefer explicitness over cleverness.
3. **Demonstrate the principle**: Each feature should clearly show the token savings or architectural benefit it provides.
4. **Backward compatible**: Existing demos must continue to work unchanged. New features are additive.
5. **Mock-first**: All features must work with simulated/mock backends by default, with real integrations as optional enhancements.
