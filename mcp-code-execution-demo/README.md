# Context Engineering for AI Agents

Python examples demonstrating effective context engineering principles for AI agents using MCP (Model Context Protocol) and Anthropic Claude.

This project showcases practical implementation of techniques from Anthropic's blog post:
**[Effective Context Engineering for AI Agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)**

## Core Philosophy

> "Find the smallest set of high-signal tokens that maximize the likelihood of some desired outcome."

Context engineering is about curating and managing the optimal set of tokens during LLM inference. As context windows grow larger, maintaining quality becomes more important than maximizing quantity.

## Key Concepts Demonstrated

### 1. **Progressive Disclosure (Just-in-Time Context Loading)**
Load only the information you need, when you need it.

- **Traditional**: Load all 100 tools upfront = 150,000 tokens
- **Progressive**: Load 2-3 tools as needed = 2,000 tokens
- **Savings**: 98.7%

### 2. **Context-Efficient Data Processing**
Process large datasets locally, return compact summaries.

- **Traditional**: Pass 50,000-row spreadsheet through model multiple times
- **Efficient**: Filter locally, return 5-row summary
- **Savings**: 99%+

### 3. **Compaction Strategies**
Summarize long conversations to manage context limits.

- Preserve critical decisions and recent context
- Discard redundant outputs and dead-end explorations
- Maintain task continuity across context windows

### 4. **Structured Note-Taking**
Store knowledge outside the context window.

- **In Context**: 10-token reference key
- **In Storage**: 10,000-token analysis document
- **Savings**: 99.9%

### 5. **Sub-Agent Architecture**
Specialized agents handle focused tasks with clean contexts.

- **Traditional**: Single agent, 45,000+ tokens
- **Sub-Agents**: Multiple specialized agents, 5,000 tokens total
- **Savings**: 70-90%

## Project Structure

```
mcp-code-execution-demo/
├── src/
│   └── context_engineering_demo/
│       ├── __init__.py
│       ├── mcp_client.py          # MCP client with progressive disclosure
│       ├── servers.py              # Clean MCP server wrappers
│       └── context_utils.py        # Utilities (compaction, memory, etc.)
├── examples/
│   ├── 1_progressive_disclosure.py
│   ├── 2_context_efficient_processing.py
│   ├── 3_compaction_strategies.py
│   ├── 4_structured_note_taking.py
│   └── 5_subagent_architecture.py
├── workspace/                      # Persistent storage for agent memory
├── pyproject.toml
├── README.md
└── CONCEPTS.md                     # Detailed concept explanations
```

## Installation

### Prerequisites
- Python 3.10 or higher
- pip or uv package manager

### Setup

```bash
# Navigate to the demo directory
cd mcp-code-execution-demo

# Install dependencies
pip install -e .

# Or using uv (faster)
uv pip install -e .
```

## Running the Examples

Each example is a standalone script demonstrating specific context engineering principles:

```bash
# Example 1: Progressive Disclosure
python examples/1_progressive_disclosure.py

# Example 2: Context-Efficient Data Processing
python examples/2_context_efficient_processing.py

# Example 3: Compaction Strategies
python examples/3_compaction_strategies.py

# Example 4: Structured Note-Taking
python examples/4_structured_note_taking.py

# Example 5: Sub-Agent Architecture
python examples/5_subagent_architecture.py
```

Each example:
- Demonstrates a specific context engineering pattern
- Shows token usage before/after optimization
- Includes detailed explanations and best practices
- Provides real-world application scenarios

## Example Output

### Example 1: Progressive Disclosure

```
Stage 1: Initial Discovery (names only)
  - google_drive__get_document
  - google_drive__get_sheet
  [Tokens] ~200 tokens

Stage 2: Get Descriptions
  [Tokens] ~500 tokens

Stage 3: Get Full Schema (only when needed)
  [Tokens] ~1,000 tokens

Total: 1,700 tokens vs. 150,000 tokens (98.9% savings!)
```

### Example 2: Context-Efficient Processing

```
Retrieved 100 rows from Google Sheets
Full dataset: ~25,000 tokens

Processing locally (not through model)...
Filtered to 15 high-priority orders

Summary sent to model: ~500 tokens

Token savings: 98%+
```

## Key Principles from the Anthropic Blog

### 1. Context as a Finite Resource

Like human working memory, the context window is limited. Even with large windows:
- Models experience "context rot" - decreased accuracy with more context
- Every token competes for the model's attention
- Quality beats quantity

### 2. Just-in-Time vs. Upfront Loading

**Upfront Loading** (❌):
- Load all possible tools and data immediately
- Consumes tokens before any useful work
- Doesn't scale to large tool libraries

**Just-in-Time Loading** (✅):
- Discover tools as needed through search or navigation
- Load only what's relevant to the current task
- Mirrors human information-seeking behavior

### 3. Local Processing for Intermediate Results

**Through Model** (❌):
```
Fetch data (25K tokens) →
Model processes (25K tokens in context) →
Transform (25K tokens still in context) →
Update destination (25K tokens still in context)
Total: 100K tokens
```

**Local Processing** (✅):
```
Fetch data (stays in execution environment, 0 context tokens) →
Process locally (0 context tokens) →
Return summary (500 tokens)
Total: 500 tokens
```

### 4. Memory Hierarchy

Like computers use RAM/disk, agents should use:
- **Context Window**: Active working memory (expensive, limited)
- **Persistent Storage**: Long-term memory (cheap, unlimited)
- **References**: Pointers to stored data (minimal tokens)

### 5. Specialization Through Sub-Agents

Complex tasks benefit from specialized agents:
- **Coordinator**: High-level planning and decision-making
- **Specialists**: Focused execution with domain expertise
- **Communication**: Compact summaries between agents

## Best Practices

### ✅ DO:
- Load minimal information upfront
- Process data locally before sending to model
- Use progressive disclosure for tool discovery
- Store knowledge in persistent memory
- Return summaries, not raw data
- Compact conversations when approaching limits
- Use specialized sub-agents for complex tasks

### ❌ DON'T:
- Load all tools/data "just in case"
- Pass large datasets through context multiple times
- Keep redundant information in context
- Store everything in the context window
- Return full logs when summaries suffice

## Token Savings Summary

| Technique | Traditional | Optimized | Savings |
|-----------|-------------|-----------|---------|
| Tool Loading | 150,000 | 2,000 | 98.7% |
| Data Processing | 100,000 | 500 | 99.5% |
| Persistent Memory | 10,000 | 10 | 99.9% |
| Sub-Agents | 45,000 | 5,000 | 88.9% |

## Real-World Applications

These techniques are used in production systems for:

1. **Software Development Agents**
   - Code search and analysis
   - Multi-file refactoring
   - Test generation

2. **Data Analysis Agents**
   - Large dataset processing
   - Multi-source data integration
   - Report generation

3. **Customer Support Agents**
   - Knowledge base search
   - Multi-step troubleshooting
   - Case management

4. **Research Agents**
   - Literature review
   - Multi-document analysis
   - Knowledge synthesis

## Implementation Notes

### MCP Integration

This demo uses simplified MCP client implementations for educational purposes. In production:

1. Use the official [MCP SDK](https://modelcontextprotocol.io/)
2. Connect to real MCP servers (Google Drive, Salesforce, etc.)
3. Implement proper authentication and error handling
4. Add resource limits and sandboxing for code execution

### Anthropic Claude Integration

For production use with Claude:

```python
import anthropic

client = anthropic.Anthropic(api_key="your-key")

# Use with context engineering patterns
response = client.messages.create(
    model="claude-sonnet-4-5-20250929",
    max_tokens=1024,
    messages=[
        # Minimal, high-signal messages
        {"role": "user", "content": "Analyze customer_data_q4 from memory"}
    ]
)
```

## Trade-offs and Considerations

### Benefits:
- ✅ Massive token reduction (90-99%)
- ✅ Lower costs (fewer tokens = less expensive)
- ✅ Reduced latency (less data to process)
- ✅ Better model performance (less context rot)
- ✅ Improved scalability

### Costs:
- ⚠️ More complex architecture
- ⚠️ Requires code execution environment
- ⚠️ Need for persistent storage
- ⚠️ Additional infrastructure

The trade-offs favor context engineering for:
- Large-scale applications
- Complex, multi-step workflows
- Long-running tasks
- Privacy-sensitive operations

## Learning Resources

### Anthropic Blog Posts:
- [Effective Context Engineering for AI Agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- [Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)

### MCP Resources:
- [Model Context Protocol Specification](https://modelcontextprotocol.io/)
- [MCP GitHub Repository](https://github.com/modelcontextprotocol)

### Additional Reading:
- [Anthropic Claude Documentation](https://docs.anthropic.com/)
- [Prompt Engineering Guide](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering)

## Contributing

This is an educational demo project. Contributions welcome:
- Additional examples showcasing context engineering
- Improvements to existing examples
- Real-world case studies
- Performance benchmarks

## License

MIT License - See LICENSE file for details

## Acknowledgments

Based on research and techniques from:
- Anthropic's AI Safety and Research teams
- The Model Context Protocol working group
- The broader AI agent development community

---

**Remember**: Context engineering is not about tricks or hacks—it's about thoughtful design that mirrors how humans efficiently manage information. Treat the context window as a precious, finite resource and engineer accordingly.
