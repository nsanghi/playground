/**
 * Write File Tool
 *
 * Writes data to a file in the filesystem.
 */

import { callMCPTool } from '../../client/client.js';

export interface WriteFileInput {
  path: string;
  content: string;
}

export interface WriteFileOutput {
  success: boolean;
  bytesWritten: number;
}

/**
 * Writes data to a file
 *
 * @param input - File path and content
 * @returns Write result with success status
 */
export async function writeFile(
  input: WriteFileInput
): Promise<WriteFileOutput> {
  const result = await callMCPTool('filesystem__write_file', input);

  if (result.isError) {
    throw new Error(result.errorMessage || 'Failed to write file');
  }

  return result.content;
}
