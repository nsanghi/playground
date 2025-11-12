/**
 * Example 4: Powerful Control Flow
 *
 * This example demonstrates native loops, conditionals, and error handling
 * without the need to chain tool calls through the model.
 *
 * KEY BENEFIT:
 * Complex workflows (polling, retries, batch processing) can execute
 * natively without multiple round-trips through the model.
 */

import * as slack from '../servers/slack/index.js';

async function main() {
  console.log('=== Example 4: Powerful Control Flow ===\n');

  // Example: Poll Slack channel until deployment is complete
  console.log('Polling Slack for deployment status...\n');

  let found = false;
  let attempts = 0;
  const maxAttempts = 5;

  while (!found && attempts < maxAttempts) {
    attempts++;
    console.log(`Attempt ${attempts}/${maxAttempts}...`);

    // Get channel messages
    const messages = await slack.getChannelHistory({ channel: 'C123456' });

    // Check if deployment is complete
    found = messages.some(m => m.text.includes('deployment complete'));

    if (found) {
      console.log('✓ Deployment complete message found!');
      console.log(`  Message: "${messages.find(m => m.text.includes('deployment complete'))?.text}"`);
    } else {
      console.log('  Still waiting...');
      // Wait 5 seconds before next check (simulated)
      await new Promise(r => setTimeout(r, 1000));
    }
  }

  if (!found) {
    console.log('\n⚠ Timeout: Deployment not completed within expected time');
  }

  // Example: Batch processing with error handling
  console.log('\n\nBatch Processing with Error Handling:');
  console.log('--------------------------------------');

  const channels = ['C123456', 'C789012', 'C345678'];
  const results = [];

  for (const channel of channels) {
    try {
      const messages = await slack.getChannelHistory({ channel });
      results.push({
        channel,
        success: true,
        messageCount: messages.length
      });
      console.log(`✓ Channel ${channel}: ${messages.length} messages`);
    } catch (error) {
      results.push({
        channel,
        success: false,
        error: error instanceof Error ? error.message : String(error)
      });
      console.log(`✗ Channel ${channel}: Failed`);
    }
  }

  console.log('\nBatch Summary:', results);

  console.log('\n✓ Complex control flow executed natively!');
  console.log('✓ No need to chain multiple tool calls through the model');
}

main().catch(console.error);
