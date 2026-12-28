# Foratopo · Mushroom foraging with your AI agent

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-askie-foratopo-agents-062f342d/badge.svg)](https://www.tensorblock.co/mcp/servers/github-askie-foratopo-agents-062f342d)

**“Which day this weekend looks better for porcini? Show me the most promising forest patch within 40 km.”**

[Foratopo](https://foratopo.com/) brings 3D terrain, forest habitats and up to 15 days of mushroom fruiting forecasts together on one map. This skill lets a local agent compare patches after rain, explain the timing and open the selected spot on your phone. Check local access and harvesting rules. Forecasts cannot identify mushrooms or determine edibility.

## Install the skill

```sh
npx skills add askie/foratopo-agents --skill foratopo
```

The skill requires Python 3 and uses only the standard library. Restart your agent after pairing.
## Pair your phone

Use a compatible [Foratopo](https://foratopo.com/) iOS or Android build with Agent control in Settings. Keep the app open on the map. Connect the computer and phone over a trusted private LAN or Tailscale. Enable Agent control and use one address shown on the phone. The local API uses HTTP. Never expose the port to the internet.

Run in Bash, then launch the agent from this same shell. Replace the example address with the phone address. Paste only the token at the hidden prompt.

```bash
export GUIJI_APP_URL=http://192.168.1.20:8765
read -r -s -p 'Phone token: ' GUIJI_APP_TOKEN
echo
export GUIJI_APP_TOKEN
```

Keep the token out of chat, logs and configuration files. Your agent may share coordinates and query results with its model provider. Pair only with a trusted agent. Disable control when finished and run `unset GUIJI_APP_TOKEN GUIJI_APP_URL`. Pair again after restarting the app or resetting the token.

## Gemini CLI and Cursor

Both integrations include the foraging skill and the local MCP server. Install Git and [uv](https://docs.astral.sh/uv/) for the server. Start the client from your paired shell. If the client filters environment variables, allow only the two Foratopo variables for this server. Never put pairing credentials into the repository.

For Gemini CLI, install from the main branch and verify the extension.

```sh
gemini extensions install https://github.com/askie/foratopo-agents --ref main
gemini extensions list
```

For Cursor, copy a clean checkout of this repository to a new directory at `~/.cursor/plugins/local/foratopo` and restart Cursor. If you only need the skill, run `npx skills add askie/foratopo-agents --skill foratopo -a cursor` instead.

## Claude Code

```text
/plugin marketplace add askie/foratopo-agents
/plugin install foratopo@foratopo-agents
```

## Local MCP server

[View Foratopo on Glama](https://glama.ai/mcp/servers/askie/foratopo-agents) for directory details and quality checks as they become available. Live forecasts and map actions require a local connection to your own paired phone. Keep phone credentials out of hosted inspectors.

With uv installed and the pairing variables inherited by your MCP client, set command to `uvx` and arguments to the following array.

```json
["--from", "git+https://github.com/askie/foratopo-agents.git@v1.0.2", "foratopo-mcp"]
```

Look up species, rank nearby public-land candidates, compare daily forecasts and show a patch on the phone. The server runs locally over stdio. Results depend on region, app version, account access and forecast availability.

## 中文

用 Foratopo 比较附近林块的出菇预报，选好日期，在手机三维地图上查看推荐地点。比如「这周末哪天适合找牛肝菌？帮我把推荐的林块显示在地图上。」请先阅读[中文配对说明](skills/foratopo/README.md)。出发前请核实土地准入与采集规定，预报无法鉴定蘑菇或判断能否食用。

[Foratopo](https://foratopo.com/) · [3D map](https://map.foratopo.com/) · agents@foratopo.com

## Inspect the MCP container

Build with `docker build -t foratopo:glama-check .`. With the Python MCP SDK installed, run `python tests/check_container.py` to check discovery of all five tools and rejection of an unpaired request. The test runs the server without network access. No phone or credentials are needed. Use the paired local client for live forecasts.
