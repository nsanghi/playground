"""
MCP Client for Context Engineering Demo

This module provides a simplified MCP client that demonstrates context-efficient
patterns for interacting with MCP servers. In a production environment, this would
connect to actual MCP servers via the MCP protocol.

Key Context Engineering Principles Demonstrated:
1. Just-in-time tool loading - Load only what you need
2. Progressive disclosure - Discover tools on-demand
3. Token-efficient responses - Return minimal, high-signal information
"""

import asyncio
import json
from typing import Any, Dict, List, Literal, Optional
from datetime import datetime


class MCPClient:
    """
    A lightweight MCP client that demonstrates context-efficient patterns.

    In production, this would use the actual MCP SDK to connect to real servers.
    For demonstration, we simulate MCP server responses to showcase context engineering.
    """

    def __init__(self):
        """Initialize the MCP client."""
        self.connected_servers = set()

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call an MCP tool with given arguments.

        Context Engineering Note:
        Tool calls should be designed to minimize token usage by:
        - Returning only essential information
        - Supporting filtering/aggregation at the source
        - Avoiding redundant data in responses

        Args:
            tool_name: Name of the tool to call (e.g., "google_drive__get_document")
            arguments: Tool arguments as a dictionary

        Returns:
            Tool response containing the result or error
        """
        print(f"[MCP] Calling tool: {tool_name}")
        print(f"[MCP] Arguments: {json.dumps(arguments, indent=2)}")

        # Simulate network delay
        await asyncio.sleep(0.1)

        # Route to appropriate mock handler
        result = await self._simulate_tool_call(tool_name, arguments)

        print(f"[MCP] Tool response received")
        return result

    async def _simulate_tool_call(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate MCP tool calls for demonstration purposes."""

        if tool_name == "google_drive__get_document":
            return {
                "content": f"# Meeting Notes - {arguments.get('document_id', 'unknown')}\n\n"
                          f"## Action Items\n"
                          f"- Follow up with client on proposal\n"
                          f"- Schedule next review meeting\n"
                          f"- Update project timeline\n\n"
                          f"## Decisions\n"
                          f"- Approved budget increase\n"
                          f"- Agreed on new milestone dates",
                "metadata": {
                    "title": "Q4 Planning Meeting",
                    "last_modified": "2025-11-10"
                }
            }

        elif tool_name == "google_drive__get_sheet":
            # Return a moderately large dataset for filtering demonstrations
            return self._generate_sample_sheet_data(arguments.get("sheet_id"))

        elif tool_name == "google_drive__list_files":
            return {
                "files": [
                    {"id": "doc_001", "name": "Q4 Planning.gdoc", "type": "document"},
                    {"id": "sheet_001", "name": "Sales Pipeline.gsheet", "type": "spreadsheet"},
                    {"id": "doc_002", "name": "Customer Feedback.gdoc", "type": "document"},
                ]
            }

        elif tool_name == "salesforce__update_record":
            return {
                "success": True,
                "record_id": arguments.get("record_id"),
                "updated_fields": list(arguments.get("data", {}).keys())
            }

        elif tool_name == "salesforce__query":
            return self._generate_sample_salesforce_data(arguments.get("query", ""))

        elif tool_name == "slack__get_messages":
            return self._generate_sample_slack_messages()

        elif tool_name == "slack__post_message":
            return {
                "success": True,
                "message_id": f"msg_{datetime.now().timestamp()}",
                "timestamp": datetime.now().isoformat()
            }

        else:
            return {
                "error": f"Unknown tool: {tool_name}",
                "available_tools": self.list_available_tools()
            }

    def list_available_tools(self, detail: Literal["name", "description", "full"] = "name") -> List[Dict[str, Any]]:
        """
        List available tools with different levels of detail.

        Context Engineering Principle: Progressive Disclosure
        - Start with minimal information (names only)
        - Load descriptions only when needed
        - Load full schemas only when about to use a tool

        This avoids loading all tool definitions upfront, which can consume
        50,000+ tokens in large organizations.

        Args:
            detail: Level of detail to return
                - "name": Just tool names (minimal tokens)
                - "description": Names + brief descriptions (moderate tokens)
                - "full": Complete schemas (maximum tokens, use sparingly)

        Returns:
            List of tools at the requested detail level
        """
        all_tools = [
            {
                "name": "google_drive__get_document",
                "description": "Retrieve a Google Drive document by ID",
                "schema": {
                    "type": "object",
                    "properties": {
                        "document_id": {"type": "string", "description": "The document ID"}
                    },
                    "required": ["document_id"]
                }
            },
            {
                "name": "google_drive__get_sheet",
                "description": "Retrieve data from a Google Sheet",
                "schema": {
                    "type": "object",
                    "properties": {
                        "sheet_id": {"type": "string", "description": "The sheet ID"},
                        "range": {"type": "string", "description": "Optional cell range"}
                    },
                    "required": ["sheet_id"]
                }
            },
            {
                "name": "google_drive__list_files",
                "description": "List files in Google Drive",
                "schema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search query"}
                    }
                }
            },
            {
                "name": "salesforce__update_record",
                "description": "Update a Salesforce record",
                "schema": {
                    "type": "object",
                    "properties": {
                        "object_type": {"type": "string", "description": "Object type (e.g., 'Lead')"},
                        "record_id": {"type": "string", "description": "Record ID"},
                        "data": {"type": "object", "description": "Fields to update"}
                    },
                    "required": ["object_type", "record_id", "data"]
                }
            },
            {
                "name": "salesforce__query",
                "description": "Query Salesforce records",
                "schema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "SOQL query"}
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "slack__get_messages",
                "description": "Retrieve messages from a Slack channel",
                "schema": {
                    "type": "object",
                    "properties": {
                        "channel_id": {"type": "string", "description": "Channel ID"}
                    },
                    "required": ["channel_id"]
                }
            },
            {
                "name": "slack__post_message",
                "description": "Post a message to Slack",
                "schema": {
                    "type": "object",
                    "properties": {
                        "channel_id": {"type": "string", "description": "Channel ID"},
                        "text": {"type": "string", "description": "Message text"}
                    },
                    "required": ["channel_id", "text"]
                }
            },
        ]

        if detail == "name":
            return [{"name": tool["name"]} for tool in all_tools]
        elif detail == "description":
            return [{"name": tool["name"], "description": tool["description"]} for tool in all_tools]
        else:  # full
            return all_tools

    def search_tools(self, query: str, detail: Literal["name", "description", "full"] = "description") -> List[Dict[str, Any]]:
        """
        Search for tools matching a query.

        Context Engineering Pattern: Just-in-time Discovery
        Instead of loading all tools, agents can search for relevant ones on-demand.

        Args:
            query: Search term (searches names and descriptions)
            detail: Level of detail to return

        Returns:
            Filtered list of matching tools
        """
        all_tools = self.list_available_tools(detail="full")
        query_lower = query.lower()

        matching = [
            tool for tool in all_tools
            if query_lower in tool["name"].lower() or query_lower in tool["description"].lower()
        ]

        if detail == "name":
            return [{"name": tool["name"]} for tool in matching]
        elif detail == "description":
            return [{"name": tool["name"], "description": tool["description"]} for tool in matching]
        else:
            return matching

    @staticmethod
    def _generate_sample_sheet_data(sheet_id: Optional[str] = None) -> Dict[str, Any]:
        """Generate sample spreadsheet data for demonstrations."""
        rows = []

        # Generate a realistic dataset with 100 rows
        customers = ["Acme Corp", "TechStart Inc", "Global Services", "Innovation Labs",
                    "Enterprise Co", "Digital Solutions", "Smart Systems", "Future Tech"]
        statuses = ["pending", "completed", "cancelled", "processing"]

        for i in range(100):
            rows.append({
                "id": f"ORD-{i+1:04d}",
                "customer": customers[i % len(customers)],
                "amount": round(500 + (i * 37.5) % 5000, 2),
                "status": statuses[i % len(statuses)],
                "date": f"2025-11-{(i % 28) + 1:02d}",
                "priority": "high" if i % 5 == 0 else "normal"
            })

        return {
            "sheet_id": sheet_id or "sample_sheet",
            "rows": rows,
            "total_rows": len(rows)
        }

    @staticmethod
    def _generate_sample_salesforce_data(query: str) -> Dict[str, Any]:
        """Generate sample Salesforce data."""
        return {
            "records": [
                {
                    "Id": "00Q5f000001abc1",
                    "Name": "John Smith",
                    "Company": "Acme Corp",
                    "Status": "Qualified",
                    "Email": "john@acme.com"
                },
                {
                    "Id": "00Q5f000001abc2",
                    "Name": "Jane Doe",
                    "Company": "TechStart Inc",
                    "Status": "New",
                    "Email": "jane@techstart.com"
                },
                {
                    "Id": "00Q5f000001abc3",
                    "Name": "Bob Johnson",
                    "Company": "Global Services",
                    "Status": "Qualified",
                    "Email": "bob@global.com"
                },
            ],
            "total_size": 3
        }

    @staticmethod
    def _generate_sample_slack_messages() -> Dict[str, Any]:
        """Generate sample Slack messages."""
        return {
            "messages": [
                {
                    "text": "Starting deployment process...",
                    "user": "deploy-bot",
                    "timestamp": "2025-11-12T10:00:00Z"
                },
                {
                    "text": "Running tests... All tests passed ✓",
                    "user": "deploy-bot",
                    "timestamp": "2025-11-12T10:02:00Z"
                },
                {
                    "text": "Deploying to production...",
                    "user": "deploy-bot",
                    "timestamp": "2025-11-12T10:03:00Z"
                },
                {
                    "text": "Deployment complete ✓",
                    "user": "deploy-bot",
                    "timestamp": "2025-11-12T10:05:00Z"
                },
            ]
        }


# Global client instance for examples
_client = None


def get_client() -> MCPClient:
    """Get or create the global MCP client instance."""
    global _client
    if _client is None:
        _client = MCPClient()
    return _client
