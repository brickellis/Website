#!/usr/bin/env python3
"""Build before/after maps of LCME medical schools. Each school is a dot,
coloured by the number of people whose closest school it is.

  python3 build_lcme_svgs.py lcme.csv --outdir .

Writes lcme-without-byu.svg, lcme-with-byu.svg and lcme-cell-population.csv.
Schools that share a city are placed at their own locations (KNOWN_LOCATIONS).

How the number of people per school is estimated
------------------------------------------------
1. Every county gets ~900 sample points on a regular grid inside its outline
   (in an equal-area projection, so each point stands for the same area).
2. Each point is given to the nearest school. The share of a county's points
   given to a school is the estimate of the share of the county closest to it.
3. A county's population is split between schools by those shares, and the
   pieces are summed per school.

Needs: numpy, pyshp (pip install numpy pyshp). openpyxl (optional) is used to
read the Puerto Rico municipio estimates, which Census only publishes as xlsx.
Alaska is left out because the map has no school there.
"""

import argparse, csv, io, json, math, os, re, sys, time, unicodedata, urllib.parse, urllib.request, zipfile
from xml.sax.saxutils import escape
import numpy as np

# ---------------------------------------------------------------- settings
POP_URL = (
    "https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/"
    "counties/totals/co-est2025-alldata.csv"
)
PR_POP_URL = (
    "https://www2.census.gov/programs-surveys/popest/tables/2020-2025/"
    "municipios/totals/prm-est2025-pop.xlsx"
)
COUNTY_URL = "https://www2.census.gov/geo/tiger/GENZ2025/shp/cb_2025_us_county_5m.zip"
STATE_URL = "https://www2.census.gov/geo/tiger/GENZ2025/shp/cb_2025_us_state_20m.zip"

W, H = 900, 660
FONT = 'Georgia, "Times New Roman", serif'
MAIN = dict(x=10, y=10, w=W - 20, h=480)
STRIP_Y = 505
HI = dict(x=10, y=STRIP_Y + 17, w=150, h=128)
PR = dict(x=170, y=STRIP_Y + 17, w=150, h=128)
INFO_X = 340
SAMPLES_PER_COUNTY = 900
CLASSES = 7
BLUES = ["#e5e5e5", "#ddd", "#bbb", "#999", "#666", "#444", "#111"]
NO_DATA = "#fff"
ACCENT = "#0047BA"

OUTLINE = [
    (-124.7, 48.4),
    (-123.1, 48.2),
    (-122.8, 49.0),
    (-95.15, 49.0),
    (-94.6, 48.7),
    (-93.0, 48.6),
    (-91.5, 48.1),
    (-89.6, 48.0),
    (-84.9, 46.9),
    (-84.5, 46.45),
    (-83.6, 46.1),
    (-83.4, 45.2),
    (-82.4, 43.0),
    (-82.5, 42.6),
    (-82.8, 42.0),
    (-83.4, 41.7),
    (-82.7, 41.45),
    (-81.0, 41.9),
    (-79.0, 42.8),
    (-79.05, 43.25),
    (-76.5, 43.6),
    (-76.3, 44.2),
    (-75.0, 45.0),
    (-71.5, 45.0),
    (-71.1, 45.3),
    (-70.3, 45.9),
    (-70.0, 46.7),
    (-69.2, 47.45),
    (-68.3, 47.35),
    (-67.8, 47.07),
    (-67.8, 45.7),
    (-67.4, 45.2),
    (-67.0, 44.8),
    (-68.5, 44.3),
    (-70.2, 43.6),
    (-70.7, 43.0),
    (-70.7, 42.65),
    (-70.9, 42.2),
    (-70.0, 41.7),
    (-71.4, 41.45),
    (-72.9, 41.25),
    (-71.9, 41.1),
    (-73.9, 40.55),
    (-74.0, 40.45),
    (-74.1, 39.7),
    (-74.9, 38.95),
    (-75.1, 38.45),
    (-75.9, 37.15),
    (-76.0, 36.9),
    (-75.5, 35.25),
    (-76.5, 34.7),
    (-77.9, 33.9),
    (-78.9, 33.7),
    (-79.9, 32.7),
    (-80.9, 32.0),
    (-81.4, 30.7),
    (-81.3, 29.9),
    (-80.5, 28.4),
    (-80.05, 26.8),
    (-80.15, 25.8),
    (-80.4, 25.2),
    (-81.1, 25.15),
    (-81.8, 26.1),
    (-82.7, 27.6),
    (-82.8, 28.9),
    (-83.7, 29.9),
    (-84.3, 30.05),
    (-85.3, 29.65),
    (-86.5, 30.4),
    (-88.0, 30.25),
    (-89.2, 30.3),
    (-89.2, 29.0),
    (-90.2, 29.1),
    (-91.3, 29.3),
    (-92.3, 29.55),
    (-93.8, 29.7),
    (-94.7, 29.35),
    (-95.9, 28.6),
    (-97.2, 27.7),
    (-97.4, 26.9),
    (-97.15, 25.95),
    (-99.1, 26.4),
    (-99.5, 27.5),
    (-100.3, 28.3),
    (-101.4, 29.77),
    (-102.4, 29.8),
    (-103.1, 29.0),
    (-104.5, 29.65),
    (-104.9, 30.6),
    (-106.5, 31.75),
    (-108.2, 31.78),
    (-108.2, 31.33),
    (-111.07, 31.33),
    (-114.8, 32.5),
    (-117.1, 32.53),
    (-117.3, 33.1),
    (-118.4, 33.75),
    (-118.5, 34.0),
    (-119.2, 34.15),
    (-120.5, 34.45),
    (-120.65, 35.15),
    (-121.9, 36.6),
    (-122.4, 37.2),
    (-122.5, 37.8),
    (-123.0, 38.0),
    (-123.7, 38.9),
    (-124.35, 40.3),
    (-124.1, 41.0),
    (-124.2, 42.0),
    (-124.5, 42.8),
    (-124.1, 44.0),
    (-123.95, 46.2),
    (-124.1, 46.9),
]


# ---------------------------------------------------------------- school locations
# (lat, lon) of each school in a city that has more than one. The ones the
# geocoder missed were filled in by hand and the ones it got badly wrong
# (Keck, Maryland, WashU, CUNY) were corrected; all are good to about a mile.
KNOWN_LOCATIONS = {
    "Arizona State University John Shufeldt School of Medicine and Medical Engineering": (
        33.4511,
        -112.062,
    ),
    "University of Arizona College of Medicine - Phoenix": (33.4520517, -112.0636789),
    "Charles R. Drew University of Medicine and Science College of Medicine": (
        33.9268277,
        -118.2423499,
    ),
    "David Geffen School of Medicine at UCLA": (34.0628561, -118.3573303),
    "Keck School of Medicine of the University of Southern California": (
        34.0618,
        -118.2085,
    ),
    "George Washington University School of Medicine and Health Sciences": (
        38.899865,
        -77.0474485,
    ),
    "Georgetown University School of Medicine": (38.9089393, -77.0745796),
    "Howard University College of Medicine": (38.9221121, -77.0196303),
    "Florida International University Herbert Wertheim College of Medicine": (
        25.756,
        -80.374,
    ),
    "University of Miami Leonard M. Miller School of Medicine": (25.7905, -80.2118),
    "Emory University School of Medicine": (33.7936353, -84.3221796),
    "Morehouse School of Medicine": (33.742984, -84.4120247),
    "Northwestern University Feinberg School of Medicine": (41.8961124, -87.6172378),
    "Rush Medical College of Rush University Medical Center": (41.8746441, -87.669135),
    "University of Chicago Division of the Biological Sciences, The Pritzker School of Medicine": (
        41.7907,
        -87.6035,
    ),
    "University of Illinois College of Medicine": (41.8748613, -87.6519866),
    "LSU Health Sciences Center School of Medicine in New Orleans": (29.9553, -90.0788),
    "Tulane University School of Medicine": (29.9579438, -90.0778585),
    "Xavier Ochsner College of Medicine": (29.9624, -90.107),
    "Johns Hopkins University School of Medicine": (39.2987275, -76.5883163),
    "University of Maryland School of Medicine": (39.2893, -76.6247),
    "Boston University Aram V. Chobanian & Edward Avedisian School of Medicine": (
        42.3361,
        -71.0722,
    ),
    "Harvard Medical School": (42.3369167, -71.1038922),
    "Tufts University School of Medicine": (42.3499675, -71.0621085),
    "Saint Louis University School of Medicine": (38.635359, -90.231845),
    "Washington University in St. Louis School of Medicine": (38.6355, -90.2645),
    "Creighton University School of Medicine": (41.2658565, -95.9450555),
    "University of Nebraska College of Medicine": (41.2577933, -96.0104971),
    "Kirk Kerkorian School of Medicine at UNLV": (36.16363, -115.16487),
    "Roseman University College of Medicine": (36.1211872, -115.3219591),
    "Albert Einstein College of Medicine": (40.8542807, -73.8456159),
    "Columbia University Vagelos College of Physicians and Surgeons": (
        40.8408,
        -73.9419,
    ),
    "CUNY School of Medicine": (40.82, -73.9493),
    "Icahn School of Medicine at Mount Sinai": (40.789793, -73.9532536),
    "NYU Grossman School of Medicine": (40.7421, -73.9739),
    "Weill Cornell Medicine": (40.767009, -73.9547002),
    "Drexel University College of Medicine": (39.9567546, -75.164675),
    "Lewis Katz School of Medicine at Temple University": (40.0034, -75.15),
    "Raymond and Ruth Perelman School of Medicine at the University of Pennsylvania": (
        39.9475797,
        -75.1931302,
    ),
    "Sidney Kimmel Medical College at Thomas Jefferson University": (39.9477, -75.1587),
    "San Juan Bautista School of Medicine": (18.4413149, -66.0672008),
    "University of Puerto Rico School of Medicine": (18.4046351, -66.0478486),
    "Meharry Medical College School of Medicine": (36.166023, -86.8075619),
    "Thomas F. Frist, Jr. College of Medicine at Belmont University": (
        36.1337,
        -86.7961,
    ),
    "Vanderbilt University School of Medicine": (36.1438011, -86.8028189),
    "Baylor College of Medicine School of Medicine": (29.7105439, -95.3958079),
    "McGovern Medical School at UTHealth Houston": (29.7069, -95.3975),
    "University of Houston Tilman J. Fertitta Family College of Medicine": (
        29.7208,
        -95.3436,
    ),
}


# ---------------------------------------------------------------- downloads
def fetch(src, cache_dir):
    """Return a local path for a URL (downloaded once) or an existing file."""
    if os.path.exists(src):
        return src
    os.makedirs(cache_dir, exist_ok=True)
    path = os.path.join(cache_dir, src.rsplit("/", 1)[-1])
    if not os.path.exists(path):
        print("downloading", src, file=sys.stderr)
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as fh:
            fh.write(r.read())
    return path


# ---------------------------------------------------------------- data loaders
def load_population(path):
    """{GEOID: people} for the 50 states + DC, from the CO-EST alldata csv."""
    with open(path, newline="", encoding="latin-1") as fh:
        rows = list(csv.DictReader(fh))
    cols = [c for c in rows[0] if re.fullmatch(r"POPESTIMATE\d{4}", c)]
    col = max(cols, key=lambda c: int(c[-4:]))
    pops = {}
    for r in rows:
        if r["SUMLEV"] == "050":
            pops[r["STATE"].zfill(2) + r["COUNTY"].zfill(3)] = float(r[col])
    return pops, col[-4:]


def norm_name(s):
    s = unicodedata.normalize("NFKD", s).lower()
    return re.sub(r"[^a-z]", "", s)


def load_pr_population(path):
    """{normalised municipio name: people}; None if it cannot be read."""
    try:
        import openpyxl
    except ImportError:
        print(
            "openpyxl not installed: Puerto Rico will be drawn without data "
            "(pip install openpyxl)",
            file=sys.stderr,
        )
        return None
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    pops = {}
    for row in wb.active.iter_rows(values_only=True):
        first = row[0]
        if (
            isinstance(first, str)
            and first.strip().startswith(".")
            and "Municipio" in first
        ):
            name = first.strip().lstrip(".").split(" Municipio")[0]
            nums = [v for v in row[1:] if isinstance(v, (int, float))]
            if nums:
                pops[norm_name(name)] = float(nums[-1])  # latest year is last
    return pops or None


def load_counties(zip_path):
    """[{geoid, name, state, rings: [ndarray (n,2) of lon/lat]}]"""
    import shapefile  # pyshp

    with zipfile.ZipFile(zip_path) as z:
        shp = next(n for n in z.namelist() if n.lower().endswith(".shp"))
        dbf = next(n for n in z.namelist() if n.lower().endswith(".dbf"))
        shp_b, dbf_b = z.read(shp), z.read(dbf)
    for enc in ("utf-8", "latin-1"):
        try:
            r = shapefile.Reader(
                shp=io.BytesIO(shp_b), dbf=io.BytesIO(dbf_b), encoding=enc
            )
            fields = [f[0] for f in r.fields[1:]]
            ig, inm = fields.index("GEOID"), fields.index("NAME")
            out = []
            for sr in r.iterShapeRecords():
                pts = np.asarray(sr.shape.points, dtype=float)
                if len(pts) == 0:
                    continue
                parts = list(sr.shape.parts) + [len(pts)]
                rings = [pts[parts[i] : parts[i + 1]] for i in range(len(parts) - 1)]
                geoid = str(sr.record[ig])
                out.append(
                    dict(
                        geoid=geoid,
                        name=str(sr.record[inm]),
                        state=geoid[:2],
                        rings=[x for x in rings if len(x) >= 3],
                    )
                )
            return out
        except UnicodeDecodeError:
            continue
    raise RuntimeError("could not decode the county shapefile")


def load_states(zip_path):
    """[{fips, rings: [ndarray (n,2) of lon/lat]}] from the state boundary zip."""
    import shapefile  # pyshp

    with zipfile.ZipFile(zip_path) as z:
        shp = next(n for n in z.namelist() if n.lower().endswith(".shp"))
        dbf = next(n for n in z.namelist() if n.lower().endswith(".dbf"))
        shp_b, dbf_b = z.read(shp), z.read(dbf)
    for enc in ("utf-8", "latin-1"):
        try:
            r = shapefile.Reader(
                shp=io.BytesIO(shp_b), dbf=io.BytesIO(dbf_b), encoding=enc
            )
            ifp = [f[0] for f in r.fields[1:]].index("STATEFP")
            out = []
            for sr in r.iterShapeRecords():
                pts = np.asarray(sr.shape.points, dtype=float)
                if len(pts) == 0:
                    continue
                parts = list(sr.shape.parts) + [len(pts)]
                out.append(
                    dict(
                        fips=str(sr.record[ifp]),
                        rings=[
                            pts[parts[i] : parts[i + 1]]
                            for i in range(len(parts) - 1)
                            if parts[i + 1] - parts[i] >= 3
                        ],
                    )
                )
            return out
        except UnicodeDecodeError:
            continue
    raise RuntimeError("could not decode the state shapefile")


def load_schools(csv_path, byu_pattern):
    with open(csv_path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    schools = []
    for r in rows:
        try:
            lat, lon = float(r["Latitude"]), float(r["Longitude"])
        except (ValueError, KeyError):
            continue
        schools.append(
            dict(
                state=r["State"],
                name=r["Program"],
                city=r["City"],
                survey=r["Next Survey Date"],
                status=r["Accreditation Status"],
                lat=lat,
                lon=lon,
                byu=bool(re.search(byu_pattern, r["Program"], re.I)),
            )
        )
    return schools


# ---------------------------------------------------------------- projections
def albers(lon, lat):
    rad = math.pi / 180
    p1, p2, p0, l0 = 29.5 * rad, 45.5 * rad, 37.5 * rad, -96 * rad
    n = (math.sin(p1) + math.sin(p2)) / 2
    C = math.cos(p1) ** 2 + 2 * n * math.sin(p1)
    rho0 = math.sqrt(C - 2 * n * math.sin(p0)) / n
    lon, lat = np.asarray(lon, float), np.asarray(lat, float)
    rho = np.sqrt(C - 2 * n * np.sin(lat * rad)) / n
    th = n * (lon * rad - l0)
    return rho * np.sin(th), rho * np.cos(th) - rho0


def fit(project, bounds, r):
    qx, qy = project(np.array([b[0] for b in bounds]), np.array([b[1] for b in bounds]))
    minx, maxx, miny, maxy = qx.min(), qx.max(), qy.min(), qy.max()
    s = min(r["w"] / (maxx - minx), r["h"] / (maxy - miny))
    ox = r["x"] + (r["w"] - s * (maxx - minx)) / 2 - s * minx
    oy = r["y"] + (r["h"] - s * (maxy - miny)) / 2 - s * miny

    def f(lon, lat):
        x, y = project(lon, lat)
        return ox + s * x, oy + s * y

    return f


def inset(box, r):
    c = math.cos(math.radians((box[2] + box[3]) / 2))
    return fit(
        lambda lon, lat: (np.asarray(lon, float) * c, -np.asarray(lat, float)),
        [(box[0], box[2]), (box[1], box[3])],
        r,
    )


def make_projections():
    return {
        "main": fit(albers, OUTLINE, MAIN),
        "hi": inset((-160.4, -154.6, 18.8, 22.4), HI),
        "pr": inset((-67.5, -65.1, 17.6, 18.9), PR),
    }


def region_of_site(lat, lon):
    return "hi" if lon < -140 else ("pr" if lat < 20 and lon > -70 else "main")


def region_of_state(fips):
    if fips == "15":
        return "hi"
    if fips == "72":
        return "pr"
    if fips == "02" or int(fips) > 56:
        return None  # Alaska and the other territories are not on the map
    return "main"


# ---------------------------------------------------------------- sampling
def points_in_rings(px, py, rings, chunk=400):
    """Even-odd point-in-polygon over all rings (so holes work)."""
    inside = np.zeros(px.shape, bool)
    for r in rings:
        x1, y1 = r[:, 0], r[:, 1]
        x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
        dy = np.where(y2 == y1, 1.0, y2 - y1)
        for a in range(0, len(px), chunk):
            sx, sy = px[a : a + chunk, None], py[a : a + chunk, None]
            cond = ((y1 > sy) != (y2 > sy)) & (sx < (x2 - x1) * (sy - y1) / dy + x1)
            inside[a : a + chunk] ^= cond.sum(1) % 2 == 1
    return inside


def ring_centroid(r):
    x, y = r[:, 0], r[:, 1]
    x2, y2 = np.roll(x, -1), np.roll(y, -1)
    cr = x * y2 - x2 * y
    a = cr.sum() / 2
    if abs(a) < 1e-12:
        return r.mean(0)
    return np.array([((x + x2) * cr).sum() / (6 * a), ((y + y2) * cr).sum() / (6 * a)])


def sample_county(rings_px, target=SAMPLES_PER_COUNTY):
    allp = np.vstack(rings_px)
    (minx, miny), (maxx, maxy) = allp.min(0), allp.max(0)
    w, h = maxx - minx, maxy - miny
    step = math.sqrt(max(w * h, 1e-12) / target)
    xs = np.arange(minx + step / 2, maxx, step)
    ys = np.arange(miny + step / 2, maxy, step)
    if len(xs) and len(ys):
        gx, gy = np.meshgrid(xs, ys)
        px, py = gx.ravel(), gy.ravel()
        ins = points_in_rings(px, py, rings_px)
        if ins.any():
            return np.column_stack([px[ins], py[ins]])
    biggest = max(rings_px, key=lambda r: abs(np.cross(r, np.roll(r, -1, 0)).sum()))
    return ring_centroid(biggest)[None, :]


def build_samples(counties, pops, pr_pops, proj):
    """Per region: points (N,2) in that region's pixel space, and the weight
    (people) each point stands for. Returns also bookkeeping for warnings."""
    pts = {"main": [], "hi": [], "pr": []}
    wts = {"main": [], "hi": [], "pr": []}
    missing, used = [], set()
    for c in counties:
        reg = region_of_state(c["state"])
        if reg is None:
            continue
        if reg == "pr":
            pop = None if pr_pops is None else pr_pops.get(norm_name(c["name"]))
        else:
            pop = pops.get(c["geoid"])
        if pop is None:
            missing.append((c["geoid"], c["name"]))
            if reg == "pr" and pr_pops is None:
                pop = 0.0
            else:
                continue
        used.add(c["geoid"])
        rings_px = []
        for r in c["rings"]:
            x, y = proj[reg](r[:, 0], r[:, 1])
            rings_px.append(np.column_stack([x, y]))
        p = sample_county(rings_px)
        pts[reg].append(p)
        wts[reg].append(np.full(len(p), pop / len(p)))
    out = {}
    for reg in pts:
        if pts[reg]:
            out[reg] = (np.vstack(pts[reg]), np.concatenate(wts[reg]))
    no_polygon = [g for g in pops if g not in used and region_of_state(g[:2]) == "main"]
    return out, missing, no_polygon


# ---------------------------------------------------------------- geocoding
def _nominatim(query):
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": query, "format": "json", "limit": 1, "countrycodes": "us,pr"}
    )
    req = urllib.request.Request(
        url, headers={"User-Agent": "lcme-voronoi-map/1.0 (personal project)"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)
    time.sleep(1.1)  # Nominatim allows one request per second
    return (float(res[0]["lat"]), float(res[0]["lon"])) if res else None


def geocode_school(s, near_lat, near_lon, lookup=_nominatim):
    """(lat, lon) of one school, or None. Only answers within ~65 km of the
    city point in lcme.csv are accepted, to reject wrong matches."""
    base = re.split(r" (?:School|College) of ", s["name"])[0]
    tries = []
    for q in (
        "%s, %s, %s" % (s["name"], s["city"], s["state"]),
        s["name"],
        "%s, %s, %s" % (base, s["city"], s["state"]),
    ):
        if q not in tries:
            tries.append(q)
    for q in tries:
        hit = lookup(q)
        if hit and abs(hit[0] - near_lat) < 0.6 and abs(hit[1] - near_lon) < 0.6:
            return hit
    return None


def place_schools(schools, cache_path, lookup=_nominatim, allow_lookup=True):
    """lcme.csv gives every school in a city the same point. For schools that
    share a point, move each to its own location so it gets its own Voronoi
    cell. Order of preference: KNOWN_LOCATIONS, then the lookup cache, then
    (if allowed) a Nominatim lookup. Schools with no location keep the city
    point."""
    groups = {}
    for sc in schools:
        groups.setdefault((sc["lat"], sc["lon"]), []).append(sc)
    cache = {}
    if os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as fh:
            cache = json.load(fh)
    dirty, failed, unplaced = False, 0, []
    for (lat, lon), grp in groups.items():
        if len(grp) < 2:
            continue
        for sc in grp:
            loc = KNOWN_LOCATIONS.get(sc["name"])
            key = "%s|%s|%s" % (sc["name"], sc["city"], sc["state"])
            if loc is None and cache.get(key):
                loc = tuple(cache[key])
            if loc is None and allow_lookup and key not in cache and failed < 3:
                try:
                    hit = geocode_school(sc, lat, lon, lookup)
                except Exception as e:
                    failed += 1
                    print("geocoding failed (%s)" % e, file=sys.stderr)
                    hit = None
                else:
                    cache[key] = list(hit) if hit else None
                    dirty = True
                    print(
                        "geocoded %-60s %s"
                        % (sc["name"][:60], cache[key] or "not found"),
                        file=sys.stderr,
                    )
                if hit:
                    loc = tuple(hit)
            if loc:
                sc["lat"], sc["lon"] = loc
            else:
                unplaced.append(sc["name"])
    if dirty:
        with open(cache_path, "w", encoding="utf-8") as fh:
            json.dump(cache, fh, indent=1, ensure_ascii=False)
    if unplaced:
        print(
            "no location for these schools, so they share their city's cell:",
            *unplaced,
            sep="\n  ",
            file=sys.stderr
        )


# ---------------------------------------------------------------- schools and the people nearest them
def make_sites(schools, proj):
    by_key, sites = {}, []
    for s in schools:
        k = (s["lat"], s["lon"])
        if k not in by_key:
            by_key[k] = dict(
                lat=s["lat"],
                lon=s["lon"],
                schools=[],
                region=region_of_site(s["lat"], s["lon"]),
            )
            sites.append(by_key[k])
        by_key[k]["schools"].append(s)
    for s in sites:
        x, y = proj[s["region"]](s["lon"], s["lat"])
        s["x"], s["y"] = float(x), float(y)
        s["byu"] = any(sc["byu"] for sc in s["schools"])
    return sites


def cell_populations(sites, samples, chunk=20000):
    """People per site: every sample point goes to its nearest site."""
    pop = np.full(len(sites), np.nan)
    for reg, (P, Wt) in samples.items():
        ids = [i for i, s in enumerate(sites) if s["region"] == reg]
        if not ids:
            continue
        S = np.array([[sites[i]["x"], sites[i]["y"]] for i in ids])
        tot = np.zeros(len(ids))
        for a in range(0, len(P), chunk):
            d = ((P[a : a + chunk, None, :] - S[None, :, :]) ** 2).sum(-1)
            tot += np.bincount(
                d.argmin(1), weights=Wt[a : a + chunk], minlength=len(ids)
            )
        for k, i in enumerate(ids):
            pop[i] = tot[k]
    return pop


# ---------------------------------------------------------------- colours
def round_sig(x, sig=2):
    if x <= 0:
        return 0
    return round(x, -int(math.floor(math.log10(x))) + sig - 1)


def make_bins(values, k=CLASSES):
    edges = []
    for q in np.quantile(values, [i / k for i in range(1, k)]):
        e = round_sig(float(q))
        if not edges or e > edges[-1]:
            edges.append(e)
    n = len(edges) + 1
    colors = [BLUES[i] for i in np.linspace(0, len(BLUES) - 1, n).round().astype(int)]
    return edges, colors


def short(n):
    if n >= 1e6:
        return ("%.2f" % (n / 1e6)).rstrip("0").rstrip(".") + "M"
    return "%dk" % round(n / 1e3)


def people(n):
    if n >= 1e6:
        return "%.2f million" % (n / 1e6)
    return "{:,.0f}".format(round(n, -3))


# ---------------------------------------------------------------- SVG
DOT = 4.0


def relax(points, min_d, iters=80):
    """Nudge dots apart until none overlap, keeping their directions from one
    another (matters in cities where several schools sit within a few pixels)."""
    pts = [list(p) for p in points]
    for _ in range(iters):
        moved = False
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx, dy = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
                d = math.hypot(dx, dy)
                if d >= min_d:
                    continue
                if d < 1e-6:
                    dx, dy, d = math.cos(i * 2.4), math.sin(i * 2.4), 1.0
                push = (min_d - d) / 2
                ux, uy = dx / d, dy / d
                pts[i][0] -= ux * push
                pts[i][1] -= uy * push
                pts[j][0] += ux * push
                pts[j][1] += uy * push
                moved = True
        if not moved:
            break
    return pts


def state_paths(states, proj):
    """SVG path strings for the state outlines (None -> the coarse country outline)."""
    if states is None:
        x, y = proj["main"](
            np.array([p[0] for p in OUTLINE]), np.array([p[1] for p in OUTLINE])
        )
        return ["M" + " L".join("%.1f,%.1f" % (a, b) for a, b in zip(x, y)) + "Z"]
    out = []
    for st in states:
        reg = region_of_state(st["fips"])
        if reg is None:
            continue
        for r in st["rings"]:
            x, y = proj[reg](r[:, 0], r[:, 1])
            if reg != "main":
                box = HI if reg == "hi" else PR
                if (
                    x.min() < box["x"] - 5
                    or x.max() > box["x"] + box["w"] + 5
                    or y.min() < box["y"] - 5
                    or y.max() > box["y"] + box["h"] + 5
                ):
                    continue  # e.g. far-off islands that do not fit the inset
            if x.max() - x.min() < 0.8 and y.max() - y.min() < 0.8:
                continue
            out.append(
                "M" + " L".join("%.1f,%.1f" % (a, b) for a, b in zip(x, y)) + "Z"
            )
    return out


def render(sites, pop, edges, colors, byu_marker, out_path, outline_paths):
    def cls(v):
        return (
            -1
            if (v is None or np.isnan(v))
            else int(np.searchsorted(edges, v, side="right"))
        )

    pos = relax([(s["x"], s["y"]) for s in sites], 2 * DOT + 0.8)
    o = [
        '<svg class="lcme-map" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" '
        'aria-label="Map of LCME-accredited medical schools, each colored by the number of people '
        "whose closest school it is\" font-family='%s'>" % (W, H, FONT),
        "<style>",
        ".lcme-map{width:100%;height:auto;display:block;background:#fff}",
        ".lcme-map text{fill:#000}",
        ".lcme-map .state{fill:none;stroke:#777;stroke-width:0.8;stroke-linejoin:round}",
        ".lcme-map .dot{stroke:#000;stroke-width:0.8}",
        ".lcme-map .dot.new{stroke:%s;stroke-width:2.4}" % ACCENT,
        "</style>",
        '<rect width="%d" height="%d" fill="#fff"/>' % (W, H),
    ]
    o.append(
        '<g class="state">%s</g>' % "".join('<path d="%s"/>' % d for d in outline_paths)
    )

    order = sorted(range(len(sites)), key=lambda i: sites[i]["byu"])  # BYU drawn last
    for i in order:
        s = sites[i]
        k = cls(pop[i])
        first = s["schools"][0]
        label = "%s, %s: %s" % (
            first["city"],
            first["state"],
            "no population data" if k < 0 else "%s people" % people(pop[i]),
        )
        new = s["byu"] and byu_marker == "with"
        o.append(
            '<circle class="dot%s" cx="%.1f" cy="%.1f" r="%s" fill="%s" aria-label="%s"/>'
            % (
                " new" if new else "",
                pos[i][0],
                pos[i][1],
                DOT + (1 if new else 0),
                NO_DATA if k < 0 else colors[k],
                escape(label, {'"': "&quot;"}),
            )
        )

    o.append(
        '<text x="%d" y="%d" font-size="13">Hawaii</text>' % (HI["x"], HI["y"] - 5)
    )
    o.append(
        '<text x="%d" y="%d" font-size="13">Puerto Rico</text>' % (PR["x"], PR["y"] - 5)
    )
    seg = min(70, 480 // len(colors))
    x0, y0 = INFO_X, STRIP_Y + 22
    for i, c in enumerate(colors):
        o.append(
            '<rect x="%d" y="%d" width="%d" height="14" fill="%s" stroke="#000" stroke-width="0.5"/>'
            % (x0 + i * seg, y0, seg, c)
        )
    o.append(
        '<text x="%d" y="%d" font-size="11" text-anchor="middle">0</text>'
        % (x0, y0 + 27)
    )
    for i, e in enumerate(edges):
        o.append(
            '<text x="%d" y="%d" font-size="11" text-anchor="middle">%s</text>'
            % (x0 + (i + 1) * seg, y0 + 27, short(e))
        )
    o.append("</svg>")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(o) + "\n")


# ---------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("lcme_csv")
    ap.add_argument("--outdir", default=".")
    ap.add_argument("--cache", default="census-cache", help="where downloads are kept")
    ap.add_argument(
        "--population", default=POP_URL, help="county population csv (path or URL)"
    )
    ap.add_argument(
        "--pr-population",
        default=PR_POP_URL,
        help="Puerto Rico municipio xlsx (path or URL)",
    )
    ap.add_argument(
        "--counties", default=COUNTY_URL, help="county boundary zip (path or URL)"
    )
    ap.add_argument(
        "--states", default=STATE_URL, help="state boundary zip (path or URL)"
    )
    ap.add_argument(
        "--no-geocode",
        action="store_true",
        help="do not look up schools missing from KNOWN_LOCATIONS online",
    )
    ap.add_argument(
        "--geocode-cache",
        default="geocode-cache.json",
        help="lookups are saved here; delete an entry to retry it",
    )
    ap.add_argument(
        "--byu-pattern",
        default=r"Brigham Young|\bBYU\b",
        help="regex that matches the BYU program name in lcme.csv",
    )
    a = ap.parse_args(argv)

    schools = load_schools(a.lcme_csv, a.byu_pattern)
    place_schools(schools, a.geocode_cache, allow_lookup=not a.no_geocode)
    byu = [s for s in schools if s["byu"]]
    if not byu:
        sys.exit("No row in %s matches --byu-pattern %r" % (a.lcme_csv, a.byu_pattern))
    scenarios = {"without": [s for s in schools if not s["byu"]], "with": schools}

    pops, year = load_population(fetch(a.population, a.cache))
    try:
        pr_pops = load_pr_population(fetch(a.pr_population, a.cache))
    except Exception as e:
        print(
            "Puerto Rico population unavailable (%s); drawing it without data" % e,
            file=sys.stderr,
        )
        pr_pops = None
    counties = load_counties(fetch(a.counties, a.cache))

    proj = make_projections()
    try:
        states = load_states(fetch(a.states, a.cache))
    except Exception as e:
        print(
            "state outlines unavailable (%s); drawing the country outline instead" % e,
            file=sys.stderr,
        )
        states = None
    outline_paths = state_paths(states, proj)
    print("sampling %d counties..." % len(counties), file=sys.stderr)
    samples, missing, no_polygon = build_samples(counties, pops, pr_pops, proj)
    if missing:
        print(
            "counties with no population row:",
            missing[:10],
            "..." if len(missing) > 10 else "",
            file=sys.stderr,
        )
    if no_polygon:
        lost = sum(pops[g] for g in no_polygon)
        print(
            "WARNING: %d population rows had no county polygon (%.0f people): %s"
            % (len(no_polygon), lost, no_polygon[:10]),
            file=sys.stderr,
        )

    result = {}
    for name, sch in scenarios.items():
        sites = make_sites(sch, proj)
        result[name] = dict(sites=sites, pop=cell_populations(sites, samples))
        if "pr" not in samples or pr_pops is None:
            for i, s in enumerate(sites):
                if s["region"] == "pr":
                    result[name]["pop"][i] = np.nan
        total = np.nansum(result[name]["pop"])
        print(
            "%-8s %3d schools, %.1f million people placed"
            % (name, len(sites), total / 1e6),
            file=sys.stderr,
        )

    pooled = np.concatenate([r["pop"][~np.isnan(r["pop"])] for r in result.values()])
    edges, colors = make_bins(pooled)

    os.makedirs(a.outdir, exist_ok=True)
    for name, r in result.items():
        out = os.path.join(a.outdir, "lcme-%s-byu.svg" % name)
        render(r["sites"], r["pop"], edges, colors, name, out, outline_paths)
        print("wrote", out, file=sys.stderr)

    # per-school table
    key = lambda s: (s["lat"], s["lon"])
    w = {
        key(s): p for s, p in zip(result["without"]["sites"], result["without"]["pop"])
    }
    rows = []
    for s, p in zip(result["with"]["sites"], result["with"]["pop"]):
        before = w.get(key(s))
        rows.append(
            dict(
                is_new=key(s) not in w,
                program=" | ".join(x["name"] for x in s["schools"]),
                city=s["schools"][0]["city"],
                state=s["schools"][0]["state"],
                schools=len(s["schools"]),
                lat=s["lat"],
                lon=s["lon"],
                pop_without="" if before is None or np.isnan(before) else round(before),
                pop_with="" if np.isnan(p) else round(p),
                change=(
                    ""
                    if before is None or np.isnan(before) or np.isnan(p)
                    else round(p - before)
                ),
            )
        )
    path = os.path.join(a.outdir, "lcme-cell-population.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(
            fh, fieldnames=[k for k in rows[0] if k != "is_new"], extrasaction="ignore"
        )
        wr.writeheader()
        wr.writerows(rows)
    print("wrote", path, file=sys.stderr)
    changed = [r for r in rows if r["is_new"] or r["change"] not in ("", 0)]
    changed.sort(key=lambda r: r["change"] if r["change"] != "" else 0)
    print("\nschools whose population changed when BYU was added:")
    for r in changed:
        delta = "(BYU itself)" if r["is_new"] else "(%+d)" % r["change"]
        print(
            "  %-18s %-14s %12s -> %12s  %s"
            % (r["city"], r["state"], r["pop_without"] or "-", r["pop_with"], delta)
        )


if __name__ == "__main__":
    main()
