/**
 * Example 1: Basic Usage
 *
 * This example demonstrates the fundamental pattern from the blog:
 * Instead of loading all tool definitions upfront, we import only
 * the tools we need and use them as regular TypeScript functions.
 *
 * TOKEN SAVINGS:
 * - Traditional MCP: ~150,000 tokens (all tool definitions loaded)
 * - Code-based approach: ~2,000 tokens (only used tools)
 * - Savings: 98.7%
 */

import * as gdrive from '../servers/google-drive/index.js';
import * as salesforce from '../servers/salesforce/index.js';

async function main() {
  console.log('=== Example 1: Basic Usage ===\n');

  // Step 1: Get a document from Google Drive
  console.log('Step 1: Fetching document from Google Drive...');
  const doc = await gdrive.getDocument({ documentId: 'abc123' });
  console.log('Document retrieved:', doc.content.substring(0, 100) + '...\n');

  // Step 2: Update Salesforce with the transcript
  // Notice: The data flows directly from Drive → Salesforce
  // It doesn't need to pass through the model's context
  console.log('Step 2: Updating Salesforce record...');
  const result = await salesforce.updateRecord({
    objectType: 'SalesMeeting',
    recordId: '00Q5f000001abcXYZ',
    data: { Notes: doc.content }
  });

  console.log('Update result:', result);
  console.log('\n✓ Completed without loading all tool definitions upfront!');
}

main().catch(console.error);
