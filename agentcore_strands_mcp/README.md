jupyter_file : A local set up of tools, use of LLM model Bedrock Claude. Strands Agent interacts with the tools and LLM to give the response.

Limitation: Tools are local, cannot be shared with other agents. Tools would need to be independent, so that it can be updated and should be able to scale.

Solution : Use MCP (Model Context Protocol)

MCP Server: A server that exposes tools via the MCP protocol
FastMCP: A Python library for creating MCP servers easily
Streamable HTTP: The transport protocol used by AgentCore

Deployment : Use Agentcore Runtime
