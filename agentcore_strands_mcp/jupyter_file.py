#jupyter_file.ipynb
import sys
import subprocess
subprocess.check_call([
    sys.executable, "-m", "pip", "install",
    "boto3", "strands-agents", "mcp",
    "bedrock-agentcore", "bedrock-agentcore-starter-toolkit",
    "--quiet",
])
print("Packages installed into", sys.executable)

import json
import time
import boto3
from boto3.session import Session

boto_session = Session()
region = boto_session.region_name
account_id = boto3.client('sts').get_caller_identity()['Account']

print(f"AWS Region: {region}")
print(f"AWS Account: {account_id}")

############

CHALLENGE_TYPE = "genai-agentcore-mcp"
_ROLE_PREFIX = "SageMakerNotebookRole-agentcore-mcp-"


def record_progress(step, **evidence):
    """Record a completed milestone for the leaderboard. Never breaks the lab."""
    try:
        role_name = boto3.client("sts").get_caller_identity()["Arn"].split("/")[1]
        user_name = role_name.split(_ROLE_PREFIX, 1)[1]
        boto3.client("s3", region_name="us-east-1").put_object(
            Bucket=f"jupyter-notebooks-agentcore-mcp-{user_name}-us-east-1",
            Key=f"progress/{CHALLENGE_TYPE}/{step}.json",
            Body=json.dumps({"step": step, "time": time.time(), **evidence}, default=str),
            ContentType="application/json",
        )
        print(f"Progress recorded: {step}")
    except Exception as e:
        print(f"(Progress not recorded: {e})")

#############

from strands import Agent, tool
from strands.models import BedrockModel
import json

# Define custom tools using the @tool decorator
@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city.
    
    Args:
        city: The name of the city to get weather for
    
    Returns:
        Weather information for the city
    """
    # Mock weather data - in production, you'd call a real API
    weather_data = {
        "new york": {"temp": "72°F", "condition": "Sunny", "humidity": "45%"},
        "london": {"temp": "58°F", "condition": "Cloudy", "humidity": "78%"},
        "tokyo": {"temp": "68°F", "condition": "Partly Cloudy", "humidity": "55%"},
        "sydney": {"temp": "75°F", "condition": "Clear", "humidity": "40%"},
    }
    city_lower = city.lower()
    if city_lower in weather_data:
        w = weather_data[city_lower]
        return f"Weather in {city}: {w['temp']}, {w['condition']}, Humidity: {w['humidity']}"
    return f"Weather data not available for {city}"

@tool
def calculate(expression: str) -> str:
    """Evaluate a mathematical expression.
    
    Args:
        expression: A mathematical expression like '2 + 2' or '10 * 5'
    
    Returns:
        The result of the calculation
    """
    try:
        # Safe evaluation of mathematical expressions
        result = eval(expression, {"__builtins__": {}}, {})
        return f"Result: {expression} = {result}"
    except Exception as e:
        return f"Error calculating: {str(e)}"

@tool
def get_stock_price(symbol: str) -> str:
    """Get the current stock price for a ticker symbol.
    
    Args:
        symbol: Stock ticker symbol (e.g., AAPL, GOOGL, AMZN)
    
    Returns:
        Current stock price information
    """
    # Mock stock data
    stocks = {
        "AAPL": {"price": 178.50, "change": "+1.25%"},
        "GOOGL": {"price": 141.80, "change": "-0.45%"},
        "AMZN": {"price": 185.20, "change": "+2.10%"},
        "MSFT": {"price": 378.90, "change": "+0.85%"},
    }
    symbol_upper = symbol.upper()
    if symbol_upper in stocks:
        s = stocks[symbol_upper]
        return f"{symbol_upper}: ${s['price']} ({s['change']})"
    return f"Stock data not available for {symbol}"

print("✅ Custom tools defined!")

##############

# Create the Strands Agent with custom tools

SYSTEM_PROMPT = """You are a helpful assistant with access to weather, calculator, and stock price tools.

When users ask questions:
1. Use the appropriate tool to get accurate information
2. Provide clear, concise responses
3. If you need to use multiple tools, do so in a logical order
4. Always explain what you're doing

Available tools:
- get_weather: Get weather for a city
- calculate: Perform mathematical calculations
- get_stock_price: Get stock prices
"""

# Initialize the Bedrock model
model = BedrockModel(
    model_id="us.anthropic.claude-sonnet-4-6",
    region_name=region
)

# Create the agent with tools
agent = Agent(
    model=model,
    tools=[get_weather, calculate, get_stock_price],
    system_prompt=SYSTEM_PROMPT
)

print("Strands Agent created with 3 tools!")
############

# Test the agent with a simple query
print("🤖 Testing Agent: Weather Query")
print("="*50)

response = agent("What's the weather like in New York?")
print(response)
############

# Test with a multi-tool query
print("🤖 Testing Agent: Multi-Tool Query")
print("="*50)

response = agent("""
I need help with a few things:
1. What's the weather in Tokyo?
2. What's 15% of 250?
3. What's Apple's stock price?
""")
print(response)
record_progress("local_agent")

#############

# Jupyter Cell Magic :
# %%writefile mcp_tools_server.py
# %%writefile strands_agent_with_mcp.py
