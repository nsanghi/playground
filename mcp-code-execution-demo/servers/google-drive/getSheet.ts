/**
 * Get Sheet Tool
 *
 * Retrieves data from a Google Sheet.
 * This demonstrates how large datasets can be processed locally
 * instead of passing all data through the model.
 */

import { callMCPTool } from '../../client/client.js';

export interface GetSheetInput {
  sheetId: string;
}

export interface SheetRow {
  [key: string]: string | number;
}

/**
 * Retrieves data from a Google Sheet
 *
 * @param input - The sheet ID to retrieve
 * @returns Array of row objects
 *
 * @example
 * ```typescript
 * const allRows = await getSheet({ sheetId: 'abc123' });
 * // Filter locally instead of passing all data through model
 * const pending = allRows.filter(row => row.Status === 'pending');
 * ```
 */
export async function getSheet(input: GetSheetInput): Promise<SheetRow[]> {
  const result = await callMCPTool('google_drive__get_sheet', input);

  if (result.isError) {
    throw new Error(result.errorMessage || 'Failed to get sheet');
  }

  return result.content;
}
