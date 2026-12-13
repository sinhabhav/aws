jupyter_file : A local set up of tools, use of LLM model Bedrock Claude. Strands Agent interacts with the tools and LLM to give the response.

Use @tool decorator for local tools

### Initialize the Bedrock model
    model = BedrockModel(
        model_id="us.anthropic.claude-sonnet-4-6",
        region_name=region
    )

### Create the agent with tools
    agent = Agent(
        model=model,
        tools=[get_weather, calculate, get_stock_price],
        system_prompt=SYSTEM_PROMPT
    )

Limitation: Tools are local, cannot be shared with other agents. Tools would need to be independent, so that it can be updated and should be able to scale.

Solution : Use ** MCP (Model Context Protocol) **

MCP Server: A server that exposes tools via the MCP protocol
FastMCP: A Python library for creating MCP servers easily
Streamable HTTP: The transport protocol used by AgentCore

Deployment : Use Agentcore Runtime


Steps to test the MCP server locally, you would:

Terminal 1: Start the server
python mcp_tools_server.py
Terminal 2: Connect with a client

mcp_tools_server.py & strands_agent_with_mcp.py

MCPClient: Connects to an MCP server
list_tools_sync(): Gets available tools from the server
Tool Discovery: Agent automatically discovers and uses MCP tools

Use @mcp.tool() decorator for setting up mcp tools

### Initialize the Bedrock model
    model = BedrockModel(
        model_id="us.anthropic.claude-sonnet-4-6"
    )
    
    # Create MCP client
    mcp_client = MCPClient(lambda: streamablehttp_client(
        url=mcp_url,
        headers=headers or {}
    ))

 ### Create agent with MCP tools
        agent = Agent(
            model=model,
            tools=tools,
            system_prompt=SYSTEM_PROMPT
        )

AgentCore Runtime is a fully managed, serverless platform that:

- Hosts agents and MCP servers
- Scales automatically based on demand
- Secures with authentication and authorization
- Monitors with built-in observability

runtime_agent.py

To deploy
Prepare agent code for runtime
Configure deployment
Launch to AgentCore
Invoke the deployed agent

### 🔑 Key changes for AgentCore Runtime:
   1. Import BedrockAgentCoreApp
   2. Initialize the AgentCore Runtime App
      
        app = BedrockAgentCoreApp()

   4. Decorate entrypoint: @app.entrypoint
   5. Run: app.run()

📦 AgentCore Runtime automatically:
   - Creates HTTP server on port 8080
   - Implements /invocations endpoint
   - Implements /ping health check
   - Handles errors and logging

🚀 Launching agent to AgentCore Runtime will:
   1. Build a Docker container
   2. Push to Amazon ECR
   3. Create AgentCore Runtime endpoint

agentcore_runtime.py will create an agent_name = "workshop_strands_agent" on AWS Bedrock AgentcoreCore Runtime

    invoke_response = agentcore_runtime.invoke({
        "prompt": "as your question?"
    })

Resources:
- https://strandsagents.com/
- https://docs.aws.amazon.com/bedrock-agentcore/
- https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro


Note: The files are Jupyter notebook file in format ".ipynb",
for ease of viewing purpose,
I have changed the extension to ".py".
The main starting file is "jupyter_file.ipynb", in the jupyter notebook.

