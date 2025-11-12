/**
 * Read File Tool
 *
 * Reads a file from the filesystem.
 */

import { callMCPTool } from '../../client/client.js';

export interface ReadFileInput {
  path: string;
}

/**
 * Reads a file from the filesystem
 *
 * @param input - File path to read
 * @returns File content as string
 */
export async function readFile(input: ReadFileInput): Promise<string> {
  const result = await callMCPTool('filesystem__read_file', input);

  if (result.isError) {
    throw new Error(result.errorMessage || 'Failed to read file');
  }

  return result.content;
}
