from mcp.server import MCPServer

from src.mcp_server.patient_tools import register_patient_tools
from src.mcp_server.doctor_tools import register_doctor_tools
from src.mcp_server.appointment_tools import register_appointment_tools
from src.mcp_server.audit_tools import register_audit_tools

# Initialize MCP Server
mcp = MCPServer(
    "HealthOps AI",
    version="1.0.0",
    instructions="Healthcare Operations Assistant MCP Server"
)


# Register Health Check Tool
@mcp.tool()
def health_check() -> str:
    """
    Check whether the HealthOps AI MCP server is running.
    """

    return "HealthOps AI MCP Server is running successfully!"


# Register Patient Tools
register_patient_tools(mcp)
# Register doctor Tools
register_doctor_tools(mcp)
register_appointment_tools(mcp)
register_audit_tools(mcp)


# Start MCP Server
if __name__ == "__main__":
    mcp.run(transport="stdio")