"""Strands Agent that connects to an MCP Server for tools.

This demonstrates how to decouple tools from agents using MCP.
"""

from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient
from mcp.client.streamable_http import streamablehttp_client
import argparse
import json

# System prompt for the agent
SYSTEM_PROMPT = """You are a helpful financial and utility assistant.

You have access to tools for:
- Weather information
- Mathematical calculations
- Stock prices and portfolio valuation
- User greetings

Always use the appropriate tool to answer questions accurately.
Explain your reasoning and provide clear, helpful responses.
"""

def create_agent_with_mcp(mcp_url: str, headers: dict = None):
    """Create a Strands agent connected to an MCP server."""
    
    # Initialize the Bedrock model
    model = BedrockModel(
        model_id="us.anthropic.claude-sonnet-4-6"
    )
    
    # Create MCP client
    mcp_client = MCPClient(lambda: streamablehttp_client(
        url=mcp_url,
        headers=headers or {}
    ))
    
    return model, mcp_client

def invoke_agent(prompt: str, mcp_url: str = "http://localhost:8000/mcp", headers: dict = None):
    """Invoke the agent with a prompt."""
    
    model, mcp_client = create_agent_with_mcp(mcp_url, headers)
    
    # Use context manager to connect to MCP server
    with mcp_client:
        # Get tools from MCP server
        tools = mcp_client.list_tools_sync()
        print(f"📋 Discovered {len(tools)} tools from MCP server")
        
        # Create agent with MCP tools
        agent = Agent(
            model=model,
            tools=tools,
            system_prompt=SYSTEM_PROMPT
        )
        
        # Invoke agent
        response = agent(prompt)
        return response.message['content'][0]['text']

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", type=str, required=True)
    parser.add_argument("--mcp-url", type=str, default="http://localhost:8000/mcp")
    args = parser.parse_args()
    
    result = invoke_agent(args.prompt, args.mcp_url)
    print(result)
