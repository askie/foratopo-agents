"""Local Foratopo MCP adapter. Never accept a URL or credential from a tool call."""
import os
from mcp.server.fastmcp import FastMCP
from guiji_app import command, ApiError

app = FastMCP("Foratopo", instructions="Only use a paired phone. Verify land access. Forecasts cannot identify mushrooms or establish edibility.")


def query(action, **params):
    try:
        response = command(os.environ["GUIJI_APP_URL"], os.environ["GUIJI_APP_TOKEN"], action, params)
    except KeyError:
        raise ValueError("Pair Foratopo and set GUIJI_APP_URL and GUIJI_APP_TOKEN locally.") from None
    except ApiError as exc:
        raise ValueError(f"Phone rejected {action} (HTTP {exc.status}). Check pairing, permissions and inputs.") from None
    if action == "map.focusPatch":
        return {"settled": response.get("settled"), "detail": response["state"].get("patchDetail")}
    return {"result": response["result"]}


@app.tool()
def list_species() -> dict:
    """Look up the local mushroom species IDs and names on the paired phone."""
    return query("species.list")


@app.tool()
def get_location() -> dict:
    """Read phone coordinates only for an authorized nearby search. Check accuracy and timestamp."""
    return query("location.get")


@app.tool()
def find_mushroom_spots(species: str, date: str, lng: float, lat: float,
                        radius_km: float = 100, count: int = 5) -> dict:
    """Rank public-land candidates using a species ID and local YYYY-MM-DD. Verify access separately."""
    return query("intel.topPatches", species=species, date=date, lng=lng, lat=lat,
                 radiusKm=radius_km, count=count, publicOnly=True)


@app.tool()
def get_mushroom_forecast(patch_ids: list[str], lng: float, lat: float) -> dict:
    """Compare days for candidate IDs using the original search center. Respect missing and locked data."""
    return query("intel.patches", patchIds=patch_ids, lng=lng, lat=lat)


@app.tool()
def show_on_map(patch_id: str, lng: float, lat: float, date: str, species: str) -> dict:
    """Show the chosen patch on the user's phone using patch coordinates and species ID. Never retry automatically."""
    return query("map.focusPatch", patchId=patch_id, lng=lng, lat=lat, date=date, species=species)


def main():
    app.run(transport="stdio")


if __name__ == "__main__":
    main()
