/**
 * Google Drive MCP Server Wrapper
 *
 * This module provides type-safe wrappers around Google Drive MCP tools.
 * Instead of loading all tool definitions upfront, these functions are
 * discovered and loaded on-demand as the agent navigates the filesystem.
 */

export { getDocument } from './getDocument.js';
export { getSheet } from './getSheet.js';
