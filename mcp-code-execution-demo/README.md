# MCP Code Execution Demo

This project demonstrates code-based tool access patterns from Anthropic's blog post on "Code Execution with MCP".

## Key Concepts Demonstrated

### 1. Code-Based Tool Access
Instead of loading all tool definitions upfront, agents write code to interact with MCP servers on-demand.

**Traditional approach**: Load all tool definitions → 150,000 tokens
**Code-based approach**: Load only needed tools → 2,000 tokens (98.7% savings)

### 2. Progressive Disclosure
Tools are discovered on-demand through filesystem navigation and search functions.

### 3. Context-Efficient Data Processing
Large datasets are filtered and transformed locally before results flow through the model.

### 4. Powerful Control Flow
Native loops, conditionals, and error handling without chaining tool calls.

### 5. Privacy-Preserving Operations
Intermediate results stay in the execution environment; PII can be tokenized automatically.

### 6. State Persistence and Skills
Agents save intermediate results and create reusable functions.

## Project Structure

```
mcp-code-execution-demo/
├── client/               # MCP client implementation
│   └── client.ts        # Core callMCPTool function
├── servers/             # MCP server wrappers
│   ├── google-drive/   # Google Drive MCP server
│   ├── salesforce/     # Salesforce MCP server
│   ├── slack/          # Slack MCP server
│   └── filesystem/     # Filesystem MCP server
├── examples/           # Usage examples
│   ├── 1-basic-usage.ts
│   ├── 2-progressive-disclosure.ts
│   ├── 3-data-processing.ts
│   ├── 4-control-flow.ts
│   ├── 5-privacy-preserving.ts
│   └── 6-state-persistence.ts
└── workspace/          # Persistent storage for agent data

```

## Benefits

- **Token Efficiency**: 98.7% reduction in token usage
- **Lower Latency**: Fewer round-trips through the model
- **Improved Composition**: Complex workflows with native code patterns
- **Privacy**: Sensitive data can stay in execution environment
- **Persistence**: State maintained across agent runs

## Trade-offs

Code execution requires:
- Secure sandboxing
- Resource limits and monitoring
- Operational infrastructure

These costs must be weighed against the benefits for your use case.

## Running Examples

Each example in `examples/` demonstrates a specific pattern from the blog post:

```bash
# Example 1: Basic usage - Simple tool calls
node examples/1-basic-usage.ts

# Example 2: Progressive disclosure - On-demand tool discovery
node examples/2-progressive-disclosure.ts

# Example 3: Data processing - Filter data locally
node examples/3-data-processing.ts

# Example 4: Control flow - Loops and conditionals
node examples/4-control-flow.ts

# Example 5: Privacy preserving - PII tokenization
node examples/5-privacy-preserving.ts

# Example 6: State persistence - Save and reuse code
node examples/6-state-persistence.ts
```

## References

- [Anthropic Blog: Code Execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp)
- [MCP Documentation](https://modelcontextprotocol.io/)
