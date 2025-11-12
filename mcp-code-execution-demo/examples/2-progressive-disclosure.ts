/**
 * Example 2: Progressive Disclosure
 *
 * This example demonstrates how agents can discover tools on-demand
 * through filesystem navigation and search, rather than loading all
 * tool definitions upfront.
 *
 * KEY BENEFIT:
 * Models can navigate the servers/ directory structure to find tools
 * as needed, dramatically reducing initial context requirements.
 */

import { searchTools } from '../client/client.js';
import * as fs from 'fs/promises';
import * as path from 'path';

async function main() {
  console.log('=== Example 2: Progressive Disclosure ===\n');

  // Approach 1: Filesystem navigation
  console.log('Approach 1: Discovering tools via filesystem');
  console.log('------------------------------------------');

  const serversDir = path.join(__dirname, '..', 'servers');
  const serverNames = await fs.readdir(serversDir);

  console.log('Available MCP servers:');
  for (const server of serverNames) {
    const serverPath = path.join(serversDir, server);
    const stats = await fs.stat(serverPath);

    if (stats.isDirectory()) {
      console.log(`\n📁 ${server}/`);

      // List available tools in this server
      const files = await fs.readdir(serverPath);
      const tools = files.filter(f => f.endsWith('.ts') && f !== 'index.ts');

      for (const tool of tools) {
        const toolName = tool.replace('.ts', '');
        console.log(`   └─ ${toolName}()`);
      }
    }
  }

  // Approach 2: Search with different detail levels
  console.log('\n\nApproach 2: Searching tools by query');
  console.log('------------------------------------------');

  // Level 1: Name only (minimal tokens)
  console.log('\nLevel 1 - Names only:');
  const names = await searchTools('google', 'name');
  console.log(names);

  // Level 2: Name + description (moderate tokens)
  console.log('\nLevel 2 - With descriptions:');
  const withDesc = await searchTools('google', 'description');
  console.log(withDesc);

  // Level 3: Full schema (only when needed)
  console.log('\nLevel 3 - Full schemas:');
  const full = await searchTools('google', 'full');
  console.log(JSON.stringify(full, null, 2));

  console.log('\n✓ Tools discovered progressively, not loaded all at once!');
}

main().catch(console.error);
