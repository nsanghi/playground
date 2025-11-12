/**
 * Get Document Tool
 *
 * Retrieves a Google Drive document by its ID.
 * This demonstrates the basic pattern of wrapping MCP tools as code.
 */

import { callMCPTool } from '../../client/client.js';

export interface GetDocumentInput {
  documentId: string;
}

export interface GetDocumentOutput {
  content: string;
}

/**
 * Retrieves a Google Drive document
 *
 * @param input - The document ID to retrieve
 * @returns The document content
 *
 * @example
 * ```typescript
 * const doc = await getDocument({ documentId: 'abc123' });
 * console.log(doc.content);
 * ```
 */
export async function getDocument(
  input: GetDocumentInput
): Promise<GetDocumentOutput> {
  const result = await callMCPTool('google_drive__get_document', input);

  if (result.isError) {
    throw new Error(result.errorMessage || 'Failed to get document');
  }

  return { content: result.content };
}
