import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import json

# async def run_client():
#     # Define how to launch the server
#     # 'python' is the executable, 'mcp_server.py' is the argument
#     server_params = StdioServerParameters(
#         command="python", 
#         args=["mcp_server.py"],
#         env=None # You can pass environment variables here if needed
#     )

#     # 2. Connect to the server via a pipe
#     async with stdio_client(server_params) as (read, write):
#         async with ClientSession(read, write) as session:
#             # 3. Initialize the connection
#             await session.initialize()

#             # 4. Call your tools
#             print("--- Calling get_user_profile ---")
#             profile = await session.call_tool("get_user_profile", arguments={"user_id": 123})
#             print(profile.content)

#             print("\n--- Calling compute_risk_metrics ---")
#             metrics = await session.call_tool("compute_risk_metrics", arguments={"user_id": 123})
#             print(metrics.content)

# if __name__ == "__main__":
#     asyncio.run(run_client())

async def call_mcp(tool_name: str, arguments: dict):
    server_params = StdioServerParameters(
        command="python",
        args = ["mcp_server.py"]
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments = arguments)
            raw_text = result.content[0].text
            return json.loads(raw_text)