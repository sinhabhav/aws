"""MCP Server with Financial and Utility Tools

This MCP server provides tools that can be used by any MCP-compatible agent.
It demonstrates how to create reusable, shareable tools.
"""

from mcp.server.fastmcp import FastMCP

# Create MCP server with stateless HTTP (required for AgentCore)
mcp = FastMCP(host="0.0.0.0", stateless_http=True)

# ============ WEATHER TOOLS ============
@mcp.tool()
def get_weather(city: str) -> str:
    """Get the current weather for a city.
    
    Args:
        city: The name of the city
    
    Returns:
        Weather information including temperature and conditions
    """
    weather_data = {
        "new york": {"temp": "72°F", "condition": "Sunny", "humidity": "45%"},
        "london": {"temp": "58°F", "condition": "Cloudy", "humidity": "78%"},
        "tokyo": {"temp": "68°F", "condition": "Partly Cloudy", "humidity": "55%"},
        "sydney": {"temp": "75°F", "condition": "Clear", "humidity": "40%"},
        "paris": {"temp": "65°F", "condition": "Rainy", "humidity": "82%"},
    }
    city_lower = city.lower()
    if city_lower in weather_data:
        w = weather_data[city_lower]
        return f"Weather in {city}: {w['temp']}, {w['condition']}, Humidity: {w['humidity']}"
    return f"Weather data not available for {city}. Try: New York, London, Tokyo, Sydney, Paris"

# ============ CALCULATOR TOOLS ============
@mcp.tool()
def add_numbers(a: float, b: float) -> float:
    """Add two numbers together.
    
    Args:
        a: First number
        b: Second number
    
    Returns:
        Sum of the two numbers
    """
    return a + b

@mcp.tool()
def multiply_numbers(a: float, b: float) -> float:
    """Multiply two numbers together.
    
    Args:
        a: First number
        b: Second number
    
    Returns:
        Product of the two numbers
    """
    return a * b

@mcp.tool()
def calculate_percentage(value: float, percentage: float) -> float:
    """Calculate a percentage of a value.
    
    Args:
        value: The base value
        percentage: The percentage to calculate (e.g., 15 for 15%)
    
    Returns:
        The calculated percentage amount
    """
    return value * (percentage / 100)

# ============ STOCK TOOLS ============
@mcp.tool()
def get_stock_price(symbol: str) -> str:
    """Get the current stock price for a ticker symbol.
    
    Args:
        symbol: Stock ticker symbol (e.g., AAPL, GOOGL)
    
    Returns:
        Current stock price and daily change
    """
    stocks = {
        "AAPL": {"price": 178.50, "change": "+1.25%", "name": "Apple Inc."},
        "GOOGL": {"price": 141.80, "change": "-0.45%", "name": "Alphabet Inc."},
        "AMZN": {"price": 185.20, "change": "+2.10%", "name": "Amazon.com Inc."},
        "MSFT": {"price": 378.90, "change": "+0.85%", "name": "Microsoft Corp."},
        "NVDA": {"price": 875.30, "change": "+3.45%", "name": "NVIDIA Corp."},
    }
    symbol_upper = symbol.upper()
    if symbol_upper in stocks:
        s = stocks[symbol_upper]
        return f"{s['name']} ({symbol_upper}): ${s['price']} ({s['change']})"
    return f"Stock data not available for {symbol}. Try: AAPL, GOOGL, AMZN, MSFT, NVDA"

@mcp.tool()
def get_portfolio_value(holdings: str) -> str:
    """Calculate the total value of a stock portfolio.
    
    Args:
        holdings: JSON string of holdings like '{"AAPL": 10, "GOOGL": 5}'
    
    Returns:
        Total portfolio value and breakdown
    """
    import json
    stocks = {
        "AAPL": 178.50, "GOOGL": 141.80, "AMZN": 185.20,
        "MSFT": 378.90, "NVDA": 875.30
    }
    try:
        portfolio = json.loads(holdings)
        total = 0
        breakdown = []
        for symbol, shares in portfolio.items():
            if symbol.upper() in stocks:
                value = stocks[symbol.upper()] * shares
                total += value
                breakdown.append(f"{symbol.upper()}: {shares} shares = ${value:.2f}")
        return f"Portfolio Value: ${total:.2f}\n" + "\n".join(breakdown)
    except:
        return "Invalid holdings format. Use JSON like: {\"AAPL\": 10, \"GOOGL\": 5}"

# ============ UTILITY TOOLS ============
@mcp.tool()
def greet_user(name: str) -> str:
    """Greet a user by name.
    
    Args:
        name: The user's name
    
    Returns:
        A friendly greeting
    """
    return f"Hello, {name}! Welcome to the AgentCore Workshop. How can I help you today?"

if __name__ == "__main__":
    print("🚀 Starting MCP Server on port 8000...")
    print("📋 Available tools: get_weather, add_numbers, multiply_numbers,")
    print("   calculate_percentage, get_stock_price, get_portfolio_value, greet_user")
    mcp.run(transport="streamable-http")
