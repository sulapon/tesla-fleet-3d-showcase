#!/usr/bin/env python3
"""Generate src/vehicles_data.js and src/vehicles_meta.json from the 4 verified GLBs + part JSONs."""
import base64
import json
import struct
from pathlib import Path

ROOT = Path("/home/ken/桌面/專案作品/Tesla_全車系3D展示_20261223")
MODELS = ROOT / "models"
SCRIPTS = ROOT / "scripts"
SRC = ROOT / "src"
SRC.mkdir(parents=True, exist_ok=True)


def qrot(v, q):
    qx, qy, qz, qw = q
    vx, vy, vz = v
    tx = 2.0 * (qy * vz - qz * vy)
    ty = 2.0 * (qz * vx - qx * vz)
    tz = 2.0 * (qx * vy - qy * vx)
    return (
        vx + qw * tx + (qy * tz - qz * ty),
        vy + qw * ty + (qz * tx - qx * tz),
        vz + qw * tz + (qx * ty - qy * tx),
    )


def glb_info(path: Path):
    b = path.read_bytes()
    clen = struct.unpack("<I", b[12:16])[0]
    g = json.loads(b[20 : 20 + clen])
    accs, meshes = g["accessors"], g["meshes"]
    boxes = {}
    cell_count = 0
    for n in g.get("nodes", []):
        nm = n.get("name", "")
        if nm.startswith("cell_"):
            cell_count += 1
            continue
        mi = n.get("mesh")
        if mi is None or not nm:
            continue
        t = n.get("translation", [0, 0, 0])
        q = n.get("rotation", [0, 0, 0, 1])
        s = n.get("scale", [1, 1, 1])
        mn = [1e9, 1e9, 1e9]
        mx = [-1e9, -1e9, -1e9]
        for p in meshes[mi].get("primitives", []):
            pi = p["attributes"].get("POSITION")
            if pi is None:
                continue
            a = accs[pi]
            for cx in (a["min"][0] * s[0], a["max"][0] * s[0]):
                for cy in (a["min"][1] * s[1], a["max"][1] * s[1]):
                    for cz in (a["min"][2] * s[2], a["max"][2] * s[2]):
                        rx, ry, rz = qrot((cx, cy, cz), q)
                        for i, val in enumerate((rx + t[0], ry + t[1], rz + t[2])):
                            if val < mn[i]:
                                mn[i] = val
                            if val > mx[i]:
                                mx[i] = val
        boxes[nm] = {"min": [round(x, 4) for x in mn], "max": [round(x, 4) for x in mx]}
    return b, boxes, cell_count


SPECS = [
    {
        "id": "cybertruck",
        "short": "Cybertruck",
        "name": "Tesla Cybertruck Cyberbeast",
        "subtitle": "30X 不鏽鋼外骨骼 · 6 段氣壓懸吊與後輪轉向",
        "tag": "旗艦皮卡",
        "glb": "cybertruck.glb",
        "parts_json": "ct_parts.json",
        "cell_node": "cells_4680",
        "cell_prefix": "cell_",
        "accent": "#22d3ee",
        "dims": {
            "長 × 寬 × 高": "5,683 × 2,032 (含鏡 2,413) × 1,794 mm",
            "軸距": "3,635 mm",
            "輪胎外徑": "878.5 mm（285/65R20）",
            "氣壓懸吊": "6 段可調（Entry–Extract）",
            "電池架構": "4680 圓柱電芯（384 實例示意）",
            "特色機構": "電動捲簾 / 尾門平放 / 前後反向轉向 / 7刃輪蓋",
        },
        "doors_angle_deg": 62,
        "rear_door_type": "standard",
        "frunk_angle_deg": 52,
        "rear_open": {"part": "tailgate", "type": "tailgate", "angle_deg": 90, "tonneau": "tonneau_cover"},
        "rear_steer_ratio": -10.0 / 24.0,
        "air_suspension": True,
        "brushed_stainless": True,
        "susp_modes": [
            {"id": "entry", "label": "Entry", "zh": "上下車", "dy": -0.055, "angles": "25.0° / 13.0° / 14.4°"},
            {"id": "low", "label": "Low", "zh": "高速低趴", "dy": -0.032, "angles": "26.6° / 14.3° / 16.0°"},
            {"id": "medium", "label": "Medium", "zh": "標準高度", "dy": 0.0, "angles": "29.5° / 16.5° / 18.8°"},
            {"id": "high", "label": "High", "zh": "高離地", "dy": 0.050, "angles": "33.5° / 19.6° / 22.0°"},
            {"id": "very_high", "label": "Very High", "zh": "極高越野", "dy": 0.100, "angles": "36.8° / 22.9° / 25.0°"},
            {"id": "extract", "label": "Extract", "zh": "脫困模式", "dy": 0.150, "angles": "39.9° / 26.0° / 27.6°"},
        ],
    },
    {
        "id": "modely",
        "short": "Model Y",
        "name": "Tesla Model Y Juniper (2025+)",
        "subtitle": "全球銷量冠軍純電 SUV · 貫穿式頭尾燈改款",
        "tag": "SUV",
        "glb": "modely.glb",
        "parts_json": "my_parts.json",
        "cell_node": "cells_2170",
        "cell_prefix": "cell_",
        "accent": "#38bdf8",
        "dims": {
            "長 × 寬 × 高": "4,800 × 1,920 (含鏡 2,121) × 1,646 mm",
            "軸距": "2,890 mm",
            "輪胎 / 輪圈": "19–20 吋低風阻蓋",
            "風阻係數": "Cd 0.22",
            "電池架構": "2170 圓柱電芯（176 實例示意）",
            "特色機構": "四門 / 前備箱 / 電動掀背尾門 / 氣動輪蓋",
        },
        "doors_angle_deg": 60,
        "rear_door_type": "standard",
        "frunk_angle_deg": 52,
        "rear_open": {"part": "liftgate", "type": "liftgate", "angle_deg": 68},
        "rear_steer_ratio": 0.0,
        "air_suspension": False,
        "brushed_stainless": False,
    },
    {
        "id": "modelx",
        "short": "Model X",
        "name": "Tesla Model X Plaid",
        "subtitle": "旗艦三馬達 SUV · 雙節鷹翼門",
        "tag": "鷹翼門",
        "glb": "modelx.glb",
        "parts_json": "mx_parts.json",
        "cell_node": "cells_18650",
        "cell_prefix": "cell_",
        "accent": "#a78bfa",
        "dims": {
            "長 × 寬 × 高": "5,090 × 1,999 (含鏡 2,263) × 1,689 mm",
            "軸距": "2,965 mm",
            "輪胎 / 輪圈": "20 吋寬體氣動輪蓋",
            "風阻係數": "Cd 0.24",
            "電池架構": "18650 圓柱電芯（265 實例示意）",
            "特色機構": "雙節鷹翼門 / 前門 / 前備箱 / 電動尾門 / Yoke",
        },
        "doors_angle_deg": 60,
        "rear_door_type": "falcon",
        "frunk_angle_deg": 52,
        "rear_open": {"part": "liftgate", "type": "liftgate", "angle_deg": 66},
        "rear_steer_ratio": 0.0,
        "air_suspension": False,
        "brushed_stainless": False,
    },
    {
        "id": "model3",
        "short": "Model 3",
        "name": "Tesla Model 3 Highland (v2 升級版)",
        "subtitle": "高效率純電房車 · 低趴空氣力學改款",
        "tag": "房車",
        "glb": "model3.glb",
        "parts_json": "m3_parts.json",
        "cell_node": "cells_2170",
        "cell_prefix": "cell_",
        "accent": "#f43f5e",
        "dims": {
            "長 × 寬 × 高": "4,761 × 1,848 (含鏡 2,081) × 1,462 mm",
            "軸距": "2,875 mm",
            "輪胎 / 輪圈": "18–19 吋氣動輪蓋",
            "風阻係數": "Cd 0.219",
            "電池架構": "2170 圓柱電芯（144 實例示意）",
            "特色機構": "四門 / 前備箱 / 行李廂蓋 / 氣動輪蓋",
        },
        "doors_angle_deg": 60,
        "rear_door_type": "standard",
        "frunk_angle_deg": 52,
        "rear_open": {"part": "trunk_lid", "type": "trunk", "angle_deg": 58},
        "rear_steer_ratio": 0.0,
        "air_suspension": False,
        "brushed_stainless": False,
    },
]

vehicles_meta = []
vehicles_b64 = {}

for spec in SPECS:
    glb_path = MODELS / spec["glb"]
    parts_path = SCRIPTS / spec["parts_json"]
    raw, boxes, cell_count = glb_info(glb_path)
    parts = json.loads(parts_path.read_text(encoding="utf-8"))

    # Compute summary counts
    src_counts = {"official": 0, "teardown": 0, "est": 0}
    for meta in parts.values():
        s = meta.get("src", "est")
        src_counts[s] = src_counts.get(s, 0) + 1

    # Compute overall bbox excluding internal cell nodes
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    for bb in boxes.values():
        for i in range(3):
            mn[i] = min(mn[i], bb["min"][i])
            mx[i] = max(mx[i], bb["max"][i])

    entry = dict(spec)
    entry.pop("glb")
    entry.pop("parts_json")
    entry["part_count"] = len(parts)
    entry["cell_count"] = cell_count
    entry["raw_bytes"] = len(raw)
    entry["src_counts"] = src_counts
    entry["overall_size_mm"] = [round((mx[i] - mn[i]) * 1000, 1) for i in range(3)]
    entry["parts"] = parts
    entry["boxes"] = boxes
    vehicles_meta.append(entry)
    vehicles_b64[spec["id"]] = base64.b64encode(raw).decode("ascii")
    print(f"[{spec['id']}] raw={len(raw):,} B | parts={len(parts)} | cells={cell_count} | src={src_counts} | size_mm={entry['overall_size_mm']}")

# Write JS module
lines = [
    "// Auto-generated by scripts/build_data.py — do not edit manually",
    f"export const VEHICLES_META = {json.dumps(vehicles_meta, ensure_ascii=False)};",
    f"export const VEHICLES_B64 = {json.dumps(vehicles_b64)};",
]
(SRC / "vehicles_data.js").write_text("\n".join(lines), encoding="utf-8")
print(f"Wrote {SRC / 'vehicles_data.js'} ({(SRC / 'vehicles_data.js').stat().st_size:,} bytes)")
