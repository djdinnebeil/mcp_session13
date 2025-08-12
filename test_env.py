# test_env.py
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from tavily import TavilyClient
import os, sys, logging
from dice_roller import DiceRoller
from name_selector import NameSelector
from weatherapi import WeatherClient

mcp = FastMCP("mcp-server")
client = TavilyClient(os.getenv("TAVILY_API_KEY"))
weather = WeatherClient()

@mcp.tool()
def web_search(query: str) -> str:
    """Search the web for information about the given query"""
    search_results = client.get_search_context(query=query)
    return search_results

@mcp.tool()
def roll_dice(notation: str, num_rolls: int = 1) -> str:
    """Roll the dice with the given notation"""
    roller = DiceRoller(notation, num_rolls)
    return str(roller)

@mcp.tool()
def select_name(number: int) -> str:
    """Selects a name from a list based on the value of a number"""
    name_selector = NameSelector()
    name, number = name_selector.get_name_by_number(number)
    return f"Selected name at number {number}: {name}"

@mcp.tool()
def get_current_weather(location: str) -> str:
    """Retrieves the current weather for a given city or zip code"""
    weather_data = weather.get_current_weather(location)
    return weather_data

if __name__ == "__main__":
    print("MCP server started")
    mcp.run(transport="stdio")