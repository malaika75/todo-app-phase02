"""MCP Server base configuration for the Todo AI Chatbot Phase III"""

import asyncio
from typing import Dict, Any
from pydantic import BaseModel
from src.services.task_service import TaskService
from src.database import get_session
from sqlmodel import Session


class MCPRequest(BaseModel):
    """Base model for MCP requests"""
    method: str
    params: Dict[str, Any]


class MCPServer:
    """Base MCP Server for handling tool requests"""

    def __init__(self):
        self.tools = {}
        self.session: Session = None

    def register_tool(self, name: str, handler):
        """Register a new tool with the server"""
        self.tools[name] = handler

    async def handle_request(self, request: MCPRequest) -> Dict[str, Any]:
        """Handle an incoming MCP request"""
        if request.method not in self.tools:
            return {
                "error": {
                    "code": -32601,
                    "message": f"Method {request.method} not found"
                }
            }

        try:
            # Get a database session
            with get_session() as session:
                # Call the registered tool handler in a separate thread if it's sync
                result = await asyncio.to_thread(self.tools[request.method], session, **request.params)
                return {"result": result}
        except Exception as e:
            return {
                "error": {
                    "code": -32603,
                    "message": str(e)
                }
            }


# Global MCP server instance
mcp_server = MCPServer()

# Initialize TaskService instance
task_service = TaskService()

# Register TaskService methods as tools
mcp_server.register_tool("create_task", task_service.create_task)
mcp_server.register_tool("update_task", task_service.update_task)
mcp_server.register_tool("delete_task", task_service.delete_task)
mcp_server.register_tool("get_task", task_service.get_task)
mcp_server.register_tool("get_tasks", task_service.get_tasks)
mcp_server.register_tool("search_tasks", task_service.search_tasks)
mcp_server.register_tool("get_tasks_by_status", task_service.get_tasks_by_status)
mcp_server.register_tool("get_tasks_with_filters", task_service.get_tasks_with_filters)


def run_server():
    """Function to run the MCP server"""
    print("MCP Server running...")


if __name__ == "__main__":
    run_server()
