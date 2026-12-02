"""The colour of the leaf in the browser tab, read and changed through the API (#617)."""

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel

from npec_rig import settings
from npec_rig.routes.shared import rig_tab_colour

router = APIRouter()


@router.get("/api/tab-colour")
def get_tab_colour() -> dict:
    return {"colour": settings.tab_colour()}


class TabColour(BaseModel):
    colour: str


@router.put("/api/tab-colour")
def put_tab_colour(body: TabColour) -> dict:
    try:
        return {"colour": settings.set_tab_colour(body.colour)}
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


# The leaf of the old static favicon (#197): a blade, a stalk and a midrib, so it reads at 16 px.
# The midrib is white on the light tab's leaf and near black on the dark tab's.
LEAF_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <style>
    .leaf {{ fill: {light}; stroke: {light}; }}
    .rib {{ stroke: #ffffff; }}
    @media (prefers-color-scheme: dark) {{
      .leaf {{ fill: {dark}; stroke: {dark}; }}
      .rib {{ stroke: #202124; }}
    }}
  </style>
  <path class="leaf" d="M10 54 L3 61" stroke-width="6" stroke-linecap="round"/>
  <path class="leaf" d="M8 56 C2 24 26 2 62 2 C62 38 40 62 8 56 Z" stroke-width="0"/>
  <path class="rib" d="M13 51 L44 20" stroke-width="4.5" stroke-linecap="round"/>
</svg>
"""


@router.get("/favicon.svg")
def favicon() -> Response:
    """The leaf in the saved colour. The pages link it with the colour's name as a query, so the
    browser asks again when the colour changes. Green when rig.db cannot be read, as on the pages."""
    light, dark = settings.TAB_COLOURS[rig_tab_colour()]
    return Response(LEAF_SVG.format(light=light, dark=dark), media_type="image/svg+xml",
                    headers={"Cache-Control": "no-cache"})
