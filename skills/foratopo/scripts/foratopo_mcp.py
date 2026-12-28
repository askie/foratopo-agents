"""Local Foratopo MCP adapter. Never accept a URL or credential from a tool call."""
import os
from typing import Annotated
from pydantic import Field
from mcp.types import ToolAnnotations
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


@app.tool(annotations=ToolAnnotations(readOnlyHint=True))
def list_species() -> dict:
    """Look up the local mushroom species IDs and names on the paired phone."""
    return query("species.list")


@app.tool(annotations=ToolAnnotations(readOnlyHint=True))
def get_location() -> dict:
    """Read phone coordinates only for an authorized nearby search. Check accuracy and timestamp."""
    return query("location.get")


SpeciesId = Annotated[str, Field(description="Stable mushroom species ID from list_species, not its display name.")]
LocalDate = Annotated[str, Field(description="Local forecast date in YYYY-MM-DD format within the available forecast window.")]
CenterLng = Annotated[float, Field(description="Original search center longitude in decimal degrees, east positive.", ge=-180, le=180)]
CenterLat = Annotated[float, Field(description="Original search center latitude in decimal degrees, north positive.", ge=-90, le=90)]


@app.tool(annotations=ToolAnnotations(readOnlyHint=True))
def find_mushroom_spots(
    species: SpeciesId, date: LocalDate, lng: CenterLng, lat: CenterLat,
    radius_km: Annotated[float, Field(description="Search radius in kilometers within the account limit.", gt=0)] = 100,
    count: Annotated[int, Field(description="Maximum number of ranked patches to return.", ge=1)] = 5,
) -> dict:
    """Search public-land forest patches through the paired phone for one species and day.
    Read result.items for ranked candidates and result.stale for freshness. An empty list
    does not rule out private land. Verify entry and harvesting rights separately.
    """
    return query("intel.topPatches", species=species, date=date, lng=lng, lat=lat,
                 radiusKm=radius_km, count=count, publicOnly=True)


@app.tool(annotations=ToolAnnotations(readOnlyHint=True))
def get_mushroom_forecast(
    patch_ids: Annotated[list[str], Field(description="Array of forest patch ID strings from find_mushroom_spots.")],
    lng: CenterLng, lat: CenterLat,
) -> dict:
    """Compare daily mushroom fruiting forecasts without changing the paired phone's map.
    Reuse the center from find_mushroom_spots, not a patch's coordinates. Align each
    result.items[patch_id] series with result.days. Results can be partial. Never infer
    scores from nulls, no_forecast or result.locked_items. If all IDs have retired,
    the phone returns 404. Run a new search to obtain current IDs.
    """
    return query("intel.patches", patchIds=patch_ids, lng=lng, lat=lat)


@app.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False))
def show_on_map(
    patch_id: Annotated[str, Field(description="Selected forest patch ID from find_mushroom_spots.")],
    lng: Annotated[float, Field(description="Selected patch longitude in decimal degrees, not the search center.", ge=-180, le=180)],
    lat: Annotated[float, Field(description="Selected patch latitude in decimal degrees, not the search center.", ge=-90, le=90)],
    date: LocalDate, species: SpeciesId,
) -> dict:
    """Move the paired phone's foreground map to the selected patch and open its details.
    Check settled and detail against the requested patch, date and species before
    reporting success. Never retry automatically.
    """
    return query("map.focusPatch", patchId=patch_id, lng=lng, lat=lat, date=date, species=species)


def main():
    app.run(transport="stdio")


if __name__ == "__main__":
    main()
