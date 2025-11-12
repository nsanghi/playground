/**
 * Example 3: Context-Efficient Data Processing
 *
 * This example demonstrates how to filter and transform large datasets
 * locally before returning results to the model.
 *
 * KEY BENEFIT:
 * A 50,000-row spreadsheet can be filtered to 10 relevant rows locally,
 * passing only the summary through the model instead of all data.
 */

import * as gdrive from '../servers/google-drive/index.js';

async function main() {
  console.log('=== Example 3: Context-Efficient Data Processing ===\n');

  // Fetch a large dataset from Google Sheets
  console.log('Fetching all rows from Google Sheet...');
  const allRows = await gdrive.getSheet({ sheetId: 'abc123' });
  console.log(`Retrieved ${allRows.length} total rows\n`);

  // Process locally - filter for pending orders
  console.log('Processing data locally (NOT through model)...');
  const pendingOrders = allRows.filter(row => row.Status === 'pending');
  console.log(`Found ${pendingOrders.length} pending orders\n`);

  // Calculate statistics locally
  const totalPendingAmount = pendingOrders.reduce(
    (sum, row) => sum + Number(row.Amount),
    0
  );

  const avgPendingAmount = totalPendingAmount / pendingOrders.length;

  // Only return summary to the model
  console.log('Summary (this is all the model sees):');
  console.log('--------------------------------------');
  console.log(`Total pending orders: ${pendingOrders.length}`);
  console.log(`Total pending amount: $${totalPendingAmount}`);
  console.log(`Average order value: $${avgPendingAmount.toFixed(2)}`);
  console.log('\nFirst 3 pending orders:');
  console.log(pendingOrders.slice(0, 3));

  console.log('\n✓ Processed large dataset locally, returned only summary!');
  console.log(`✓ Token savings: ~${(allRows.length - 3) * 50} tokens`);
}

main().catch(console.error);
