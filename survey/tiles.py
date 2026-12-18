"""
Map tiles for the dashboard, cached on the server.

The depot map asks this view for each OpenStreetMap tile instead of asking
tile.openstreetmap.org directly. The first request for a tile fetches it and
keeps it on disk (settings.MAP_TILE_CACHE_DIR); later requests, from any staff
member, are served from there. Browsers are also told to keep each tile for a
week, so moving round the map or reopening the dashboard costs nothing.

This follows the OpenStreetMap tile usage policy: tiles are cached, the client
is identified with a User-Agent, and only the area and zoom levels the map can
show are fetched.
"""
import math
import os
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.http import FileResponse, Http404, HttpResponse

UPSTREAM = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
USER_AGENT = "ZESA-SSI-dashboard/1.0 (depot map; tiles cached on the server)"
MIN_ZOOM, MAX_ZOOM = 5, 18
BROWSER_CACHE_SECONDS = 7 * 24 * 60 * 60
# Only tiles that touch this box (around Zimbabwe) are served: west, south, east, north.
AREA = (19.0, -27.0, 39.0, -11.0)
# A cached tile is fetched again after this long, so map changes come through.
REFRESH_SECONDS = 30 * 24 * 60 * 60


def cache_dir():
    return Path(getattr(settings, "MAP_TILE_CACHE_DIR", settings.BASE_DIR / "tile-cache"))


def _tile_bounds(z, x, y):
    """(west, south, east, north) of a tile in degrees."""
    n = 2 ** z

    def lat(row):
        return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * row / n))))
    return x / n * 360 - 180, lat(y + 1), (x + 1) / n * 360 - 180, lat(y)


def in_area(z, x, y):
    w, s, e, n = _tile_bounds(z, x, y)
    return e > AREA[0] and w < AREA[2] and n > AREA[1] and s < AREA[3]


def _fetch(z, x, y):
    req = urllib.request.Request(UPSTREAM.format(z=z, x=x, y=y), headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=10) as res:
        if res.status != 200 or res.headers.get_content_type() != "image/png":
            raise urllib.error.URLError("unexpected tile response")
        return res.read(1_000_000)


def _store(path, data):
    """Write atomically, so a half-written tile is never served."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".part")
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


@staff_member_required
def tile(request, z, x, y):
    if not (MIN_ZOOM <= z <= MAX_ZOOM and 0 <= x < 2 ** z and 0 <= y < 2 ** z) or not in_area(z, x, y):
        raise Http404
    path = cache_dir() / str(z) / str(x) / f"{y}.png"
    fresh = False
    try:
        fresh = time.time() - path.stat().st_mtime < REFRESH_SECONDS
    except FileNotFoundError:
        pass
    if not fresh:
        try:
            _store(path, _fetch(z, x, y))
        except (OSError, urllib.error.URLError):
            if not path.exists():
                return HttpResponse(status=502)
            # Offline or refused: an older copy is better than a hole in the map.
    res = FileResponse(open(path, "rb"), content_type="image/png")
    res["Cache-Control"] = f"private, max-age={BROWSER_CACHE_SECONDS}"
    return res
