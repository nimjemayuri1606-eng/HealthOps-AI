import asyncio
import sys

from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters


async def display_result(result):
    """Display MCP tool response and report execution errors."""

    for content in result.content:
        if hasattr(content, "text"):
            print(content.text)

    if result.is_error:
        print("MCP tool execution returned an error.")


async def main():

    # Configure MCP server
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "src.mcp_server.server"]
    )

    print("Connecting to HealthOps AI MCP Server...")

    try:

        # Establish STDIO connection
        async with stdio_client(server_params) as (
            read_stream,
            write_stream
        ):

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                # Initialize MCP session
                await session.initialize()

                print("\nConnected to HealthOps AI MCP Server!")

                # Discover available MCP tools
                response = await session.list_tools()

                print("\n========== AVAILABLE MCP TOOLS ==========")

                for index, tool in enumerate(response.tools, start=1):
                    print(f"{index}. {tool.name}")
                    print(f"   Description: {tool.description}")

                print(f"\nTotal tools discovered: {len(response.tools)}")

                # 1. Health check
                print("\n========== HEALTH CHECK ==========")

                result = await session.call_tool(
                    "health_check",
                    arguments={}
                )

                await display_result(result)

                # 2. Doctor database test
                print("\n========== DOCTOR DATABASE TEST ==========")

                doctor_result = await session.call_tool(
                    "get_all_doctors",
                    arguments={}
                )

                await display_result(doctor_result)

                # 3. Appointment retrieval test
                print("\n========== APPOINTMENT DATABASE TEST ==========")

                appointment_result = await session.call_tool(
                    "get_appointment",
                    arguments={"appointment_id": 7}
                )

                await display_result(appointment_result)

                # 4. Patient appointment history
                print("\n========== PATIENT APPOINTMENT HISTORY TEST ==========")

                history_result = await session.call_tool(
                    "get_patient_appointments",
                    arguments={"patient_id": 1}
                )

                await display_result(history_result)

                # 5. Audit log database test
                print("\n========== AUDIT LOG DATABASE TEST ==========")

                audit_result = await session.call_tool(
                    "get_all_audit_logs",
                    arguments={}
                )

                await display_result(audit_result)

                print("\n========== MCP CLIENT EXECUTION COMPLETED ==========")

    except Exception as exc:

        print("\nMCP Client Error:", str(exc))
        raise


if __name__ == "__main__":
    asyncio.run(main())