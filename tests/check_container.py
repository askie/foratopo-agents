import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
async def run():
    server=StdioServerParameters(command="docker",args=["run","-i","--rm","--network=none","foratopo:glama-check"])
    async with stdio_client(server) as (r,w),ClientSession(r,w) as session:
        await session.initialize()
        tools = (await session.list_tools()).tools
        for tool in tools:
            assert tool.annotations.readOnlyHint == (tool.name != "show_on_map"), tool.name
            for key, field in tool.inputSchema["properties"].items():
                assert field.get("description"), (tool.name, key)
        names = {tool.name for tool in tools}
        assert names=={"list_species","get_location","find_mushroom_spots","get_mushroom_forecast","show_on_map"}, names
        result=await session.call_tool("list_species",{})
        assert result.isError and "GUIJI_APP_URL" in str(result)
        print("5 tools, unpaired request rejected")
asyncio.run(run())
