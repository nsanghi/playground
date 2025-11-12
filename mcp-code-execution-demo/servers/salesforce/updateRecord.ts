/**
 * Update Record Tool
 *
 * Updates a Salesforce record with new data.
 */

import { callMCPTool } from '../../client/client.js';

export interface UpdateRecordInput {
  objectType: string;
  recordId: string;
  data: Record<string, any>;
}

export interface UpdateRecordOutput {
  success: boolean;
  recordId: string;
  updatedFields: string[];
}

/**
 * Updates a Salesforce record
 *
 * @param input - The record update parameters
 * @returns Update result with success status
 *
 * @example
 * ```typescript
 * await updateRecord({
 *   objectType: 'SalesMeeting',
 *   recordId: '00Q5f000001abcXYZ',
 *   data: { Notes: transcript }
 * });
 * ```
 */
export async function updateRecord(
  input: UpdateRecordInput
): Promise<UpdateRecordOutput> {
  const result = await callMCPTool('salesforce__update_record', input);

  if (result.isError) {
    throw new Error(result.errorMessage || 'Failed to update record');
  }

  return result.content;
}
