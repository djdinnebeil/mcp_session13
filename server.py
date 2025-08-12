# server.py
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from tavily import TavilyClient
import os, sys, logging
from dice_roller import DiceRoller
from name_selector import NameSelector
from weatherapi import WeatherClient

load_dotenv()

import logging, os
from logging.handlers import RotatingFileHandler

logger = logging.getLogger("mcp-server")
logger.setLevel(logging.INFO)
logger.propagate = False

# Avoid re-adding handlers if the module reloads
if not logger.handlers:
    os.makedirs("logs", exist_ok=True)
    file_handler = RotatingFileHandler(
        "logs/mcp_server.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(logging.Formatter("[MCP] %(asctime)s %(message)s"))
    logger.addHandler(file_handler)

# Silence FastMCP/http noise so you don't see duplicates from the library
logging.getLogger("mcp").setLevel(logging.WARNING)
logging.getLogger("mcp.server").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)

mcp = FastMCP("mcp-server")
client = TavilyClient(os.getenv("TAVILY_API_KEY"))
weather = WeatherClient()

@mcp.tool()
def web_search(query: str) -> str:
    """Search the web for information about the given query"""
    logger.info(f"Tool called: web_search(query={query!r})")
    search_results = client.get_search_context(query=query)
    return search_results

@mcp.tool()
def roll_dice(notation: str, num_rolls: int = 1) -> str:
    """Roll the dice with the given notation"""
    logger.info(f"Tool called: roll_dice(notation={notation!r}, num_rolls={num_rolls})")
    roller = DiceRoller(notation, num_rolls)
    return str(roller)

@mcp.tool()
def select_name(number: int) -> str:
    """Selects a name from a list based on the value of a number"""
    logger.info(f"Tool called: select_name(number={number})")
    name_selector = NameSelector()
    name, number = name_selector.get_name_by_number(number)
    return f"Selected name at number {number}: {name}"

@mcp.tool()
def get_current_weather(location: str) -> str:
    """Retrieves the current weather for a given city or zip code"""
    logger.info(f"Tool called: get_current_weather(location={location!r})")
    weather_data = weather.get_current_weather(location)
    logger.info(f"Weather data: {weather_data}")
    return weather_data

if __name__ == "__main__":
    logger.info("MCP server started")
    mcp.run(transport="stdio")