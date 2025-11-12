# MCP Code Execution Concepts

This document explains the key concepts from Anthropic's blog post "Code Execution with MCP" and how they're demonstrated in this project.

## The Core Problem

Traditional MCP implementations have two major inefficiencies:

### 1. Tool Definition Overload
Loading all tool definitions upfront consumes excessive tokens before the model even reads a user request. In a large organization with hundreds of tools, this could consume 50,000+ tokens just for definitions.

### 2. Intermediate Result Bloat
Data flows through the model multiple times, duplicating tokens. For example:
- Fetch a 2-hour meeting transcript (25,000 tokens)
- Model processes it (25,000 tokens)
- Update Salesforce with it (25,000 tokens again)
- **Total: ~75,000 tokens** for what should be a simple data transfer

## The Solution: Code-Based Tool Access

Instead of direct tool calls, present MCP servers as **code APIs**. Agents write code to interact with tools, enabling:

1. **On-demand tool loading** (progressive disclosure)
2. **Local data processing** (context efficiency)
3. **Native control flow** (loops, conditionals)
4. **Privacy preservation** (data stays in execution environment)
5. **State persistence** (save work across sessions)

## Implementation Pattern

### Traditional Approach
```json
// Model's context contains ALL tool definitions:
{
  "tools": [
    {"name": "google_drive__get_document", "schema": {...}},
    {"name": "google_drive__get_sheet", "schema": {...}},
    {"name": "google_drive__list_files", "schema": {...}},
    // ... 100 more tools ...
  ]
}
// Result: 150,000 tokens before any work is done
```

### Code-Based Approach
```typescript
// Agent writes code, discovers tools on-demand:
import * as gdrive from './servers/google-drive';
import * as salesforce from './servers/salesforce';

const doc = await gdrive.getDocument({ documentId: 'abc123' });
await salesforce.updateRecord({
  recordId: 'xyz',
  data: { Notes: doc.content }
});
// Result: 2,000 tokens (98.7% savings)
```

## Key Concepts Demonstrated

### 1. Progressive Disclosure (Example 2)

**Problem**: Loading all tool definitions wastes tokens.

**Solution**: Tools are discovered through filesystem navigation or search:

```typescript
// Navigate filesystem to find tools
const servers = await fs.readdir('./servers/');
// → ['google-drive', 'salesforce', 'slack']

// Or search with different detail levels
await searchTools('google', 'name');        // Just names
await searchTools('google', 'description'); // + descriptions
await searchTools('google', 'full');        // + full schemas
```

**Benefit**: Load only what you need, when you need it.

### 2. Context-Efficient Data Processing (Example 3)

**Problem**: Passing large datasets through the model wastes tokens.

**Solution**: Filter and transform data locally:

```typescript
// Fetch 50,000 rows (but don't pass through model)
const allRows = await gdrive.getSheet({ sheetId: 'abc123' });

// Filter locally
const pending = allRows.filter(row => row.Status === 'pending');

// Only return summary to model
console.log(`Found ${pending.length} pending orders`);
console.log(pending.slice(0, 5)); // Just first 5
```

**Benefit**: Process 50,000 rows, only use tokens for 5.

### 3. Powerful Control Flow (Example 4)

**Problem**: Complex workflows require chaining many tool calls.

**Solution**: Use native code patterns:

```typescript
// Poll until deployment completes
let found = false;
while (!found) {
  const messages = await slack.getChannelHistory({ channel: 'C123' });
  found = messages.some(m => m.text.includes('deployment complete'));
  if (!found) await sleep(5000);
}

// Batch processing with error handling
for (const channel of channels) {
  try {
    await processChannel(channel);
  } catch (error) {
    console.error(`Failed: ${channel}`);
  }
}
```

**Benefit**: Complex logic runs natively, not through model round-trips.

### 4. Privacy-Preserving Operations (Example 5)

**Problem**: Sensitive data shouldn't pass through the model.

**Solution**: Tokenize PII before model sees it:

```typescript
// Real data (never shown to model)
const customerData = {
  email: 'jane@acme.com',
  phone: '555-123-4567'
};

// Model sees tokenized version
const tokenized = {
  email: '[EMAIL_1]',
  phone: '[PHONE_1]'
};

// Real data flows source → destination directly
await salesforce.updateRecord({
  data: customerData  // Never through model
});
```

**Benefit**: Privacy-compliant data handling.

### 5. State Persistence and Skills (Example 6)

**Problem**: Agents can't remember work between sessions.

**Solution**: Save intermediate results and create reusable skills:

```typescript
// Reusable skill
async function saveSheetAsCsv(sheetId: string) {
  const data = await gdrive.getSheet({ sheetId });
  const csv = convertToCsv(data);
  await fs.writeFile(`./workspace/sheet-${sheetId}.csv`, csv);
  return `./workspace/sheet-${sheetId}.csv`;
}

// Save progress
const leads = await fetchLeads();
await saveSheetAsCsv(leads); // Available next session

// Resume later
const savedLeads = await loadCsvFile('./workspace/leads.csv');
```

**Benefit**: Work persists, common patterns become reusable.

## Token Savings Example

### Traditional MCP Workflow
```
1. Load all tool definitions: 50,000 tokens
2. User request: 100 tokens
3. Fetch transcript (25K tokens through model): 25,000 tokens
4. Process transcript: 25,000 tokens
5. Update Salesforce (25K tokens through model): 25,000 tokens
----------------------------------------
Total: 125,100 tokens
```

### Code-Based MCP Workflow
```
1. User request: 100 tokens
2. Agent writes code to:
   - Import gdrive module
   - Fetch transcript (data stays in code)
   - Update Salesforce (data flows directly)
3. Code execution: 1,900 tokens
----------------------------------------
Total: 2,000 tokens

SAVINGS: 98.4% (123,100 tokens saved)
```

## Trade-offs

### Costs
- Requires secure code execution sandbox
- Need resource limits and monitoring
- Operational infrastructure complexity

### Benefits
- Massive token reduction (98%+)
- Lower latency (fewer round-trips)
- Better composability (native code patterns)
- Privacy preservation
- State persistence

## When to Use This Pattern

**Good fit:**
- Large tool repositories (dozens to hundreds of tools)
- Data transformation workflows (ETL, reporting)
- Privacy-sensitive operations
- Long-running workflows with state
- Complex control flow requirements

**Not needed:**
- Small, fixed set of tools (< 10)
- Simple request-response patterns
- No data processing requirements
- No privacy concerns
- Stateless operations

## References

- [Anthropic Blog: Code Execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [MCP Specification](https://spec.modelcontextprotocol.io/)
