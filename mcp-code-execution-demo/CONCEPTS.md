# Context Engineering Concepts

This document provides an in-depth explanation of context engineering principles for AI agents, based on Anthropic's research and blog post: [Effective Context Engineering for AI Agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents).

## Table of Contents

1. [Introduction](#introduction)
2. [Core Problem: Context Rot](#core-problem-context-rot)
3. [Fundamental Principle](#fundamental-principle)
4. [Progressive Disclosure](#progressive-disclosure)
5. [Context-Efficient Data Processing](#context-efficient-data-processing)
6. [Compaction Strategies](#compaction-strategies)
7. [Structured Note-Taking](#structured-note-taking)
8. [Sub-Agent Architecture](#sub-agent-architecture)
9. [Design Patterns](#design-patterns)
10. [Best Practices](#best-practices)

---

## Introduction

**Context engineering** is the set of strategies for curating and maintaining the optimal set of tokens (information) during LLM inference.

As context windows have grown from 8K to 200K+ tokens, a counterintuitive problem has emerged: **more context often leads to worse performance**. This is because:

1. **Context Rot**: Research shows models' ability to accurately recall information decreases as context size increases
2. **Attention Budget**: Transformers create n² relationships between tokens—longer contexts strain this system
3. **Signal Dilution**: Important information gets lost in noise

The solution is not to use more context, but to **engineer better context**.

---

## Core Problem: Context Rot

### What is Context Rot?

Context rot occurs when model performance degrades as context window utilization increases. This happens because:

- **Attention Dilution**: Each token must attend to every other token in the context
- **Lost in the Middle**: Information in the middle of long contexts is harder to recall than information at the beginning or end
- **Noise Accumulation**: Redundant or low-signal information competes with high-signal information for the model's attention

### The Attention Budget Metaphor

Think of context like human working memory:
- We can only hold 5-7 items in active working memory
- Additional information requires effort to maintain
- Too much information leads to cognitive overload

Similarly, LLMs have a finite "attention budget":
- Each token gets a share of the model's attention
- More tokens = less attention per token
- Quality of context matters more than quantity

### Research Evidence

Studies have shown:
- Models with 200K context windows perform worse at information retrieval as the context fills up
- Accuracy drops even when the answer is present in the context
- This is an architectural limitation, not a prompt engineering issue

---

## Fundamental Principle

> **"Find the smallest set of high-signal tokens that maximize the likelihood of some desired outcome."**

This principle guides all context engineering decisions:

### High-Signal Tokens

Tokens that:
- Directly contribute to task completion
- Contain unique, non-redundant information
- Are relevant to the current goal
- Enable model reasoning or decision-making

### Low-Signal Tokens

Tokens that:
- Repeat information already present
- Contain verbose logs or outputs
- Describe failed attempts or dead ends
- Are tangential to the main task

### Optimization Goal

Maximize: (Task Success Probability) / (Context Tokens Used)

Not: Maximize (Information in Context)

---

## Progressive Disclosure

### Concept

Load information just-in-time, not upfront. Only retrieve what's needed when it's needed.

### The Problem

Traditional approach:
```python
# Load ALL tool definitions upfront
tools = [
    tool1_definition,  # 1,500 tokens
    tool2_definition,  # 1,500 tokens
    tool3_definition,  # 1,500 tokens
    # ... 97 more tools ...
]
# Total: 150,000 tokens BEFORE any useful work
```

### The Solution

Progressive discovery:
```python
# Stage 1: Minimal discovery
available_categories = ["google", "salesforce", "slack"]  # 20 tokens

# Stage 2: Focused search
matching_tools = search_tools("google", detail="name")  # 100 tokens

# Stage 3: Get details for chosen tool
tool_schema = get_tool_schema("google_drive__get_document")  # 500 tokens

# Stage 4: Use the tool
result = call_tool("google_drive__get_document", {"id": "abc"})

# Total: 620 tokens (99.6% savings)
```

### Implementation Patterns

#### Pattern 1: Hierarchical Discovery

```
Level 1: Categories (10 tokens)
├── Level 2: Tool names (100 tokens)
│   ├── Level 3: Descriptions (500 tokens)
│   │   └── Level 4: Full schemas (2,000 tokens)
```

Load each level only when exploring deeper.

#### Pattern 2: Search-Based Discovery

```python
# Instead of browsing hierarchy, search directly
tools = search_tools(
    query="spreadsheet",
    detail="description"  # Start with descriptions, not full schemas
)
```

#### Pattern 3: Filesystem Navigation

```python
# Tools organized in filesystem
available_servers = list_directory("./servers/")
# → ["google-drive", "salesforce", "slack"]

google_tools = list_directory("./servers/google-drive/")
# → ["get_document.py", "get_sheet.py", "list_files.py"]
```

### When to Use

- ✅ Large tool libraries (50+ tools)
- ✅ Diverse functionality where most tools won't be needed
- ✅ Exploratory tasks where agent doesn't know what tools it needs
- ❌ Small, fixed toolset (< 10 tools) where loading all is cheap

---

## Context-Efficient Data Processing

### Concept

Process data in the execution environment, not in the model's context. Return summaries, not raw data.

### The Problem

Traditional flow (data passes through context multiple times):

```
1. Fetch spreadsheet → 25,000 tokens in context
2. Model sees data → 25,000 tokens processed
3. Model generates filter logic → 25,000 tokens still in context
4. Filtered results → Still 25,000 tokens in context
5. Model generates update → Still 25,000 tokens in context
6. Update sent → Finally leaves context

Total: 150,000+ token-operations
```

### The Solution

Local processing (data stays out of context):

```
1. Fetch spreadsheet → Stays in execution environment (0 context tokens)
2. Filter locally → Python/JavaScript code (0 context tokens)
3. Calculate stats locally → Code execution (0 context tokens)
4. Return summary → 500 tokens to context

Total: 500 tokens
```

### Implementation Patterns

#### Pattern 1: Filter-then-Summarize

```python
# Fetch large dataset (stays local)
all_data = await fetch_dataset()  # 50,000 rows

# Filter locally
relevant = [row for row in all_data if row.status == "pending"]

# Return compact summary
return {
    "total_rows": len(all_data),
    "matching_rows": len(relevant),
    "sample": relevant[:5],  # Just a few examples
    "stats": calculate_stats(relevant)
}
# Result: 500 tokens instead of 50,000
```

#### Pattern 2: Aggregate-at-Source

```python
# Instead of fetching all data then aggregating...
all_data = await fetch_all()  # ❌ Expensive
summary = aggregate(all_data)

# Push aggregation to the source
summary = await fetch_aggregated(
    group_by="status",
    calculate=["count", "sum", "avg"]
)  # ✅ Much smaller result
```

#### Pattern 3: Streaming Summarization

```python
# Process data in chunks, maintain rolling summary
summary = {"total": 0, "categories": {}}

async for chunk in fetch_streaming_data():
    # Process chunk locally
    update_summary(summary, chunk)
    # Don't keep raw chunks in memory

return summary  # Compact final result
```

### Data Flow Principles

1. **Data Gravity**: Keep data close to where it's processed
2. **Summary First**: Always try to summarize before sending to model
3. **Progressive Detail**: Start with high-level stats, drill down only if needed
4. **Examples Not Exhaustiveness**: Show 3-5 examples, not all 10,000 cases

### When to Use

- ✅ Large datasets (1000+ rows)
- ✅ ETL workflows (extract, transform, load)
- ✅ Data analysis and reporting
- ✅ Any operation that doesn't require model reasoning on raw data

---

## Compaction Strategies

### Concept

When conversations grow long, summarize older parts while preserving recent context and critical information.

### The Problem

Long-running tasks accumulate context:

```
Messages 1-10: Initial exploration → 15,000 tokens
Messages 11-30: Failed attempts → 30,000 tokens
Messages 31-40: Root cause finding → 12,000 tokens
Messages 41-50: Solution implementation → 18,000 tokens
Messages 51-60: Testing and refinement → 20,000 tokens

Total: 95,000 tokens (approaching limit, context rot setting in)
```

### The Solution

Compact older messages:

```
Summary: Initial exploration and failed attempts → 2,000 tokens
Messages 41-60: Recent work (kept verbatim) → 38,000 tokens

Total: 40,000 tokens (context restored to healthy range)
```

### What to Preserve

✅ **Keep These**:
- Critical decisions and architectural choices
- Root cause findings and key insights
- Current task goals and constraints
- Recent conversation (last 5-10 messages)
- Error messages that led to breakthroughs
- Reusable patterns or code snippets

❌ **Discard These**:
- Verbose tool outputs from completed tasks
- Failed approaches that were abandoned
- Redundant error messages
- Detailed logs that are no longer relevant
- Intermediate data that's been summarized
- Exploratory code that didn't work

### Implementation Patterns

#### Pattern 1: Sliding Window

```python
# Keep recent N messages verbatim
recent_messages = conversation[-10:]

# Summarize older messages
older_messages = conversation[:-10]
summary = create_summary(older_messages)

# New context
new_context = [summary_message] + recent_messages
```

#### Pattern 2: Hierarchical Compression

```python
# First pass: Compress verbose outputs
compressed = compress_tool_outputs(conversation)

# Second pass: If still too large, summarize old sections
if too_large(compressed):
    compressed = summarize_old_sections(compressed)

# Third pass: If STILL too large, ask model to summarize
if too_large(compressed):
    summary = llm_summarize(compressed)
```

#### Pattern 3: Selective Retention

```python
# Identify high-value messages
important = [
    msg for msg in conversation
    if is_decision(msg) or is_insight(msg) or is_recent(msg)
]

# Summarize low-value messages
unimportant = [msg for msg in conversation if msg not in important]
summary = create_summary(unimportant)

# Rebuild context
new_context = [summary] + important
```

### When to Compact

Trigger compaction when:
- Context reaches 70-80% of limit (proactive)
- Model performance degrading (reactive)
- Starting a new phase of work (natural break point)
- Before expensive operations (optimization)

Don't wait until 100% - context rot begins well before hard limits.

### Compaction Checklist

Before compacting, ensure:
- [ ] Recent messages preserved verbatim
- [ ] Critical decisions captured in summary
- [ ] Current task context maintained
- [ ] Key insights and findings retained
- [ ] Summary is coherent and actionable
- [ ] Test that agent can continue task with compacted context

---

## Structured Note-Taking

### Concept

Store persistent knowledge outside the context window. Reference notes by key instead of including full content.

### The Problem

Without persistent memory:

```
Session 1:
Agent analyzes data → 10,000 tokens in context
Saves nothing externally

Session 2 (next day):
Agent needs same analysis → Must re-analyze (another 10,000 tokens)

Session 3 (week later):
Agent needs analysis again → Re-analyze again (another 10,000 tokens)

Total: 30,000 tokens for same analysis done 3 times
```

### The Solution

With structured notes:

```
Session 1:
Agent analyzes data → 10,000 tokens in context
Saves analysis to memory → Persistent storage
Reference in context → 50 tokens (just the key and summary)

Session 2:
Agent needs analysis → Retrieves from memory → 50 tokens
(No re-analysis needed)

Session 3:
Agent needs analysis → Retrieves from memory → 50 tokens
(Still no re-analysis needed)

Total: 150 tokens vs. 30,000 tokens (99.5% savings)
```

### Implementation Patterns

#### Pattern 1: Key-Value Store

```python
# Save with descriptive key
memory.save_note(
    key="customer_analysis_2025_q4",
    content={"total": 150, "high_value": 23, ...},
    metadata={"type": "analysis", "date": "2025-11-12"}
)

# Reference in context (minimal tokens)
context = {
    "available_analyses": ["customer_analysis_2025_q4"],
    "summary": "150 customers, 23 high-value"
}

# Retrieve when needed
data = memory.get_note("customer_analysis_2025_q4")
```

#### Pattern 2: Hierarchical Memory

```
/workspace/
  /analyses/
    customer_2025_q4.json
    product_performance_nov.json
  /strategies/
    pricing_model.json
    growth_plan.json
  /reference/
    api_patterns.json
    common_errors.json
```

Navigate like a filesystem, load only what's needed.

#### Pattern 3: Tagged/Indexed Memory

```python
# Save with searchable metadata
memory.save_note(
    key="bug_fix_auth_timeout",
    content={"issue": "...", "solution": "..."},
    metadata={
        "type": "bug_fix",
        "component": "auth",
        "severity": "high",
        "tags": ["oauth", "timeout", "production"]
    }
)

# Later, search without loading content
results = memory.search_notes(
    query="auth",
    metadata_filter={"type": "bug_fix"}
)
# Returns: List of keys and metadata (not full content)
```

### Note Structure Best Practices

**Good Note**:
```json
{
  "key": "customer_segmentation_2025_q4",
  "content": {
    "summary": "Analysis of 1,247 customers",
    "segments": {
      "high_value": {"count": 89, "criteria": "LTV > $10k"},
      "at_risk": {"count": 34, "criteria": "No activity 90d"}
    },
    "recommendations": [
      "Focus retention on 34 at-risk customers",
      "Upsell strategy for high-value segment"
    ]
  },
  "metadata": {
    "created": "2025-11-12",
    "source": "crm_export",
    "author": "data_analysis_agent"
  }
}
```

**Bad Note**:
```json
{
  "key": "data",
  "content": [/* 10,000 raw customer records */],
  "metadata": {}
}
```

### Memory Hierarchy

```
Active Context (Expensive, Limited):
  ├─ Current task description
  ├─ Recent conversation
  └─ Reference to memory: "See note: customer_analysis_2025_q4"

Persistent Memory (Cheap, Unlimited):
  ├─ Full analysis details
  ├─ Historical data
  └─ Accumulated knowledge
```

### When to Use

- ✅ Information needed across multiple sessions
- ✅ Analysis results that may be referenced later
- ✅ Accumulated knowledge during long tasks
- ✅ Reusable patterns or templates
- ❌ Information needed only once
- ❌ Data that must be in active context for reasoning

---

## Sub-Agent Architecture

### Concept

Decompose complex tasks into focused subtasks handled by specialized agents with clean context windows. A coordinator agent manages the workflow.

### The Problem

Single-agent approach:

```
Main Agent Context:
├─ Initial task (500 tokens)
├─ Data analysis work (15,000 tokens)
├─ Integration logic (8,000 tokens)
├─ Report generation (6,000 tokens)
├─ Error handling and debugging (12,000 tokens)
└─ Final synthesis (3,000 tokens)

Total: 44,500 tokens in one growing context
Issues: Context pollution, hard to maintain focus, sequential execution
```

### The Solution

Multi-agent approach:

```
Coordinator Agent Context (3,000 tokens):
├─ High-level task breakdown
├─ Sub-agent summaries
└─ Final synthesis

Data Analysis Agent (Clean context: 6,000 tokens):
└─ Returns compact summary → 1,500 tokens

Integration Agent (Clean context: 5,000 tokens):
└─ Returns compact summary → 1,000 tokens

Report Agent (Clean context: 4,000 tokens):
└─ Returns compact summary → 800 tokens

Total: 3,000 + 1,500 + 1,000 + 800 = 6,300 tokens effective
Benefits: Clean contexts, parallel execution, specialized expertise
```

### Implementation Patterns

#### Pattern 1: Simple Delegation

```python
class CoordinatorAgent:
    async def execute_task(self, user_request):
        # Break down task
        subtasks = self.decompose(user_request)

        # Delegate to specialists
        results = []
        for subtask in subtasks:
            specialist = self.get_specialist(subtask.type)
            result = await specialist.execute(subtask)
            results.append(result.summary)  # Just summary, not full context

        # Synthesize
        return self.synthesize(results)
```

#### Pattern 2: Parallel Execution

```python
async def execute_task(self, user_request):
    # Identify independent subtasks
    independent_tasks = self.find_independent_tasks(user_request)

    # Execute in parallel
    results = await asyncio.gather(*[
        specialist.execute(task)
        for specialist, task in independent_tasks
    ])

    # Sequential dependent tasks
    for dependent_task in self.find_dependent_tasks(user_request):
        result = await self.execute_dependent(dependent_task, results)
        results.append(result)

    return self.synthesize(results)
```

#### Pattern 3: Specialist Agents

```python
class DataAnalysisAgent:
    """Specialized for statistical analysis and data processing."""

    system_prompt = """You are a data analysis specialist.
    Your job: Analyze datasets and return actionable insights.
    Focus on: Statistics, trends, anomalies, recommendations.
    Return: Compact summary with key findings."""

    async def execute(self, task):
        # Clean context starts here
        data = await self.fetch_data(task.source)
        analysis = self.analyze(data)

        # Return compact summary
        return {
            "summary": self.summarize(analysis),
            "recommendations": self.recommend(analysis),
            "confidence": self.assess_confidence(analysis)
        }
```

### Communication Patterns

**Bad** (passing full context):
```python
# Coordinator → Specialist
result = specialist.execute({
    "task": "analyze data",
    "context": entire_conversation_history,  # ❌ Thousands of tokens
    "data": raw_data  # ❌ Tens of thousands of tokens
})
```

**Good** (compact task description):
```python
# Coordinator → Specialist
result = specialist.execute({
    "task": "analyze_customer_data",
    "source": "google_sheets:customer_db",
    "focus": "high_value_segments",
    "output_format": "summary_with_recommendations"
})
# Returns: Compact summary (1,000-2,000 tokens)
```

### Specialist Types

Common specialist patterns:

1. **Data Specialist**: Fetch, filter, analyze data
2. **Integration Specialist**: API calls, data syncing
3. **Code Specialist**: Generate, review, refactor code
4. **Research Specialist**: Search, synthesize information
5. **Report Specialist**: Format, visualize, distribute results

### When to Use

- ✅ Complex multi-step workflows
- ✅ Tasks with distinct phases (analysis, execution, reporting)
- ✅ Independent subtasks that can run in parallel
- ✅ Specialized domains requiring different expertise
- ❌ Simple single-step tasks
- ❌ Highly interdependent subtasks requiring shared context

---

## Design Patterns

### Pattern 1: The Memory Onion

```
Layer 1: Active Context (Hot, Expensive)
  └─ Current task, recent messages, active reasoning

Layer 2: Session Memory (Warm, Moderate)
  └─ Compacted conversation, key decisions

Layer 3: Persistent Memory (Cold, Cheap)
  └─ Stored analyses, historical data, accumulated knowledge

Layer 4: External Systems (Coldest, Cheapest)
  └─ Databases, file systems, APIs
```

Design agents to pull from deeper layers only when needed.

### Pattern 2: The Information Pyramid

```
         [Decisions & Insights]  ← Always in context
              /      \
        [Summaries]  ← Load on demand
          /      \
   [Detailed Data]  ← Rarely in context
      /        \
[Raw Data Sources]  ← Never in context
```

Keep high-level summaries in context, drill down only when needed.

### Pattern 3: The Context Budget

```python
MAX_CONTEXT = 100_000  # tokens
SAFE_THRESHOLD = 80_000  # trigger optimization at 80%

current_usage = estimate_tokens(context)

if current_usage > SAFE_THRESHOLD:
    # Choose strategy based on situation
    if has_recent_analysis():
        move_to_memory()
    elif long_conversation():
        compact()
    elif complex_workflow():
        use_subagents()
```

Actively manage context like a budget.

### Pattern 4: Just-in-Time Everything

```python
# Don't pre-load
all_tools = load_all_tools()  # ❌
all_data = load_all_data()  # ❌

# Load on-demand
def get_tool(name):
    """Load tool definition only when needed."""
    return load_tool_definition(name)  # ✅

def get_data(query):
    """Fetch data only when needed, with filters."""
    return fetch_filtered_data(query)  # ✅
```

Lazy loading everywhere.

---

## Best Practices

### System Prompt Design

**❌ Bad**:
```
You are a helpful assistant. You have access to many tools.
Be creative and solve user problems. Think step by step.
```
(Too vague, no specific guidance)

**✅ Good**:
```
You are a data analysis agent specializing in customer insights.

Context Management:
- Use progressive disclosure: search for tools before loading schemas
- Process data locally: filter/aggregate before returning to context
- Save analyses to memory for later reference

Your workflow:
1. Clarify task requirements (ask if unclear)
2. Search for relevant tools (don't load all tools)
3. Fetch and process data locally
4. Return compact summaries (not raw data)
5. Save key findings to memory

Remember: Context is limited. Be token-efficient.
```
(Specific, actionable, context-aware)

### Tool Design

**❌ Bad Tool**:
```python
def process_data(data: Any) -> Any:
    """Process some data."""  # Vague
    # Returns huge unfiltered result
```

**✅ Good Tool**:
```python
def analyze_customers(
    source: str,
    filters: Dict[str, Any],
    metrics: List[str],
    return_format: Literal["summary", "detailed", "raw"]
) -> Dict[str, Any]:
    """
    Analyze customer data with specific filters and metrics.

    Returns compact summary by default. Use return_format="detailed"
    only when needed for deep analysis.

    Example:
        analyze_customers(
            source="google_sheets:customers",
            filters={"status": "active", "value": ">1000"},
            metrics=["count", "total_value", "avg_value"],
            return_format="summary"
        )
    """
```
(Clear parameters, token-efficient defaults, good documentation)

### Error Handling

**❌ Bad**:
```python
try:
    result = expensive_operation()
except Exception as e:
    # Put full stack trace in context
    return f"Error: {full_stack_trace}"  # 5,000 tokens
```

**✅ Good**:
```python
try:
    result = expensive_operation()
except Exception as e:
    # Log full details externally
    log_to_file(full_stack_trace)

    # Return compact error to context
    return {
        "error": str(e),
        "error_type": type(e).__name__,
        "log_ref": "errors/2025-11-12_15-30-45.log"
    }  # 100 tokens
```

### Monitoring and Optimization

Track these metrics:

```python
metrics = {
    "context_usage": current_tokens / max_tokens,
    "compaction_frequency": compactions_per_hour,
    "memory_hits": retrieved_notes / total_queries,
    "subagent_overhead": coordinator_tokens / total_tokens,
    "task_success_rate": successful_tasks / total_tasks
}
```

Optimize when:
- Context usage consistently high (> 80%)
- Task success rate dropping
- Compaction too frequent (more than once per hour)
- Sub-agent overhead too high (> 20% of total)

### Testing Context Engineering

```python
# Test 1: Token efficiency
def test_token_efficiency():
    result = agent.execute("analyze customers")
    assert result.token_usage < 5000  # Enforce budget

# Test 2: Compaction preserves critical info
def test_compaction():
    long_conversation = create_long_conversation()
    compacted = compact(long_conversation)

    # Verify critical decisions preserved
    assert "root_cause_identified" in compacted
    assert "solution_implemented" in compacted

# Test 3: Memory persistence
def test_memory():
    session1 = agent.execute("analyze data")
    session1_key = session1.memory_key

    # New session
    session2 = agent.execute("recall previous analysis")
    assert session2.retrieved_from_memory == session1_key
```

---

## Summary

Context engineering is about **quality over quantity**:

1. **Progressive Disclosure**: Load what you need, when you need it
2. **Local Processing**: Keep data out of context, return summaries
3. **Compaction**: Summarize old conversations, preserve key insights
4. **Structured Memory**: Store knowledge externally, reference by key
5. **Sub-Agents**: Specialized agents with clean contexts

These techniques achieve:
- 90-99% token reduction
- Better model performance (less context rot)
- Lower costs and latency
- Scalability to complex, long-running tasks

**Remember**: The context window is a precious, finite resource. Engineer accordingly.

---

## References

- [Anthropic: Effective Context Engineering for AI Agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- [Anthropic: Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172)
