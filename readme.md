# MCP Server + LangGraph Demos

This repo shows an **MCP server** with multiple tools and two ways to connect it to a **LangGraph** agent.

## Tools (in `server.py`)
- `web_search` (Tavily)
- `roll_dice`
- `select_name`
- `get_current_weather` (WeatherAPI)

> A minimal, weather-only server is also provided as `weather_server.py`.

## Two agent styles
| Script | Style | Why use it |
|---|---|---|
| `prebuilt_react_demo.py` | Prebuilt ReAct | Fastest to ship; minimal code (`create_react_agent`) |
| `explicit_stategraph_demo.py` | Manual StateGraph | Full control (nodes, edges, conditions) |

## Requirements
- Python 3.13+
- `TAVILY_API_KEY` (Tavily)
- `WEATHERAPI_API_KEY` (WeatherAPI)

## Quickstart
```bash
uv sync
```

Create `.env`:
```env
TAVILY_API_KEY=your_tavily_key
WEATHERAPI_API_KEY=your_weatherapi_key
```

### Run the multi-tool MCP server (optional)
Agents can auto-start the server via stdio. To run it yourself:
```bash
uv run server.py
```

### Run a LangGraph demo
```bash
python prebuilt_react_demo.py
# or
python explicit_stategraph_demo.py
```

Try:
> What’s the weather in 07054?

## Customizing
- New tools can be added by defining @mcp.tool() functions in server.py.
