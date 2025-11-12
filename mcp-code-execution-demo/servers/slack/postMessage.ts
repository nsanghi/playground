/**
 * Post Message Tool
 *
 * Posts a message to a Slack channel.
 */

import { callMCPTool } from '../../client/client.js';

export interface PostMessageInput {
  channel: string;
  text: string;
}

export interface PostMessageOutput {
  success: boolean;
  messageId: string;
  timestamp: string;
}

/**
 * Posts a message to a Slack channel
 *
 * @param input - Channel and message text
 * @returns Success status and message metadata
 */
export async function postMessage(
  input: PostMessageInput
): Promise<PostMessageOutput> {
  const result = await callMCPTool('slack__post_message', input);

  if (result.isError) {
    throw new Error(result.errorMessage || 'Failed to post message');
  }

  return result.content;
}
