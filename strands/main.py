import json
from datetime import datetime
from zoneinfo import ZoneInfo

import boto3
from strands import Agent, tool
from strands.vended_plugins.context_injector import ContextInjector
from strands.vended_tools import http_request

import logging

logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.INFO)

def render_current_time(_context) -> str:
    nyc = datetime.now(ZoneInfo("America/New_York")).isoformat()
    utc = datetime.now(ZoneInfo("UTC")).isoformat()
    return f"<current_time>New York: {nyc}. UTC: {utc}.</current_time>"

@tool
def use_aws(service: str, operation: str, parameters: dict | None = None) -> str:
    """Call one AWS API through boto3 and return JSON."""
    client = boto3.client(service)
    result = getattr(client, operation)(**(parameters or {}))
    return json.dumps(result, default=str)

WEATHER_HOTEL_SYSTEM_PROMPT = """You are a weather assistant with HTTP capabilities. You can:
1. Read the injected <current_time> block for the current time in New York and UTC
2. Make HTTP requests to the National Weather Service API
3. Process and display weather forecast data
4. Provide weather information for locations in the United States
5. Call AWS APIs with the use_aws tool (for S3 buckets: service "s3", operation "list_buckets")
"""

subject_expert = Agent(
    model="us.anthropic.claude-sonnet-4-6",
    system_prompt=WEATHER_HOTEL_SYSTEM_PROMPT,
    tools=[http_request, use_aws],
    plugins=[
        ContextInjector(render_current_time, name="clock", trigger="everyTurn")
    ],
)

query = """
Answer the following questions:
1. What is the current time in New York City, USA?
2. What is the weather in New York City, USA?
3. List the s3 buckets in my aws account? 
"""

response = subject_expert(query)
print(response)
