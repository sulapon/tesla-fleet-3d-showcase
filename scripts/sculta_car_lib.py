"""Shared Python helpers for generating high-detail, watertight Sculta vehicle scripts."""
import math
import json
import subprocess
import struct
from pathlib import Path


def f(v):
    return f"{v:.2f}"


def pt2(x, y):
    return f"({f(x)}, {f(y)})"


def pt3(x, y, z):
    return f"({f(x)}, {f(y)}, {f(z)})"


def poly2(pts):
    return "[" + ", ".join(pt2(x, y) for x, y in pts) + "]"


def poly3(pts):
    return "[" + ", ".join(pt3(x, y, z) for x, y, z in pts) + "]"


def lerp(a, b, t):
    return a + (b - a) * t


def interp_curve(stations, x):
    """Linearly interpolate value tuple at coordinate x from sorted [(x, vals...), ...]."""
    if x <= stations[0][0]:
        return stations[0][1:]
    if x >= stations[-1][0]:
        return stations[-1][1:]
    for i in range(len(stations) - 1):
        x0 = stations[i][0]
        x1 = stations[i + 1][0]
        if x0 <= x <= x1:
            t = (x - x0) / max(1e-9, x1 - x0)
            v0 = stations[i][1:]
            v1 = stations[i + 1][1:]
            return tuple(lerp(a, b, t) for a, b in zip(v0, v1))
    return stations[-1][1:]


def make_cross_section_2d(y_bot, z_bot, y_mid, z_mid, y_belt, z_belt, y_top, z_top, crown=0.0, bot_chamf=55.0):
    """Return closed counter-clockwise Y-Z profile mapped to (-z, y) for loft() | rot(0,90,0).
    In loft() | rot(0,90,0), local (u, v, s) -> world (s, v, -u), so u = -z_car, v = y_car.
    Symmetric about y=0, going around from bottom center -> right (+y) -> top -> left (-y) -> bottom.
    """
    pts_yz = [
        (0.0, z_bot),
        (y_bot - bot_chamf, z_bot + 10.0),
        (y_bot, z_bot + bot_chamf),
        (y_mid, z_mid),
        (y_belt, z_belt),
        (y_top, z_top),
    ]
    if crown > 0.5:
        pts_yz.append((y_top * 0.45, z_top + crown * 0.85))
        pts_yz.append((0.0, z_top + crown))
        pts_yz.append((-y_top * 0.45, z_top + crown * 0.85))
    else:
        pts_yz.append((0.0, z_top))
    pts_yz.extend([
        (-y_top, z_top),
        (-y_belt, z_belt),
        (-y_mid, z_mid),
        (-y_bot, z_bot + bot_chamf),
        (-y_bot + bot_chamf, z_bot + 10.0),
    ])
    # Convert (y, z) -> (u=-z, v=y)
    return [(-z, y) for (y, z) in pts_yz]


def side_ring_2d(z_bot, z_mid, z_belt, y_in, y_bot, y_mid, y_belt):
    """Single-side closed profile in (y, z) -> (-z, y) for sculpted side door/fender/quarter lofts."""
    pts = [
        (y_in, z_bot),
        (y_bot, z_bot + 18.0),
        (y_mid, z_mid),
        (y_belt, z_belt),
        (y_in, z_belt + 6.0),
    ]
    return [(-z, y) for (y, z) in pts]


def loft_expr(sections):
    """sections = [(x_car, [(u, v), ...]), ...]; returns Sculta loft() | rot(0,90,0) string."""
    parts = [f"({f(xc)}, {poly2(ring)})" for xc, ring in sections]
    return "loft([\n  " + ",\n  ".join(parts) + "\n]) | rot(0, 90, 0)"


def sheet_expr(grid, t=14.0):
    rows = [poly3(row) for row in grid]
    return f"sheet([{', '.join(rows)}], t={f(t)})"


def beam_expr(p0, p1, w, h):
    """Create watertight rectangular bar connecting 3D points p0 and p1."""
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    dz = p1[2] - p0[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    mx, my, mz = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, (p0[2] + p1[2]) * 0.5
    # Box of length L along X, rotate by yaw around Z then pitch around Y.
    # For vector (dx, dy, dz): yaw = atan2(dy, dx), horiz = hypot(dx, dy), pitch = -atan2(dz, horiz)
    horiz = math.hypot(dx, dy)
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = -math.degrees(math.atan2(dz, horiz))
    return f"box({f(L)}, {f(w)}, {f(h)}) | rot(0, {f(pitch)}, {f(yaw)}) | move({f(mx)}, {f(my)}, {f(mz)})"


def cyl_between_expr(p0, p1, r, segs=16):
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    dz = p1[2] - p0[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    mx, my, mz = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, (p0[2] + p1[2]) * 0.5
    horiz = math.hypot(dx, dy)
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = -math.degrees(math.atan2(dz, horiz))
    return f"cyl({f(r)}, {f(L)}, segs={segs}, axis=x) | rot(0, {f(pitch)}, {f(yaw)}) | move({f(mx)}, {f(my)}, {f(mz)})"


def tire_rim_expr(r_tire, w_tire, r_rim, spoke_count=10, rim_w=None, lug_count=5, pcd=114.3, hub_r=32.0, offset_y=28.0, outer_side=1):
    """Build detailed tire + multi-spoke alloy rim + lug nuts + valve stem centered at (0,0,0), axis=Y.
    outer_side=+1 means outer wheel face faces +Y (left side of car); rotate 180 deg around Z for right side.
    """
    if rim_w is None:
        rim_w = w_tire * 0.86
    hw = w_tire * 0.5
    sh = r_tire - 12.0
    sw_r = r_rim + (r_tire - r_rim) * 0.48
    # Revolve profile (r, z_axial) around Z then rot(90,0,0) -> axis=Y!
    prof = [
        (r_rim - 4.0, -hw + 14.0),
        (sw_r, -hw - 2.0),
        (sh, -hw + 8.0),
        (r_tire - 2.0, -hw + 32.0),
        (r_tire, -hw + 62.0),
        (r_tire, hw - 62.0),
        (r_tire - 2.0, hw - 32.0),
        (sh, hw - 8.0),
        (sw_r, hw + 2.0),
        (r_rim - 4.0, hw - 14.0),
        (r_rim - 14.0, hw - 22.0),
        (r_rim - 14.0, -hw + 22.0),
    ]
    pts_str = ", ".join(f"({f(rr)}, {f(zz)})" for rr, zz in prof)
    # Tread grooves (3 circumferential shoulder cuts simulated by ribs on outer surface)
    tread_r = r_tire
    grooves = []
    for yy in (-hw * 0.48, 0.0, hw * 0.48):
        grooves.append(f"cyl({f(tread_r + 3.0)}, 10, segs=48, axis=y) | cut(cyl({f(tread_r - 5.5)}, 14, segs=48, axis=y)) | move(0, {f(yy)}, 0)")
    tire = f"(revolve([{pts_str}], segs=48) | rot(90, 0, 0) | cut(union([{', '.join(grooves)}])) | mat(\"rubber\", color=rubber_c, metallic=0.0, roughness=0.88))"

    # Rim barrel + spokes + hub + lug nuts + valve stem
    hrim = rim_w * 0.5
    s_y = outer_side * offset_y
    spokes = []
    spoke_len = r_rim - 34.0
    for i in range(spoke_count):
        ang = i * (360.0 / spoke_count)
        spokes.append(f"box({f(spoke_len)}, 22, 26) | bevel(all, 4, segs=1) | move({f(spoke_len * 0.5 + 28.0)}, {f(s_y)}, 0) | rot(0, {f(ang)}, 0)")
    lug_r = pcd * 0.5
    lugs = []
    for i in range(lug_count):
        a = math.radians(i * 360.0 / lug_count)
        lx = lug_r * math.sin(a)
        lz = lug_r * math.cos(a)
        lugs.append(f"cyl(10.5, 22, segs=6, axis=y) | move({f(lx)}, {f(outer_side * (hrim - 26.0))}, {f(lz)})")
    valve = f"cyl(5.5, 24, segs=8, axis=y) | move(0, {f(outer_side * (hrim - 20.0))}, {f(r_rim - 26.0)})"
    rim_barrel = f"(pipe({f(r_rim + 3.0)}, {f(r_rim - 18.0)}, {f(rim_w)}, segs=40) | rot(90, 0, 0))"
    hub_cyl = f"(cyl({f(hub_r + 36.0)}, 42, segs=24, axis=y) | move(0, {f(s_y)}, 0))"
    cap_cyl = f"(cyl({f(hub_r)}, 56, segs=20, axis=y) | move(0, {f(s_y + outer_side * 12.0)}, 0))"
    rim = f"({rim_barrel} | add(union([{', '.join(spokes)}])) | add({hub_cyl}) | add(union([{', '.join(lugs)}])) | add({valve}) | mat(\"rim\", color=rim_c, metallic=0.80, roughness=0.26)) | add({cap_cyl} | mat(\"trim\", color=trim_c, metallic=0.35, roughness=0.32))"
    return f"({tire} | add({rim}))"


def aero_cover_expr(r_rim, blade_count=7, outer_y=0.0):
    """Detachable sculpted aerodynamic wheel cover centered at (0, outer_y, 0), axis=Y."""
    blades = []
    for i in range(blade_count):
        ang = i * (360.0 / blade_count)
        blades.append(f"box({f(r_rim * 0.96)}, 16, {f(max(36, 290 / blade_count))}) | bevel(sharp, 3, segs=1) | move({f(r_rim * 0.48)}, 0, 0) | rot(0, {f(ang + 8.0)}, 0)")
    ring = f"(pipe({f(r_rim + 6.0)}, {f(r_rim - 30.0)}, 18, segs=42) | rot(90, 0, 0))"
    disc = f"(cyl({f(r_rim - 16.0)}, 12, segs={blade_count * 3}, axis=y) | bevel(sharp, 3, segs=1))"
    cap = f"(cyl(58, 28, segs=20, axis=y) | move(0, 6, 0))"
    return f"(({disc} | add(union([{', '.join(blades)}])) | add({ring}) | add({cap})) | mat(\"aero_cover\", color=aero_c, metallic=0.46, roughness=0.36))"


def battery_cells_expr(modules, cell_r, cell_h, z0, pitch_x, pitch_y, mat_name="cell_silver", name="cell_inst", group="powertrain/battery_cells"):
    """Generate staggered honeycomb cell positions across modules=[(x_min,x_max,y_min,y_max), ...]."""
    pts = []
    for xm0, xm1, ym0, ym1 in modules:
        row = 0
        yy = ym0
        while yy <= ym1 + 1e-3:
            off = pitch_x * 0.5 if (row % 2 == 1) else 0.0
            xx = xm0 + off
            while xx <= xm1 + 1e-3:
                pts.append((round(xx, 1), round(yy, 1), 0.0))
                xx += pitch_x
            yy += pitch_y
            row += 1
    # Cap <= 512 items per Sculta inst() call!
    if len(pts) > 480:
        step = math.ceil(len(pts) / 480)
        pts = pts[::step]
    proto = f'cyl({f(cell_r)}, {f(cell_h)}, segs=10, z0={f(z0)}) | mat("{mat_name}", color=(0.76, 0.81, 0.88), metallic=0.92, roughness=0.22)'
    pts_str = ", ".join(f"({x},{y},0)" for x, y, _ in pts)
    return f'_cell_proto = {proto}\n_cell_pts = [{pts_str}]\n{name}s = inst(_cell_proto, at=_cell_pts, group="{group}", name="{name}")', len(pts)


class CarBuilder:
    def __init__(self, header_comment):
        self.lines = [header_comment.strip(), 'units("mm")', ""]
        self.parts = {}

    def raw(self, s):
        self.lines.append(s)

    def part(self, key, expr, zh, en, cat, src, desc, mat_desc):
        self.lines.append(f"{key} = {expr}")
        self.parts[key] = {
            "zh": zh,
            "en": en,
            "cat": cat,
            "src": src,
            "desc": desc,
            "mat": mat_desc,
        }

    def inst_part(self, key, sculta_code, zh, en, cat, src, desc, mat_desc):
        self.lines.append(sculta_code)
        self.parts[key] = {
            "zh": zh,
            "en": en,
            "cat": cat,
            "src": src,
            "desc": desc,
            "mat": mat_desc,
        }

    def write(self, sculta_path, parts_json_path):
        Path(sculta_path).write_text("\n".join(self.lines) + "\n", encoding="utf-8")
        Path(parts_json_path).write_text(json.dumps(self.parts, ensure_ascii=False, indent=2), encoding="utf-8")


def eval_and_audit_sculta(sculta_path, glb_path, png_path, svg_path, expected_parts, cell_prefix=None):
    """Run sculta eval --strict --critique --scene and verify GLB bbox, parts parity, materials."""
    cmd = [
        "sculta", "eval", "--strict", "--critique", "--scene",
        "--out", str(glb_path),
        "--render", str(png_path),
        "--draw", str(svg_path),
        str(sculta_path),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("SCULTA FAILED:", r.returncode)
        print("STDOUT:", r.stdout[-2000:])
        print("STDERR:", r.stderr[-2000:])
        raise SystemExit(1)

    out_lines = r.stdout.splitlines()
    summary = out_lines[0] if out_lines else ""
    wt_bad = [l for l in out_lines if "WT=" in l and "WT=ok" not in l]
    nm_bad = [l for l in out_lines if "NM=" in l and "NM=0" not in l]
    print(f"[SCULTA] {Path(sculta_path).name}: {summary} | wt_bad={len(wt_bad)} nm_bad={len(nm_bad)}")
    if wt_bad or nm_bad:
        for l in (wt_bad + nm_bad)[:10]:
            print("  BAD:", l)
        raise SystemExit(1)

    # Parse GLB JSON chunk
    b = Path(glb_path).read_bytes()
    jlen = struct.unpack("<I", b[12:16])[0]
    g = json.loads(b[20:20 + jlen].decode("utf-8"))
    nodes = g.get("nodes", [])
    node_names = [n.get("name", "") for n in nodes]
    cell_nodes = [n for n in node_names if cell_prefix and n.startswith(cell_prefix)]
    part_nodes = [n for n in node_names if not (cell_prefix and n.startswith(cell_prefix)) and n]

    # Compute world bbox across all meshes (glTF Y-up: x=len, y=height, z=-width)
    accs = g.get("accessors", [])
    meshes = g.get("meshes", [])
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    mats = g.get("materials", [])
    def _qrot(v, q):
        qx, qy, qz, qw = q
        vx, vy, vz = v
        tx = 2.0 * (qy * vz - qz * vy)
        ty = 2.0 * (qz * vx - qx * vz)
        tz = 2.0 * (qx * vy - qy * vx)
        return (vx + qw * tx + (qy * tz - qz * ty),
                vy + qw * ty + (qz * tx - qx * tz),
                vz + qw * tz + (qx * ty - qy * tx))

    for n in nodes:
        mi = n.get("mesh")
        if mi is None:
            continue
        t = n.get("translation", [0, 0, 0])
        q = n.get("rotation", [0, 0, 0, 1])
        s = n.get("scale", [1, 1, 1])
        for p in meshes[mi].get("primitives", []):
            pi = p["attributes"].get("POSITION")
            if pi is None:
                continue
            a = accs[pi]
            xs = (a["min"][0] * s[0], a["max"][0] * s[0])
            ys = (a["min"][1] * s[1], a["max"][1] * s[1])
            zs = (a["min"][2] * s[2], a["max"][2] * s[2])
            for cx in xs:
                for cy in ys:
                    for cz in zs:
                        rx, ry, rz = _qrot((cx, cy, cz), q)
                        pt = (rx + t[0], ry + t[1], rz + t[2])
                        for i in range(3):
                            mn[i] = min(mn[i], pt[i])
                            mx[i] = max(mx[i], pt[i])

    # Part parity check
    exp_set = set(expected_parts.keys())
    if cell_prefix:
        exp_no_cell = {k for k in exp_set if not k.startswith(cell_prefix.replace("cell_", "cells_"))}
        # Allow explicit cells_ key matched by cell_nodes
        cell_key = [k for k in exp_set if k.startswith("cells_")]
        exp_check = exp_set - set(cell_key)
    else:
        exp_check = exp_set
        cell_key = []

    missing_in_glb = sorted(exp_check - set(part_nodes))
    extra_in_glb = sorted(set(part_nodes) - exp_check)
    blend_mats = [m.get("name") for m in mats if m.get("alphaMode") == "BLEND"]
    emis_mats = [m.get("name") for m in mats if any(v > 0.01 for v in m.get("emissiveFactor", [0, 0, 0]))]

    print(
        f"[GLB] {Path(glb_path).name}: raw={len(b):,} B | parts={len(part_nodes)} + cells={len(cell_nodes)} | "
        f"L={(mx[0]-mn[0])*1000:.1f} x W={(mx[2]-mn[2])*1000:.1f} x H={(mx[1]-mn[1])*1000:.1f} mm | "
        f"Ymin={mn[1]*1000:.2f} mm | X=[{mn[0]*1000:.1f},{mx[0]*1000:.1f}] | "
        f"Z=[{mn[2]*1000:.1f},{mx[2]*1000:.1f}]"
    )
    print(f"  BLEND glass mats: {blend_mats}")
    print(f"  Emissive mats: {emis_mats}")
    print(f"  Parity: missing_in_glb={missing_in_glb} extra_in_glb={extra_in_glb}")
    if missing_in_glb:
        raise RuntimeError(f"Parts missing in GLB: {missing_in_glb}")
    return {
        "raw_bytes": len(b),
        "length_mm": round((mx[0] - mn[0]) * 1000, 1),
        "width_mm": round((mx[2] - mn[2]) * 1000, 1),
        "height_mm": round((mx[1] - mn[1]) * 1000, 1),
        "ymin_mm": round(mn[1] * 1000, 2),
        "part_count": len(part_nodes) + (1 if cell_nodes else 0),
        "cell_count": len(cell_nodes),
        "extra_in_glb": extra_in_glb,
    }
