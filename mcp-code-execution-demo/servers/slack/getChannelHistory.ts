/**
 * Get Channel History Tool
 *
 * Retrieves message history from a Slack channel.
 */

import { callMCPTool } from '../../client/client.js';

export interface GetChannelHistoryInput {
  channel: string;
  limit?: number;
}

export interface SlackMessage {
  text: string;
  user: string;
  timestamp: string;
}

/**
 * Retrieves message history from a Slack channel
 *
 * @param input - Channel ID and optional limit
 * @returns Array of messages
 *
 * @example
 * ```typescript
 * const messages = await getChannelHistory({ channel: 'C123456' });
 * const hasDeployment = messages.some(m =>
 *   m.text.includes('deployment complete')
 * );
 * ```
 */
export async function getChannelHistory(
  input: GetChannelHistoryInput
): Promise<SlackMessage[]> {
  const result = await callMCPTool('slack__get_channel_history', input);

  if (result.isError) {
    throw new Error(result.errorMessage || 'Failed to get channel history');
  }

  return result.content;
}
