#%%writefile runtime_agent.py
"""Strands Agent prepared for AgentCore Runtime deployment.

This file adds the necessary AgentCore Runtime wrapper to our agent.
Key additions:
1. Import BedrockAgentCoreApp
2. Initialize the app
3. Decorate entrypoint with @app.entrypoint
4. Call app.run() at the end
"""

from strands import Agent, tool
from strands.models import BedrockModel
from bedrock_agentcore.runtime import BedrockAgentCoreApp  # LINE 1: Import

# LINE 2: Initialize the AgentCore Runtime App
app = BedrockAgentCoreApp()

# Define tools (same as before)
@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    weather_data = {
        "new york": {"temp": "72°F", "condition": "Sunny"},
        "london": {"temp": "58°F", "condition": "Cloudy"},
        "tokyo": {"temp": "68°F", "condition": "Partly Cloudy"},
    }
    city_lower = city.lower()
    if city_lower in weather_data:
        w = weather_data[city_lower]
        return f"Weather in {city}: {w['temp']}, {w['condition']}"
    return f"Weather data not available for {city}"

@tool
def calculate(a: float, b: float, operation: str) -> str:
    """Perform a calculation.
    
    Args:
        a: First number
        b: Second number
        operation: One of 'add', 'subtract', 'multiply', 'divide'
    """
    ops = {
        'add': a + b,
        'subtract': a - b,
        'multiply': a * b,
        'divide': a / b if b != 0 else 'Error: Division by zero'
    }
    result = ops.get(operation.lower(), 'Unknown operation')
    return f"{a} {operation} {b} = {result}"

@tool
def get_stock_price(symbol: str) -> str:
    """Get stock price for a ticker symbol."""
    stocks = {
        "AAPL": 178.50, "GOOGL": 141.80, "AMZN": 185.20,
        "MSFT": 378.90, "NVDA": 875.30
    }
    symbol_upper = symbol.upper()
    if symbol_upper in stocks:
        return f"{symbol_upper}: ${stocks[symbol_upper]}"
    return f"Stock not found: {symbol}"

# Create model and agent
model = BedrockModel(model_id="us.anthropic.claude-sonnet-4-6")

agent = Agent(
    model=model,
    tools=[get_weather, calculate, get_stock_price],
    system_prompt="You are a helpful assistant with weather, calculator, and stock tools."
)

# LINE 3: Decorate the entrypoint function
@app.entrypoint
def invoke(payload, context=None):
    """AgentCore Runtime entrypoint.
    
    Args:
        payload: Dict with 'prompt' key containing user input
        context: Runtime context (headers, session info, etc.)
    
    Returns:
        Agent response as string
    """
    user_input = payload.get("prompt", "")
    print(f"Received prompt: {user_input}")
    
    response = agent(user_input)
    return response.message['content'][0]['text']

# LINE 4: Let AgentCore Runtime control execution
if __name__ == "__main__":
    app.run()
