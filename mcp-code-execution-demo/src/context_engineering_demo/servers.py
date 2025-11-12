"""
MCP Server Wrappers

These modules provide clean, typed interfaces to MCP servers.
In production, these would connect to actual MCP servers.

Context Engineering Note:
By importing only the servers you need, you avoid loading unnecessary tool definitions.
This is the foundation of progressive disclosure.
"""

from typing import Any, Dict, List, Optional
from .mcp_client import get_client


# ============================================================================
# Google Drive Server
# ============================================================================

class GoogleDrive:
    """Wrapper for Google Drive MCP server tools."""

    def __init__(self):
        self.client = get_client()

    async def get_document(self, document_id: str) -> Dict[str, Any]:
        """
        Retrieve a Google Drive document.

        Context Engineering: Returns structured, token-efficient data.
        """
        result = await self.client.call_tool(
            "google_drive__get_document",
            {"document_id": document_id}
        )
        return result

    async def get_sheet(self, sheet_id: str, range_: Optional[str] = None) -> Dict[str, Any]:
        """
        Retrieve data from a Google Sheet.

        Context Engineering: Returns raw data that should be processed locally
        to avoid passing large datasets through the model multiple times.
        """
        args = {"sheet_id": sheet_id}
        if range_:
            args["range"] = range_

        result = await self.client.call_tool("google_drive__get_sheet", args)
        return result

    async def list_files(self, query: Optional[str] = None) -> Dict[str, Any]:
        """List files in Google Drive."""
        args = {}
        if query:
            args["query"] = query

        result = await self.client.call_tool("google_drive__list_files", args)
        return result


# ============================================================================
# Salesforce Server
# ============================================================================

class Salesforce:
    """Wrapper for Salesforce MCP server tools."""

    def __init__(self):
        self.client = get_client()

    async def update_record(
        self,
        object_type: str,
        record_id: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update a Salesforce record.

        Context Engineering: Data flows directly from source to destination
        without passing through the model's context.
        """
        result = await self.client.call_tool(
            "salesforce__update_record",
            {
                "object_type": object_type,
                "record_id": record_id,
                "data": data
            }
        )
        return result

    async def query(self, soql: str) -> Dict[str, Any]:
        """
        Execute a SOQL query.

        Context Engineering: Query results should be filtered/aggregated
        locally before returning to the model.
        """
        result = await self.client.call_tool("salesforce__query", {"query": soql})
        return result


# ============================================================================
# Slack Server
# ============================================================================

class Slack:
    """Wrapper for Slack MCP server tools."""

    def __init__(self):
        self.client = get_client()

    async def get_messages(self, channel_id: str) -> Dict[str, Any]:
        """
        Retrieve messages from a Slack channel.

        Context Engineering: Messages should be filtered/summarized locally
        rather than passing all messages through the model.
        """
        result = await self.client.call_tool(
            "slack__get_messages",
            {"channel_id": channel_id}
        )
        return result

    async def post_message(self, channel_id: str, text: str) -> Dict[str, Any]:
        """Post a message to a Slack channel."""
        result = await self.client.call_tool(
            "slack__post_message",
            {"channel_id": channel_id, "text": text}
        )
        return result


# ============================================================================
# Convenience instances for examples
# ============================================================================

google_drive = GoogleDrive()
salesforce = Salesforce()
slack = Slack()
