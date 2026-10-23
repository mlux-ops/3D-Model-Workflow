# -*- coding: utf-8 -*-
"""hansgrohe Talis N bar faucet U-style 72869801 (Steel Optic): pure-stdlib geometry spec.

Shared by build_talis.py (IronPython 2.7 inside Revit), verify_talis.py (CPython) and the
offline sanity check (`python talis_geometry.py`). Python 2.7 and 3 compatible.

Units: every value here is MILLIMETRES; inches() converts for the Revit builder.
Family frame: origin on the countertop (host face) at the riser / mounting-hole axis.
  -Y  spout direction (toward the user standing at the sink)
  +X  user's right seen from the front; the lever handle is on +X, the round cap on -X
  +Z  host face normal (up)
Handedness evidence: page-5 front view (lever right of the riser) and render hpr10094
(camera front-left: cap face toward the camera, spout to image right). INFERENCES.md.

Provenance tags (SKILL.md "Before touching geometry", item 4):
  PUBLISHED  printed value on hruh1222 page 5 (72869XX1 drawing) or page 2 table.
             The drawing is German: the mm value is primary, the inch value a rounded
             conversion. Where they differ by more than 0.025 in, the mm value is used.
  DRAWING    scaled from the page-5 drawing rendered at 8x (2.272 px/mm on the 4x render)
  PHOTO      read from render hpr10094
  INFERRED   not published and not measurable; see INFERENCES.md
"""
import math

MM_PER_IN = 25.4
MIN_EDGE_IN = 0.035          # repo floor; Revit ShortCurveTolerance is 1/32 in
DIM_TOL_IN = 0.025           # acceptance tolerance against published values
PROV = {}


def spec(name, value, provenance, note):
    PROV[name] = {'value_mm': value, 'provenance': provenance, 'note': note}
    return value


# ---------------------------------------------------------------- published
OVERALL_HEIGHT = spec('OVERALL_HEIGHT', 305.0, 'PUBLISHED', '12" (305 mm) deck to top of spout')
OUTLET_HEIGHT = spec('OUTLET_HEIGHT', 213.0, 'PUBLISHED', '8 3/8" (213 mm) deck to outlet')
REACH = spec('REACH', 152.0, 'PUBLISHED', '6" (152 mm) riser axis to outlet axis')
OUTER_REACH = spec('OUTER_REACH', 165.0, 'PUBLISHED', '6 1/2" (165 mm) riser axis to the front of the outlet')
TUBE_D = spec('TUBE_D', 25.0, 'PUBLISHED', 'diameter 1" (25 mm) spout tube')
OUTLET_TILT_DEG = spec('OUTLET_TILT_DEG', 9.0, 'PUBLISHED', '9 deg outlet leg from vertical')
FLANGE_L = spec('FLANGE_L', 54.0, 'PUBLISHED', '2 1/8" (54 mm) base flange in the spout plane')
FLANGE_W = spec('FLANGE_W', 45.0, 'PUBLISHED', '1 3/4" (45 mm) base flange across (inch 44.45, mm used)')
HUB_BACK = spec('HUB_BACK', 36.0, 'PUBLISHED', '1 3/8" (36 mm) riser axis to rear of the valve hub (inch 34.9, mm used)')
HANDLE_SIDE = spec('HANDLE_SIDE', 63.0, 'PUBLISHED', '2 1/2" (63 mm) riser axis to the handle-side end (inch 63.5)')
LEVER_TOP = spec('LEVER_TOP', 185.0, 'PUBLISHED', '7 1/4" (185 mm) lever top, upright position (inch 184.2, mm used)')
LEVER_TOP_TILTED = spec('LEVER_TOP_TILTED', 155.0, 'PUBLISHED', '6 1/8" (155 mm) lever top, tilted position; not modelled')
SHANK_LEN = spec('SHANK_LEN', 78.0, 'PUBLISHED', '3 1/8" (78 mm) below the deck (inch 79.4, mm used)')
SHANK_D = spec('SHANK_D', 34.0, 'PUBLISHED', 'diameter 1 3/8" (34 mm) shank (inch 34.9, mm used)')
HOLE_D = spec('HOLE_D', 38.0, 'PUBLISHED', 'page 2: hole size in mounting surface 1 1/2" (38 mm)')
MAX_DECK = spec('MAX_DECK', 60.0, 'PUBLISHED', 'max. 2 3/8" (60 mm) deck thickness')

# ---------------------------------------------------------------- scaled from the drawing
SWIVEL_Z = spec('SWIVEL_Z', 123.0, 'DRAWING', 'seam between fixed riser and swivel spout')
HUB_D = spec('HUB_D', 40.0, 'DRAWING', 'valve hub circle 90 px at 2.272 px/mm; front view 805-895 px')
HUB_Z = spec('HUB_Z', 89.0, 'DRAWING', 'hub axis 88-90 mm above the deck (side and front views)')
HUB_Y = spec('HUB_Y', HUB_BACK - 20.0, 'DRAWING', 'hub axis behind the riser axis; set so its rear is HUB_BACK')
CAP_X = spec('CAP_X', -19.0, 'DRAWING', 'round cap face 19 mm left of the riser axis (front view)')
FLANGE_CY = spec('FLANGE_CY', 4.6, 'DRAWING', 'flange front 9.9 mm ahead of the riser front edge')
FLANGE_T = spec('FLANGE_T', 6.0, 'DRAWING', 'flange 6 mm thick')
BODY_REAR = spec('BODY_REAR', 23.5, 'USER REVIEW', 'lower body rear face vertical, 23.5 mm behind the riser '
                                                 'axis: the mean of the drawing rear edge 25.4 (deck) and 21.6 (z = 67); '
                                                 'the reviewer saw no taper on the render (rev 3)')
BRIDGE_DEG = spec('BRIDGE_DEG', 22.0, 'USER REVIEW', 'top run rises toward the front bend; the drawing scales '
                                                     '14.6 deg, the reviewer asked for a steeper run (2026-10-23, rev 2)')
BEND_R = spec('BEND_R', 30.0, 'DRAWING', 'centre-line bend radius; outer arcs ~42 mm on the drawing')

# ---------------------------------------------------------------- inferred from the render
LEVER_T = spec('LEVER_T', 4.2, 'USER REVIEW', 'flat lever bar, 4.2 mm along the hub axis: 30 percent slimmer '
                                             'than the rev 2 6 mm square (rev 3)')
LEVER_W = spec('LEVER_W', 9.0, 'USER REVIEW', 'flat lever bar 9 mm across (rev 3: wider, not square; drawing ~8.8 mm); '
                                             'against the render (rev 2)')
LEVER_X0 = spec('LEVER_X0', HANDLE_SIDE - LEVER_T, 'USER REVIEW', 'lever on the outer edge of the turning handle '
                                                                 'end, flush with the 63 mm end (drawing: 54-62.5 mm)')
GROOVE_X = spec('GROOVE_X', 46.5, 'DRAWING', 'groove between the fixed hub body and the turning handle end '
                                            '(front view: body to 47 mm), 1 mm wide, 1.5 mm deep')
CHAMFER = spec('CHAMFER', 1.5, 'INFERRED', 'edge break on cap, handle end and flange top')
AERATOR_D = spec('AERATOR_D', 19.0, 'INFERRED', 'aerator insert inside a 3 mm rim')
AERATOR_RECESS = spec('AERATOR_RECESS', 0.5, 'INFERRED', 'insert face 0.5 mm inside the rim')
RIM_LEN = 2.0                 # INFERRED rim ring length

R = TUBE_D / 2.0
COUNTER_FT = 3.0              # disposable host: floor top face at 36 in

MATERIAL_PARAMETERS = {'finish': 'Faucet Finish', 'aerator': 'Aerator Finish', 'hardware': 'Mounting Hardware Finish'}
SUBCATEGORIES = {'finish': 'Faucet Body', 'aerator': 'Aerator', 'hardware': 'Mounting Hardware'}


def inches(v):
    return v / MM_PER_IN


# ---------------------------------------------------------------- spout centre line
def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def spout_centreline():
    """Centre line in the (u, z) plane, u = -Y (toward the outlet). Returns a dict."""
    b = math.radians(BRIDGE_DEG)
    a = math.radians(OUTLET_TILT_DEG)
    d_up = (0.0, 1.0)
    d_run = (math.cos(b), math.sin(b))
    d_leg = (math.sin(a), -math.cos(a))           # down and forward
    outlet = (REACH, OUTLET_HEIGHT)               # aerator face centre

    def fillet(corner, d_in, d_out):
        turn = math.acos(max(-1.0, min(1.0, d_in[0] * d_out[0] + d_in[1] * d_out[1])))
        t = BEND_R * math.tan(turn / 2.0)
        p0 = (corner[0] - d_in[0] * t, corner[1] - d_in[1] * t)
        p1 = (corner[0] + d_out[0] * t, corner[1] + d_out[1] * t)
        bis = _unit((d_out[0] - d_in[0], d_out[1] - d_in[1]))
        dist = BEND_R / math.cos(turn / 2.0)
        c = (corner[0] + bis[0] * dist, corner[1] + bis[1] * dist)
        m_dir = _unit((corner[0] - c[0], corner[1] - c[1]))
        mid = (c[0] + m_dir[0] * BEND_R, c[1] + m_dir[1] * BEND_R)
        return p0, mid, p1, c

    def corners(c_run):
        tb, ta = math.tan(b), math.tan(a)
        u2 = (outlet[0] + outlet[1] * ta - c_run * ta) / (1.0 + tb * ta)
        return (0.0, c_run), (u2, c_run + tb * u2)

    # The run's height is solved so the outer top of the front bend is OVERALL_HEIGHT.
    lo, hi = 150.0, 330.0
    for _ in range(80):
        mid_c = (lo + hi) / 2.0
        k1, k2 = corners(mid_c)
        top = fillet(k2, d_run, d_leg)[3][1] + BEND_R + R
        if top > OVERALL_HEIGHT:
            hi = mid_c
        else:
            lo = mid_c
    k1, k2 = corners(lo)
    f1 = fillet(k1, d_up, d_run)
    f2 = fillet(k2, d_run, d_leg)
    rim = (outlet[0] + d_leg[0] * AERATOR_RECESS, outlet[1] + d_leg[1] * AERATOR_RECESS)
    tube_end = (rim[0] - d_leg[0] * RIM_LEN, rim[1] - d_leg[1] * RIM_LEN)
    return {'run_intercept': lo, 'corner1': k1, 'corner2': k2, 'fillet1': f1, 'fillet2': f2,
            'outlet': outlet, 'rim': rim, 'tube_end': tube_end, 'd_leg': d_leg, 'd_run': d_run,
            'top_u': f2[3][0], 'top_z': f2[3][1] + BEND_R + R}


def _p(u, z):
    return (0.0, -u, z)


def spout_path():
    s = spout_centreline()
    f1, f2 = s['fillet1'], s['fillet2']
    return [('L', _p(0.0, SWIVEL_Z), _p(*f1[0])),
            ('A', _p(*f1[0]), _p(*f1[2]), _p(*f1[1])),
            ('L', _p(*f1[2]), _p(*f2[0])),
            ('A', _p(*f2[0]), _p(*f2[2]), _p(*f2[1])),
            ('L', _p(*f2[2]), _p(*s['tube_end']))]


# ---------------------------------------------------------------- 2-D loops (segments)
def obround(cx, cy0, cy1, r):
    """Stadium in plan: semicircles of radius r centred (cx, cy0) and (cx, cy1), cy0 < cy1. CCW."""
    return [('A', (cx - r, cy0), (cx + r, cy0), (cx, cy0 - r)),
            ('L', (cx + r, cy0), (cx + r, cy1)),
            ('A', (cx + r, cy1), (cx - r, cy1), (cx, cy1 + r)),
            ('L', (cx - r, cy1), (cx - r, cy0))]


def rect(x0, y0, x1, y1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return [('L', pts[i], pts[(i + 1) % 4]) for i in range(4)]


def body_rear_centre(z):
    """Rear semicircle centre of the lower body; rear edge interpolated from the drawing."""
    return BODY_REAR - R


BODY_Z0, BODY_Z1 = 2.0, HUB_Z - 2.0     # top buried in the hub, clear of the hub-axis rays


# ---------------------------------------------------------------- parts
def parts():
    hb = FLANGE_L / 2.0 - FLANGE_W / 2.0          # straight half-length of the flange
    fr = FLANGE_W / 2.0
    s = spout_centreline()
    leg = (0.0, -s['d_leg'][0], s['d_leg'][1])    # 3-D direction of the leg (down, forward)
    te = _p(*s['tube_end'])
    hub_profile = [(0.0, CAP_X), (HUB_D / 2 - CHAMFER, CAP_X), (HUB_D / 2, CAP_X + CHAMFER),
                   (HUB_D / 2, GROOVE_X), (HUB_D / 2 - 1.5, GROOVE_X), (HUB_D / 2 - 1.5, GROOVE_X + 1.0),
                   (HUB_D / 2, GROOVE_X + 1.0), (HUB_D / 2, HANDLE_SIDE - CHAMFER),
                   (HUB_D / 2 - CHAMFER, HANDLE_SIDE), (0.0, HANDLE_SIDE)]
    return [
        {'key': 'flange_plate', 'group': 'flange', 'material': 'finish', 'kind': 'extrude',
         'loops': [obround(0.0, FLANGE_CY - hb, FLANGE_CY + hb, fr)], 'z0': 0.0, 'z1': FLANGE_T - CHAMFER},
        {'key': 'flange_chamfer', 'group': 'flange', 'material': 'finish', 'kind': 'loft',
         'sections': [(FLANGE_T - CHAMFER, obround(0.0, FLANGE_CY - hb, FLANGE_CY + hb, fr)),
                      (FLANGE_T, obround(0.0, FLANGE_CY - hb, FLANGE_CY + hb, fr - CHAMFER))]},
        {'key': 'riser_fixed', 'group': 'body', 'material': 'finish', 'kind': 'revolve', 'axis': 'z',
         'origin': (0.0, 0.0, 0.0), 'profile': [(0.0, 1.0), (R, 1.0), (R, SWIVEL_Z), (0.0, SWIVEL_Z)]},
        {'key': 'lower_body', 'group': 'body', 'material': 'finish', 'kind': 'extrude',
         'loops': [obround(0.0, 0.0, body_rear_centre(BODY_Z0), R)], 'z0': BODY_Z0, 'z1': BODY_Z1},
        {'key': 'spout_tube', 'group': 'spout', 'material': 'finish', 'kind': 'sweep',
         'path': spout_path(), 'radius': R},
        {'key': 'spout_rim', 'group': 'spout', 'material': 'finish', 'kind': 'axial',
         'origin': tuple(te[i] - leg[i] * 0.2 for i in range(3)), 'axis': leg, 'length': RIM_LEN + 0.2,
         'r_out': R, 'r_in': AERATOR_D / 2.0},
        {'key': 'aerator_insert', 'group': 'aerator', 'material': 'aerator', 'kind': 'axial',
         'origin': te, 'axis': leg, 'length': RIM_LEN - AERATOR_RECESS, 'r_out': AERATOR_D / 2.0, 'r_in': None},
        {'key': 'valve_hub', 'group': 'hub', 'material': 'finish', 'kind': 'revolve', 'axis': 'x',
         'origin': (0.0, HUB_Y, HUB_Z), 'profile': hub_profile},
        {'key': 'lever_bar', 'group': 'lever', 'material': 'finish', 'kind': 'extrude',
         'loops': [rect(LEVER_X0, HUB_Y - LEVER_W / 2, LEVER_X0 + LEVER_T, HUB_Y + LEVER_W / 2)],
         'z0': HUB_Z + 6.0, 'z1': LEVER_TOP},
        {'key': 'mounting_shank', 'group': 'shank', 'material': 'hardware', 'kind': 'revolve', 'axis': 'z',
         'origin': (0.0, 0.0, 0.0), 'profile': [(0.0, -SHANK_LEN), (SHANK_D / 2, -SHANK_LEN), (SHANK_D / 2, -0.5), (0.0, -0.5)]},
    ]


def groups():
    """Ordered (group key, material, [part keys]). One FreeFormElement per group."""
    order, table = [], {}
    for p in parts():
        if p['group'] not in table:
            order.append(p['group'])
            table[p['group']] = (p['material'], [])
        table[p['group']][1].append(p['key'])
    return [(g, table[g][0], table[g][1]) for g in order]


def expected_groups_per_material():
    out = {}
    for _, mat, _ in groups():
        out[mat] = out.get(mat, 0) + 1
    return out


SHANK_GROUP = 'shank'          # visibility bound to the "Show Mounting Shank" instance parameter


# ---------------------------------------------------------------- measurement rays
def measurement_rays():
    """Rays in mm. measure: span | first_len | count | end | start | mid | none."""
    s = spout_centreline()
    tol = DIM_TOL_IN * MM_PER_IN
    ta = math.tan(math.radians(OUTLET_TILT_DEG))
    leg_u_220 = REACH - (220.0 - OUTLET_HEIGHT) * ta
    leg_u_250 = REACH - (250.0 - OUTLET_HEIGHT) * ta
    run_dz = TUBE_D / math.cos(math.radians(BRIDGE_DEG))
    rays = [
        dict(key='overall_height', a=(0, -s['top_u'], 200), b=(0, -s['top_u'], 400), measure='end', axis=2,
             target=OVERALL_HEIGHT, prov='PUBLISHED'),
        dict(key='outlet_height', a=(0, -REACH, 150), b=(0, -REACH, 260), measure='start', axis=2,
             target=OUTLET_HEIGHT, prov='PUBLISHED', note='first face on the outlet axis = aerator face'),
        dict(key='outlet_leg_axis_at_220', a=(0, -250, 220), b=(0, 50, 220), measure='mid', axis=1,
             target=-leg_u_220, prov='PUBLISHED', note='leg axis position from REACH and the 9 deg tilt; the '
                                                     'first chord along this ray is the leg, the riser is excluded by merge'),
        dict(key='riser_diameter', a=(-50, 0, 140), b=(50, 0, 140), measure='span', target=TUBE_D, prov='PUBLISHED'),
        dict(key='leg_diameter_x', a=(-50, -leg_u_250, 250), b=(50, -leg_u_250, 250), measure='span',
             target=TUBE_D, prov='PUBLISHED'),
        dict(key='run_vertical_section', a=(0, -75, 200), b=(0, -75, 320), measure='span', target=run_dz,
             prov='DRAWING', note='25 mm tube cut vertically at 14.6 deg'),
        dict(key='flange_length', a=(0, -60, 2), b=(0, 60, 2), measure='span', target=FLANGE_L, prov='PUBLISHED'),
        dict(key='flange_width', a=(-60, FLANGE_CY, 2), b=(60, FLANGE_CY, 2), measure='span', target=FLANGE_W,
             prov='PUBLISHED'),
        dict(key='flange_thickness', a=(0, FLANGE_CY + 25, -20), b=(0, FLANGE_CY + 25, 20), measure='span',
             target=FLANGE_T, prov='DRAWING', note='outside the shank and the body'),
        dict(key='body_width', a=(-60, 4, 40), b=(60, 4, 40), measure='span', target=TUBE_D, prov='DRAWING'),
        dict(key='body_rear_at_10', a=(0, -60, 10), b=(0, 60, 10), measure='end', axis=1,
             target=BODY_REAR, prov='USER REVIEW'),
        dict(key='hub_rear', a=(-5, -60, HUB_Z), b=(-5, 80, HUB_Z), measure='end', axis=1, target=HUB_BACK,
             prov='PUBLISHED'),
        dict(key='hub_handle_end', a=(-80, HUB_Y, HUB_Z), b=(100, HUB_Y, HUB_Z), measure='end', axis=0,
             target=HANDLE_SIDE, prov='PUBLISHED'),
        dict(key='hub_cap_face', a=(-80, HUB_Y, HUB_Z), b=(100, HUB_Y, HUB_Z), measure='start', axis=0,
             target=CAP_X, prov='DRAWING'),
        dict(key='hub_diameter', a=(25, HUB_Y, 40), b=(25, HUB_Y, 140), measure='span', target=HUB_D, prov='DRAWING'),
        dict(key='lever_top', a=(LEVER_X0 + LEVER_T / 2, HUB_Y, 120), b=(LEVER_X0 + LEVER_T / 2, HUB_Y, 300),
             measure='end', axis=2, target=LEVER_TOP, prov='PUBLISHED'),
        dict(key='lever_thickness', a=(25, HUB_Y, 150), b=(80, HUB_Y, 150), measure='span', target=LEVER_T,
             prov='USER REVIEW'),
        dict(key='lever_width', a=(LEVER_X0 + LEVER_T / 2, -40, 150), b=(LEVER_X0 + LEVER_T / 2, 60, 150),
             measure='span', target=LEVER_W, prov='USER REVIEW'),
        dict(key='body_rear_at_60', a=(0, -60, 60), b=(0, 60, 60), measure='end', axis=1,
             target=BODY_REAR, prov='USER REVIEW', note='same rear depth as at z = 10: no taper'),
        dict(key='lever_outer_face', a=(25, HUB_Y, 150), b=(80, HUB_Y, 150), measure='end', axis=0,
             target=HANDLE_SIDE, prov='USER REVIEW', note='lever on the far edge of the handle end'),
        dict(key='shank_bottom', a=(0, 0, -150), b=(0, 0, 50), measure='start', axis=2, target=-SHANK_LEN,
             prov='PUBLISHED'),
        dict(key='shank_diameter', a=(-60, 0, -40), b=(60, 0, -40), measure='span', target=SHANK_D, prov='PUBLISHED'),
        dict(key='shank_fits_hole', a=(-60, 0, -40), b=(60, 0, -40), measure='span', target=SHANK_D, prov='PUBLISHED',
             max=HOLE_D, note='shank must pass the published 38 mm hole'),
    ]
    for r in rays:
        r.setdefault('tol', tol)
        r.setdefault('axis', None)
    return rays


HOSTED_KEYS = ['overall_height', 'outlet_height', 'outlet_leg_axis_at_220', 'flange_length', 'hub_handle_end',
               'lever_top', 'shank_bottom']


def bounds_gates():
    """Gates on native-face bounds (curved extremes rays cannot hit reliably)."""
    tol = DIM_TOL_IN * MM_PER_IN
    return [
        dict(key='outer_reach', groups=['spout', 'aerator'], index=1, sign=-1, target=OUTER_REACH, tol=tol,
             prov='PUBLISHED', note='front of the outlet rim = -min Y of spout and aerator'),
        dict(key='overall_top', groups=None, index=5, sign=1, target=OVERALL_HEIGHT, tol=tol, prov='PUBLISHED'),
        dict(key='handle_side_extent', groups=None, index=3, sign=1, target=HANDLE_SIDE, tol=tol, prov='PUBLISHED'),
        dict(key='shank_depth', groups=None, index=2, sign=-1, target=SHANK_LEN, tol=tol, prov='PUBLISHED'),
    ]


def bounds_value(gate, group_bounds):
    keys = gate['groups'] or list(group_bounds.keys())
    vals = [group_bounds[k][gate['index']] for k in keys if k in group_bounds]
    if len(vals) != len(keys):
        return None
    v = min(vals) if gate['index'] < 3 else max(vals)
    return gate['sign'] * v


def measure(ray, segments):
    """Re-derivable reduction of raw segments [(p_from, p_to)] (mm) to one number."""
    a, b = ray['a'], ray['b']
    d = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(c * c for c in d))
    u = [c / n for c in d]

    def t(p):
        return sum((p[i] - a[i]) * u[i] for i in range(3))
    iv = sorted(tuple(sorted((t(s[0]), t(s[1])))) for s in segments)
    merged = []
    for lo, hi in iv:
        if merged and ray.get('merge', True) and lo <= merged[-1][1] + 1e-3:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    m = ray['measure']
    if m == 'none' or m == 'count':
        return float(len(merged))
    if not merged:
        return None
    if m == 'span':
        return merged[-1][1] - merged[0][0]
    if m == 'first_len':
        return merged[0][1] - merged[0][0]
    if m == 'end':
        return a[ray['axis']] + merged[-1][1] * u[ray['axis']]
    if m == 'start':
        return a[ray['axis']] + merged[0][0] * u[ray['axis']]
    if m == 'mid':
        lo, hi = merged[0]
        return a[ray['axis']] + (lo + hi) / 2.0 * u[ray['axis']]
    raise ValueError(m)


def ray_passes(ray, value):
    if value is None or abs(value - ray['target']) > ray['tol'] + 1e-9:
        return False
    return 'max' not in ray or value < ray['max']


# ---------------------------------------------------------------- offline sanity
def _poly(segs):
    pts = []
    for s in segs:
        pts.append(s[1])
        if s[0] == 'A':
            pts.append(s[3])
    return pts


def signed_area(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                     for i in range(len(pts)))


def _dist(p, q):
    return math.sqrt(sum((p[i] - q[i]) ** 2 for i in range(len(p))))


def check_profiles():
    """Closed, CCW, tangent-continuous sweep, no edge below MIN_EDGE_IN. Returns problems."""
    problems = []
    min_mm = MIN_EDGE_IN * MM_PER_IN
    for p in parts():
        loops = []
        if p['kind'] == 'extrude':
            loops = p['loops']
        elif p['kind'] == 'loft':
            loops = [sec[1] for sec in p['sections']]
            zs = [sec[0] for sec in p['sections']]
            if any(zs[i + 1] - zs[i] < min_mm for i in range(len(zs) - 1)):
                problems.append('%s: loft sections closer than the floor' % p['key'])
            if len(set(len(lp) for lp in loops)) != 1:
                problems.append('%s: loft sections differ in curve count' % p['key'])
        for li, segs in enumerate(loops):
            for i, s in enumerate(segs):
                nxt = segs[(i + 1) % len(segs)]
                if _dist(s[2], nxt[1]) > 1e-6:
                    problems.append('%s loop %d: open between segments %d and %d' % (p['key'], li, i, i + 1))
                if _dist(s[1], s[2]) < min_mm:
                    problems.append('%s loop %d segment %d shorter than %.3f mm' % (p['key'], li, i, min_mm))
            if signed_area(_poly(segs)) <= 0:
                problems.append('%s loop %d: not CCW' % (p['key'], li))
        if p['kind'] == 'revolve':
            pts = p['profile']
            if signed_area(pts) <= 0:
                problems.append('%s: revolve profile not CCW' % p['key'])
            if min(q[0] for q in pts) < 0:
                problems.append('%s: negative radius' % p['key'])
            for i in range(len(pts)):
                if _dist(pts[i], pts[(i + 1) % len(pts)]) < min_mm:
                    problems.append('%s: revolve edge %d below floor' % (p['key'], i))
        if p['kind'] == 'sweep':
            path = p['path']
            if BEND_R <= p['radius'] * 1.2:
                problems.append('%s: bend radius %.1f too tight for tube radius %.1f' % (p['key'], BEND_R, p['radius']))
            for i in range(len(path) - 1):
                if _dist(path[i][2], path[i + 1][1]) > 1e-6:
                    problems.append('%s: path gap after segment %d' % (p['key'], i))
                if _dist(path[i][1], path[i][2]) < min_mm:
                    problems.append('%s: path segment %d below floor' % (p['key'], i))
            for i in range(len(path) - 1):
                t_out = _tangent(path[i], end=True)
                t_in = _tangent(path[i + 1], end=False)
                if sum(t_out[k] * t_in[k] for k in range(3)) < 1 - 1e-6:
                    problems.append('%s: path not tangent-continuous at joint %d' % (p['key'], i))
    s = spout_centreline()
    if abs(s['top_z'] - OVERALL_HEIGHT) > 1e-3:
        problems.append('spout top %.3f mm, expected %.3f' % (s['top_z'], OVERALL_HEIGHT))
    if SHANK_D >= HOLE_D:
        problems.append('shank does not pass the published hole')
    if LEVER_X0 < GROOVE_X + 1.0 or LEVER_X0 + LEVER_T > HANDLE_SIDE + 1e-9:
        problems.append('lever bar is not on the turning handle end')
    return problems


def _tangent(seg, end):
    if seg[0] == 'L':
        return _unit(tuple(seg[2][i] - seg[1][i] for i in range(3)))
    # arc through start, end and mid: centre from the circumcircle in the YZ plane (x = 0)
    p0, p1, pm = seg[1], seg[2], seg[3]
    c = _circumcentre((p0[1], p0[2]), (pm[1], pm[2]), (p1[1], p1[2]))
    p = p1 if end else p0
    rad = (p[1] - c[0], p[2] - c[1])
    t = (-rad[1], rad[0])
    other = pm
    if (other[1] - p[1]) * t[0] + (other[2] - p[2]) * t[1] > 0:
        t = (-t[0], -t[1])
    if not end:
        t = (-t[0], -t[1])
    return _unit((0.0, t[0], t[1]))


def _circumcentre(a, b, c):
    d = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
    ux = ((a[0] ** 2 + a[1] ** 2) * (b[1] - c[1]) + (b[0] ** 2 + b[1] ** 2) * (c[1] - a[1]) +
          (c[0] ** 2 + c[1] ** 2) * (a[1] - b[1])) / d
    uy = ((a[0] ** 2 + a[1] ** 2) * (c[0] - b[0]) + (b[0] ** 2 + b[1] ** 2) * (a[0] - c[0]) +
          (c[0] ** 2 + c[1] ** 2) * (b[0] - a[0])) / d
    return (ux, uy)


def outer_reach_estimate():
    s = spout_centreline()
    a = math.radians(OUTLET_TILT_DEG)
    return s['rim'][0] + R * math.cos(a)


if __name__ == '__main__':
    probs = check_profiles()
    s = spout_centreline()
    print('parts: %d, groups: %d, rays: %d' % (len(parts()), len(groups()), len(measurement_rays())))
    print('groups per material: %r' % expected_groups_per_material())
    print('spout: run intercept %.2f, corner1 %r, corner2 (%.2f, %.2f), top %.3f at u %.2f, outer reach %.2f'
          % (s['run_intercept'], s['corner1'], s['corner2'][0], s['corner2'][1], s['top_z'], s['top_u'],
             outer_reach_estimate()))
    if probs:
        print('PROFILE PROBLEMS:')
        for x in probs:
            print('  ' + x)
        raise SystemExit(1)
    print('offline sanity: loops closed and CCW, sweep tangent-continuous, every edge >= %.3f in' % MIN_EDGE_IN)
