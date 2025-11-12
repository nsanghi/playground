/**
 * Example 6: State Persistence and Skills
 *
 * This example demonstrates how agents can:
 * 1. Save intermediate results to disk for later use
 * 2. Create reusable skills (functions) that can be called across sessions
 *
 * KEY BENEFIT:
 * Progress is preserved across agent runs, and common patterns
 * become reusable skills instead of being re-implemented each time.
 */

import * as gdrive from '../servers/google-drive/index.js';
import * as fs from '../servers/filesystem/index.js';

// Reusable skill: Convert sheet data to CSV and save it
async function saveSheetAsCsv(sheetId: string, outputPath: string): Promise<string> {
  console.log(`[Skill] Converting sheet ${sheetId} to CSV...`);

  // Fetch the sheet data
  const data = await gdrive.getSheet({ sheetId });

  // Convert to CSV format
  const headers = Object.keys(data[0]);
  const csvRows = [
    headers.join(','), // Header row
    ...data.map(row => headers.map(h => row[h]).join(',')) // Data rows
  ];
  const csv = csvRows.join('\n');

  // Save to workspace
  await fs.writeFile({
    path: outputPath,
    content: csv
  });

  console.log(`[Skill] ✓ Saved to ${outputPath}`);
  return outputPath;
}

// Reusable skill: Load and parse CSV file
async function loadCsvFile(filePath: string): Promise<any[]> {
  console.log(`[Skill] Loading CSV from ${filePath}...`);

  const content = await fs.readFile({ path: filePath });
  const lines = content.split('\n');
  const headers = lines[0].split(',');

  const data = lines.slice(1).map(line => {
    const values = line.split(',');
    const row: any = {};
    headers.forEach((header, index) => {
      row[header] = values[index];
    });
    return row;
  });

  console.log(`[Skill] ✓ Loaded ${data.length} rows`);
  return data;
}

async function main() {
  console.log('=== Example 6: State Persistence and Skills ===\n');

  // Part 1: Save intermediate results
  console.log('Part 1: Saving Intermediate Results');
  console.log('------------------------------------');

  const workspacePath = './workspace/leads-export.csv';

  // Use the reusable skill
  await saveSheetAsCsv('abc123', workspacePath);

  console.log('\n✓ Intermediate data saved to disk');
  console.log('✓ Can be accessed in future agent runs');

  // Part 2: Resume from saved state
  console.log('\n\nPart 2: Resuming from Saved State');
  console.log('----------------------------------');

  // In a new agent session, load the saved data
  const savedData = await loadCsvFile(workspacePath);

  console.log(`Loaded ${savedData.length} leads from previous session`);
  console.log('First lead:', savedData[0]);

  // Part 3: Build on saved state
  console.log('\n\nPart 3: Building on Saved State');
  console.log('--------------------------------');

  const pendingLeads = savedData.filter(lead => lead.Status === 'pending');
  console.log(`Found ${pendingLeads.length} pending leads to process`);

  // Save the filtered results for next time
  const filteredCsv = [
    'Id,Customer,Amount,Status',
    ...pendingLeads.map(l => `${l.Id},${l.Customer},${l.Amount},${l.Status}`)
  ].join('\n');

  await fs.writeFile({
    path: './workspace/pending-leads.csv',
    content: filteredCsv
  });

  console.log('✓ Saved filtered results for future processing');

  // Part 4: Demonstrate skill reusability
  console.log('\n\nPart 4: Skill Reusability');
  console.log('-------------------------');

  console.log('These skills can be reused across different workflows:');
  console.log('- saveSheetAsCsv(): Export any sheet to CSV');
  console.log('- loadCsvFile(): Load any saved CSV data');
  console.log('\nThey become part of the agent\'s "toolkit" without');
  console.log('needing to be redefined each time!');

  console.log('\n✓ State persisted across agent runs!');
  console.log('✓ Reusable skills created for common patterns!');
}

main().catch(console.error);
