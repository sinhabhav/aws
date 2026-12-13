jupyter_file : A local set up of tools, use of LLM model Bedrock Claude. Strands Agent interacts with the tools and LLM to give the response.

Limitation: Tools are local, cannot be shared with other agents. Tools would need to be independent, so that it can be updated and should be able to scale.

Solution : Use MCP (Model Context Protocol)

MCP Server: A server that exposes tools via the MCP protocol
FastMCP: A Python library for creating MCP servers easily
Streamable HTTP: The transport protocol used by AgentCore

Deployment : Use Agentcore Runtime

Steps to test the MCP server locally, you would:

Terminal 1: Start the server
python mcp_tools_server.py
Terminal 2: Connect with a client

MCPClient: Connects to an MCP server
list_tools_sync(): Gets available tools from the server
Tool Discovery: Agent automatically discovers and uses MCP tools

AgentCore Runtime is a fully managed, serverless platform that:

Hosts your agents and MCP servers
Scales automatically based on demand
Secures with authentication and authorization
Monitors with built-in observability

To deploy
Prepare agent code for runtime
Configure deployment
Launch to AgentCore
Invoke the deployed agent

Note: The files are Jupyter notebook files in format ".ipynb",
for ease of viewing purpose, here on got account,
I have changed the extension to ".py".
The main starting file is "jupyter_file.ipynb", in the jupyter notebook,
in the same notebook, I had the other mcp and strands files.

