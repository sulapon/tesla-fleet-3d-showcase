#!/usr/bin/env python3
"""Generate Tesla Model Y Juniper (2025+ Long Range AWD, 5-Seat) Sculta model + metadata."""
import json
import math
from pathlib import Path
from sculta_car_lib import (
    CarBuilder, f, pt2, pt3, poly2, poly3, interp_curve,
    make_cross_section_2d, side_ring_2d, loft_expr, sheet_expr,
    beam_expr, cyl_between_expr, tire_rim_expr, aero_cover_expr,
    battery_cells_expr, eval_and_audit_sculta,
)

# Official Tesla Owner's Manual (tesla.cn) — Model Y Premium (Juniper 2025+ 5-Seat)
LEN = 4797.0
X_F = LEN * 0.5          # +2398.5
X_R = -LEN * 0.5         # -2398.5
FRONT_OH = 896.0
WHEELBASE = 2890.0
REAR_OH = 1011.0         # 896 + 2890 + 1011 = 4797.0 exact!
X_FA = X_F - FRONT_OH    # +1502.5
X_RA = X_FA - WHEELBASE  # -1387.5

W_BODY = 1920.0          # excl mirrors -> ±960.0
W_FOLD = 1982.0          # folded mirrors -> ±991.0
W_EXT = 2129.0           # extended mirrors -> ±1064.5
Y_BODY = W_BODY * 0.5    # 960.0
Y_EXT = W_EXT * 0.5      # 1064.5
TRACK = 1636.0
Y_WHEEL = TRACK * 0.5    # 818.0

H_UNLADEN = 1624.0
GC_UNLADEN = 167.0
GC_LADEN = 138.0

# Tire 255/45R19 (19x9.5J ET45, 5x114.3, CB 64.1)
W_TIRE = 255.0
R_RIM = 19 * 25.4 * 0.5  # 241.3
R_TIRE = R_RIM + W_TIRE * 0.45  # 356.05 -> OD = 712.1 mm exact!
Z_WHEEL = R_TIRE

# Body profile envelope (X -> belt_z, roof_z, roof_y, body_half_w)
BELT_CURVE = [
    (-2398.5, 1085.0),
    (-2280.0, 1105.0),
    (-1950.0, 1118.0),
    (-1387.5, 1115.0),
    (-800.0,  1092.0),
    (200.0,   1056.0),
    (950.0,   1026.0),
    (1502.5,  948.0),
    (2080.0,  846.0),
    (2340.0,  758.0),
    (2398.5,  690.0),
]

ROOF_CURVE = [
    (-2310.0, 1108.0, 680.0),
    (-2140.0, 1295.0, 675.0),
    (-1750.0, 1465.0, 672.0),
    (-1280.0, 1568.0, 680.0),
    (-680.0,  1616.0, 695.0),
    (-160.0,  1624.0, 702.0),
    (360.0,   1596.0, 695.0),
    (1020.0,  1028.0, 815.0),
]

def belt_z(x):
    return interp_curve(BELT_CURVE, x)[0]

def roof_yz(x):
    z, y = interp_curve(ROOF_CURVE, x)
    return z, y

def main():
    out_dir = Path("/home/ken/桌面/sculta_demo")
    proj_dir = Path("/home/ken/桌面/專案作品/Tesla_全車系3D展示_20261223")

    cb = CarBuilder("""# ==============================================================================
# Tesla Model Y Juniper (2025+ Long Range AWD, 5-Seat) — Sculta 參數化還原模型
# 單位: mm | 座標: Z 向上, 車頭 +X, 左側(駕駛座) +Y, 右側 -Y | 基準: 未載重標準車高
# 官方 tesla.cn 尺寸:
#   總長 4,797 mm (前懸 896 + 軸距 2,890 + 後懸 1,011 = 4,797 mm)
#   車寬 1,920 mm (不含鏡) / 折鏡 1,982 mm / 展鏡 2,129 mm | 總高 1,624 mm
#   離地高 未載重 167 mm / 載重 138 mm | 輪距 前後 1,636 mm
#   輪胎 255/45R19 (外徑 712.1 mm, 19×9.5J ET45, 5×114.3, CB64.1, 175 Nm)
#   煞車 前 Ø355×25 mm / 後 Ø335×20 mm | 電池 ~79 kWh (2170 四模組)
#   螢幕 前 15.4" / 後 8.0" | 行李廂 前 117 L / 後 822-854 L (折疊 2,138 L)
# ==============================================================================""")

    cb.raw(f"""
X_F = {f(X_F)}
X_R = {f(X_R)}
X_FA = {f(X_FA)}
X_RA = {f(X_RA)}
Y_BODY = {f(Y_BODY)}
Y_WHEEL = {f(Y_WHEEL)}
R_TIRE = {f(R_TIRE)}
W_TIRE = {f(W_TIRE)}
R_RIM = {f(R_RIM)}
Z_WHEEL = {f(Z_WHEEL)}

# Palette: Quicksilver Metallic paint + Satin Black trim + Juniper minimalist cabin
paint_c  = (0.64, 0.67, 0.72)
trim_c   = (0.04, 0.044, 0.052)
clad_c   = (0.068, 0.072, 0.080)
glass_c  = (0.06, 0.10, 0.14)
rubber_c = (0.042, 0.045, 0.050)
rim_c    = (0.16, 0.175, 0.195)
aero_c   = (0.105, 0.112, 0.125)
alloy_c  = (0.66, 0.69, 0.74)
steel_c  = (0.44, 0.47, 0.52)
hv_org   = (0.95, 0.36, 0.05)
white_i  = (0.88, 0.87, 0.85)
seat_c   = (0.10, 0.106, 0.118)
cyan_amb = (0.12, 0.82, 1.0)
red_led  = (0.96, 0.06, 0.05)
drl_c    = (0.98, 0.99, 1.0)

def arch_cut(cx, z0_e, z1_e, r_a, cz) = cyl(r_a, z1_e - z0_e, segs=44, axis=y) | move(cx, (z0_e + z1_e) * 0.5, cz)
""")

    # ---- 1. BODY (Sculpted Lofts!) ----
    # Front fenders (x: 1020 .. 2320)
    ff_secs = [
        (1020, side_ring_2d(230, 620, 1024, 835, 920, 954, 875)),
        (1320, side_ring_2d(230, 620, 984,  845, 932, 960, 882)),
        (1502.5, side_ring_2d(230, 620, 948, 845, 936, 960, 878)),
        (1820, side_ring_2d(255, 610, 892,  820, 916, 944, 860)),
        (2120, side_ring_2d(280, 595, 832,  760, 868, 902, 822)),
        (2315, side_ring_2d(320, 580, 766,  640, 740, 780, 718)),
    ]
    ff_expr = f"(({loft_expr(ff_secs)}) | cut(arch_cut(X_FA, 720, 1020, 412, Z_WHEEL)) | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.80, roughness=0.22)"
    cb.part("front_fender_l", ff_expr, "左前葉子板", "Front Fender L", "body", "official",
            "Sculpted 曲面多截面放樣前葉子板，定義官方車寬 1,920 mm（±960 mm），內切圓弧輪拱。", "沖壓鋁合金烤漆")
    cb.part("front_fender_r", "front_fender_l | scale(1, -1, 1)", "右前葉子板", "Front Fender R", "body", "official",
            "與左側對稱之 sculpted 前葉子板，精確對齊官方車寬 1,920 mm。", "沖壓鋁合金烤漆")

    # Rear quarter panels (x: -2320 .. -900)
    rq_secs = [
        (-2320, side_ring_2d(340, 690, 1102, 680, 790, 845, 760)),
        (-2020, side_ring_2d(295, 680, 1116, 790, 880, 926, 842)),
        (-1680, side_ring_2d(250, 660, 1118, 835, 928, 956, 875)),
        (-1387.5, side_ring_2d(240, 660, 1115, 845, 938, 960, 884)),
        (-1100, side_ring_2d(235, 645, 1104, 845, 930, 958, 882)),
        (-895,  side_ring_2d(230, 635, 1094, 840, 924, 952, 878)),
    ]
    rq_expr = f"(({loft_expr(rq_secs)}) | cut(arch_cut(X_RA, 720, 1020, 414, Z_WHEEL)) | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.80, roughness=0.22)"
    cb.part("rear_quarter_l", rq_expr, "左後葉子板與側圍", "Rear Quarter L", "body", "official",
            "一體延伸至掀背尾燈的流線後輪拱側圍，銜接 Juniper 寬體肩線。", "高張力鋼板烤漆")
    cb.part("rear_quarter_r", "rear_quarter_l | scale(1, -1, 1)", "右後葉子板與側圍", "Rear Quarter R", "body", "official",
            "右側流線後輪拱側圍，定義官方車寬 1,920 mm 與緊緻車尾腰線。", "高張力鋼板烤漆")

    # Four sculpted frameless doors (outer skin + inner door card + flush handle + armrest)
    dfl_secs = [
        (30,   side_ring_2d(258, 635, 1062, 888, 926, 955, 886)),
        (520,  side_ring_2d(258, 630, 1044, 888, 928, 957, 886)),
        (1012, side_ring_2d(258, 625, 1024, 888, 922, 953, 880)),
    ]
    def make_door_my(secs, sgn, cx, ly_card, lz_card, l_card, h_card, trim_x, trim_w, trim_z, arm_x, arm_w, arm_z, handle_x, handle_w, handle_z):
        skin = f"({loft_expr(secs)} | smooth(45))"
        if sgn < 0:
            skin = f"({skin} | scale(1, -1, 1))"
        return (
            f"({skin} | mat(\"paint\", color=paint_c, metallic=0.80, roughness=0.22))"
            f" | add(box({l_card}, 38, {h_card}) | bevel(sharp, 10, segs=1) | move({cx}, {sgn * ly_card}, {lz_card}) | mat(\"clad\", color=(0.085,0.09,0.10), metallic=0.04, roughness=0.72))"
            f" | add(box({trim_w}, 22, 72) | move({trim_x}, {sgn * 842}, {trim_z}) | mat(\"white_i\", color=white_i, metallic=0.04, roughness=0.58))"
            f" | add(box({arm_w}, 56, 36) | bevel(all, 8, segs=1) | move({arm_x}, {sgn * 822}, {arm_z}) | mat(\"clad\", color=clad_c, roughness=0.68))"
            f" | add(box({handle_w}, 12, 26) | bevel(all, 4, segs=1) | move({handle_x}, {sgn * 952}, {handle_z}) | mat(\"trim\", color=trim_c, metallic=0.35, roughness=0.32))"
        )

    cb.part(
        "door_fl",
        make_door_my(dfl_secs, 1, 520, 862, 650, 910, 620, 520, 860, 920, 480, 640, 760, 190, 160, 945),
        "左前無框車門", "Front Door L", "body", "official",
        "流線放樣車門外皮＋齊平黑色門把＋雙色內飾板與扶手；支援動態開啟 62°（含無框車窗與後視鏡）。", "鋁合金外板＋環保素皮內飾",
    )
    cb.part(
        "door_fr",
        make_door_my(dfl_secs, -1, 520, 862, 650, 910, 620, 520, 860, 920, 480, 640, 760, 190, 160, 945),
        "右前無框車門", "Front Door R", "body", "official",
        "右前無框車門總成，與右前車窗與後視鏡共用鉸鏈樞紐。", "鋁合金外板＋環保素皮內飾",
    )

    drl_secs = [
        (-888, side_ring_2d(258, 645, 1094, 888, 926, 955, 884)),
        (-420, side_ring_2d(258, 640, 1078, 888, 928, 956, 886)),
        (22,   side_ring_2d(258, 635, 1062, 888, 926, 955, 886)),
    ]
    cb.part(
        "door_rl",
        make_door_my(drl_secs, 1, -430, 862, 658, 830, 610, -430, 780, 945, -440, 560, 768, -725, 155, 975),
        "左後無框車門", "Rear Door L", "body", "official",
        "寬口徑後無框車門，搭配 Juniper 雙色飾板與齊平門把，隨動態指令一鍵開啟。", "鋁合金外板＋環保素皮內飾",
    )
    cb.part(
        "door_rr",
        make_door_my(drl_secs, -1, -430, 862, 658, 830, 610, -430, 780, 945, -440, 560, 768, -725, 155, 975),
        "右後無框車門", "Rear Door R", "body", "official",
        "右後無框車門總成，提供寬敞二排進出空間與側撞防護。", "鋁合金外板＋環保素皮內飾",
    )

    # Clamshell curved front hood (x: 1020 .. 2315)
    hood_grid = [
        [(1025, -818, 1024), (1450, -828, 958), (1900, -792, 878), (2210, -715, 795), (2325, -560, 742)],
        [(1025, -420, 1034), (1450, -425, 974), (1900, -410, 898), (2210, -370, 814), (2340, -290, 754)],
        [(1025, 0,    1038), (1450, 0,    980), (1900, 0,    904), (2210, 0,    818), (2345, 0,    758)],
        [(1025, 420,  1034), (1450, 425,  974), (1900, 410,  898), (2210, 370,  814), (2340, 290,  754)],
        [(1025, 818,  1024), (1450, 828,  958), (1900, 792,  878), (2210, 715,  795), (2325, 560,  742)],
    ]
    cb.part(
        "frunk_hood",
        f"({sheet_expr(hood_grid, t=18.0)} | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.80, roughness=0.22)",
        "蛤殼式前備箱蓋", "Front Frunk Hood", "body", "official",
        "Juniper 改款下削流線前蓋，無接縫包覆雙前葉子板，開啟可露 117 L 前備箱（動態上掀 54°）。", "鋁合金烤漆",
    )

    # Power hatchback liftgate (hinged at (-1760, 0, 1468)!)
    lg_panel = loft_expr([
        (-2392, make_cross_section_2d(670, 680, 750, 910, 735, 1108, 680, 1122, crown=12, bot_chamf=24)),
        (-2285, make_cross_section_2d(710, 680, 785, 920, 755, 1118, 690, 1140, crown=14, bot_chamf=24)),
        (-2220, make_cross_section_2d(720, 1020, 770, 1090, 745, 1152, 682, 1168, crown=12, bot_chamf=18)),
    ])
    lg_spoiler = "box(148, 1290, 34) | bevel(all, 10, segs=2) | rot(0, -14, 0) | move(-2245, 0, 1168)"
    cb.part(
        "liftgate",
        f"(({lg_panel} | smooth(42)) | add({lg_spoiler})) | mat(\"paint\", color=paint_c, metallic=0.80, roughness=0.22)",
        "電動掀背尾門", "Power Liftgate", "body", "official",
        "一體式快背電動掀背尾門含鴨尾擾流緣，與後擋玻璃及貫穿尾燈條連動上掀 68°（官方總長尾端 -2,398.5 mm）。", "複合鋁鋼烤漆",
    )

    # Front bumper (reaches exact X_F = +2398.5 mm!)
    fb_secs = [
        (2130, make_cross_section_2d(740, 215, 890, 420, 860, 650, 760, 738, crown=8, bot_chamf=48)),
        (2320, make_cross_section_2d(670, 232, 795, 440, 745, 655, 620, 725, crown=6, bot_chamf=48)),
        (2398.5, make_cross_section_2d(460, 265, 580, 445, 540, 635, 460, 685, crown=4, bot_chamf=36)),
    ]
    cb.part(
        "front_bumper",
        f"(({loft_expr(fb_secs)} | cut(box(120, 920, 112) | move(2385, 0, 315)) | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.80, roughness=0.22))"
        f" | add(box(32, 900, 96) | bevel(all, 10, segs=1) | move(2362, 0, 315) | mat(\"clad\", color=clad_c, roughness=0.72))"
        f" | add(box(180, 1280, 24) | bevel(all, 6, segs=1) | move(2290, 0, 224) | mat(\"clad\", color=clad_c, roughness=0.75))",
        "Juniper 前保險桿", "Front Bumper", "body", "official",
        "2025 Juniper 簡約空力前保桿，前緣精確落在 +2,398.5 mm，整合主動進氣格柵與前下擾流唇。", "聚丙烯烤漆＋消光格柵",
    )

    # Rear bumper (reaches exact X_R = -2398.5 mm!)
    rb_secs = [
        (-2398.5, make_cross_section_2d(520, 275, 640, 470, 630, 668, 560, 690, crown=4, bot_chamf=34)),
        (-2310, make_cross_section_2d(690, 245, 815, 485, 795, 688, 700, 710, crown=4, bot_chamf=40)),
        (-2090, make_cross_section_2d(800, 225, 920, 475, 895, 705, 800, 725, crown=4, bot_chamf=45)),
    ]
    cb.part(
        "rear_bumper",
        f"(({loft_expr(rb_secs)} | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.80, roughness=0.22))"
        f" | add(box(240, 1340, 118) | bevel(all, 18, segs=2) | move(-2270, 0, 290) | mat(\"clad\", color=clad_c, roughness=0.76))"
        f" | add(union([box(180, 16, 62) | move(-2300, -420 + i * 210, 265) for i in range(5)]) | mat(\"trim\", color=trim_c, roughness=0.55))",
        "後保險桿與擴散器", "Rear Bumper & Diffuser", "body", "official",
        "後緣精確落在 -2,398.5 mm，整合大面積消光黑後擴散器與 5 道導流鰭片，優化高速風阻至 Cd 0.22。", "聚丙烯烤漆＋消光擴散器",
    )

    # Wheel arch claddings (SUV signature matte black trim!)
    for tag, ax, side_s, zh_s in [
        ("fl", X_FA, 1, "左前"), ("fr", X_FA, -1, "右前"),
        ("rl", X_RA, 1, "左後"), ("rr", X_RA, -1, "右後"),
    ]:
        y_pos = side_s * (Y_BODY - 18.0)
        cb.part(
            f"fender_flare_{tag}",
            f"(pipe(424, 396, 56, segs=44) | rot(90, 0, 0) | cut(box(1000, 140, 560) | move(0, 0, -280)) | move({f(ax)}, {f(y_pos)}, {f(Z_WHEEL)})) | mat(\"clad\", color=clad_c, metallic=0.06, roughness=0.78)",
            f"{zh_s}輪拱防刮護板", f"Wheel Arch Trim {tag.upper()}", "body", "est",
            "SUV 專屬消光黑輪拱飾條，包覆車輪上緣並銜接側裙護板。", "消光防刮聚合物",
        )

    # Side skirts & aero underbody
    cb.part(
        "rocker_panels",
        "((box(2050, 88, 125) | bevel(sharp, 12, segs=1) | move(55, 922, 224)) | mirror(y)) | mat(\"clad\", color=clad_c, roughness=0.78)",
        "雙側裙防刮護板", "Side Rocker Panels", "body", "est",
        "貫穿前後輪拱之間的消光側裙飾板，底面齊平電池包側防護區。", "消光防刮聚合物",
    )
    cb.part(
        "aero_underbody",
        "(box(3580, 1520, 18) | move(40, 0, 178) | add(box(640, 1460, 20) | move(-1880, 0, 208))) | mat(\"clad\", color=(0.05,0.054,0.06), roughness=0.82)",
        "底部平整空力護板", "Aero Underbody Panels", "body", "est",
        "底盤全平擾流護板，有效提升高速行駛穩定性與 WLTP 續航表現。", "玻璃纖維增強護板",
    )

    # Pillars & roof arch rails (exact math matching windshield/roof/rear glass!)
    a_p_l = beam_expr((1020, 816, 1026), (360, 696, 1592), 62, 42)
    a_p_r = beam_expr((1020, -816, 1026), (360, -696, 1592), 62, 42)
    b_p_l = beam_expr((40, 882, 1058), (-60, 704, 1612), 78, 36)
    b_p_r = beam_expr((40, -882, 1058), (-60, -704, 1612), 78, 36)
    c_p_l = beam_expr((-930, 872, 1094), (-1180, 686, 1576), 92, 38)
    c_p_r = beam_expr((-930, -872, 1094), (-1180, -686, 1576), 92, 38)
    d_p_l = beam_expr((-1980, 795, 1118), (-1780, 675, 1456), 98, 42)
    d_p_r = beam_expr((-1980, -795, 1118), (-1780, -675, 1456), 98, 42)
    r_rail_l = f"tube([{(360, 696, 1592)}, {(-160, 702, 1620)}, {(-680, 695, 1612)}, {(-1280, 680, 1564)}, {(-1750, 672, 1460)}], r=26)"
    r_rail_r = f"tube([{(360, -696, 1592)}, {(-160, -702, 1620)}, {(-680, -695, 1612)}, {(-1280, -680, 1564)}, {(-1750, -672, 1460)}], r=26)"
    hdr_f = "box(86, 1390, 38) | move(360, 0, 1586)"
    hdr_r = "box(86, 1344, 38) | move(-1750, 0, 1454)"
    cb.part(
        "pillars_frame",
        f"union([{a_p_l}, {a_p_r}, {b_p_l}, {b_p_r}, {c_p_l}, {c_p_r}, {d_p_l}, {d_p_r}, {r_rail_l}, {r_rail_r}, {hdr_f}, {hdr_r}]) | mat(\"trim\", color=trim_c, metallic=0.28, roughness=0.38)",
        "A/B/C/D 柱與車頂縱樑", "Pillars & Roof Frame", "body", "est",
        "包覆全景玻璃頂的高強度硼鋼 A/B/C/D 柱骨架與拱形車頂縱樑。", "高強度硼鋼＋亮黑飾條",
    )

    # Mirrors (extended width exact 2,129 mm -> ±1,064.5 mm!)
    def make_mirror(sy, sgn):
        my_in = sgn * 892.0
        my_out = sgn * Y_EXT
        my_mid = (my_in + my_out) * 0.5
        mw = abs(my_out - my_in)
        return (
            f"((box(148, {f(mw - 4)}, 92) | bevel(all, 26, segs=3) | move(775, {f(my_mid - sgn * 2)}, 1098))"
            f" | add(box(68, 92, 34) | rot({f(sgn * 18)}, 0, 0) | move(805, {f(sgn * 905)}, 1046))"
            f" | mat(\"paint\", color=paint_c, metallic=0.80, roughness=0.22))"
            f" | add(box(14, {f(mw - 26)}, 72) | move(702, {f(my_mid)}, 1098) | mat(\"mirror_glass\", color=(0.56,0.64,0.74), metallic=0.95, roughness=0.05))"
        )
    cb.part("mirror_l", make_mirror(1, 1), "左側後視鏡", "Side Mirror L", "body", "official",
            "展開外緣精確為 +1,064.5 mm（全車含鏡總寬 2,129 mm），動態支援收折對應折鏡寬 1,982 mm。", "烤漆殼＋防眩光鏡片")
    cb.part("mirror_r", make_mirror(-1, -1), "右側後視鏡", "Side Mirror R", "body", "official",
            "展開外緣精確為 -1,064.5 mm，隨右前無框車門連動與電動收折。", "烤漆殼＋防眩光鏡片")

    # HW4 cameras, wipers, charge port, badges
    cb.part(
        "hw4_cameras",
        "union([cyl(13, 24, segs=16, axis=x) | move(2390, 0, 610), cyl(12, 22, segs=16, axis=x) | move(-2325, 0, 995), "
        "(box(82, 24, 34) | bevel(all, 4, segs=1) | move(1140, 950, 882) | mirror(y)), "
        "(box(24, 14, 42) | move(-8, 796, 1345) | mirror(y)), "
        "box(155, 220, 48) | bevel(all, 8, segs=1) | rot(0, 41, 0) | move(655, 0, 1358)]) | mat(\"trim\", color=(0.025,0.028,0.032), metallic=0.52, roughness=0.22)",
        "HW4 自動輔助駕駛鏡頭組", "HW4 Autopilot Cameras", "body", "est",
        "Juniper 升級含前保桿攝影機、前擋三目視覺模組、雙葉子板側鏡、B 柱鏡頭與尾門倒車鏡。", "亮黑光學鏡頭模組",
    )
    cb.part(
        "wipers",
        "union([box(640, 22, 16) | rot(0, 41, -14) | move(970, 310, 1076), box(510, 20, 15) | rot(0, 41, -10) | move(980, -250, 1068)]) | mat(\"trim\", color=trim_c, roughness=0.45)",
        "雙臂隱藏式前雨刷", "Front Windshield Wipers", "body", "est",
        "藏於前蓋後緣氣流槽內的 26 吋／20 吋雙雨刷，降低風噪。", "合金臂＋氟橡膠條",
    )
    cb.part(
        "charge_port",
        "(box(128, 18, 118) | bevel(all, 6, segs=1) | move(-2230, 825, 922) | mat(\"trim\", color=trim_c, roughness=0.35))"
        " | add(cyl(24, 18, segs=20, axis=y) | move(-2230, 834, 922) | mat(\"led_cyan\", color=cyan_amb, emissive=(0.12,0.85,1.0)))",
        "左後充電孔蓋", "Charge Port Door", "body", "est",
        "整合於左後尾燈側翼內的電動充電孔，支援 250 kW V3/V4 超級充電。", "亮黑飾蓋＋狀態 LED",
    )
    cb.part(
        "tesla_badges",
        "union([box(8, 52, 42) | bevel(sharp, 2, segs=1) | rot(0, 16, 0) | move(2258, 0, 804), "
        "box(12, 340, 18) | move(-2358, 0, 995)]) | mat(\"alloy\", color=(0.82,0.85,0.90), metallic=0.92, roughness=0.18)",
        "TESLA 徽章與尾標字體", "Tesla Badges & Wordmark", "body", "est",
        "車頭 T 字徽標與 Juniper 尾門橫列 TESLA 金屬字標。", "鍍鉻金屬徽飾",
    )

    # ---- 2. GLASS ----
    ws_grid = [
        [(1025, -808, 1028), (695, -752, 1320), (360, -692, 1592)],
        [(1045, 0,    1042), (710, 0,    1335), (368, 0,    1602)],
        [(1025, 808,  1028), (695, 752,  1320), (360, 692,  1592)],
    ]
    cb.part("windshield", f"{sheet_expr(ws_grid, t=12.0)} | mat(\"glass\", color=glass_c, metallic=0.08, roughness=0.04, alpha=0.38, transmission=0.62)",
            "前擋風聲學玻璃", "Acoustic Windshield", "glass", "official",
            "Juniper 全面升級雙層隔音夾層玻璃，顯著降低高速風切聲。", "雙層聲學夾層玻璃")

    roof_grid = [
        [(360, -690, 1590), (-160, -698, 1618), (-680, -692, 1612), (-1180, -682, 1574)],
        [(365, 0,    1600), (-160, 0,    1624), (-680, 0,    1618), (-1180, 0,    1582)],
        [(360, 690,  1590), (-160, 698,  1618), (-680, 692,  1612), (-1180, 682,  1574)],
    ]
    cb.part("glass_roof", f"{sheet_expr(roof_grid, t=12.0)} | mat(\"glass\", color=(0.05,0.08,0.11), metallic=0.10, roughness=0.04, alpha=0.40, transmission=0.58)",
            "全景隔熱玻璃車頂", "Panoramic Glass Roof", "glass", "official",
            "一體成型鍍銀隔熱天幕玻璃，頂點精確鎖定官方未載重總高 1,624.0 mm。", "UV/IR 鍍銀隔熱玻璃")

    rg_grid = [
        [(-1180, -682, 1572), (-1750, -668, 1458), (-2220, -674, 1166)],
        [(-1180, 0,    1580), (-1750, 0,    1466), (-2230, 0,    1174)],
        [(-1180, 682,  1572), (-1750, 668,  1458), (-2220, 674,  1166)],
    ]
    cb.part("rear_glass", f"{sheet_expr(rg_grid, t=12.0)} | mat(\"glass\", color=glass_c, metallic=0.08, roughness=0.04, alpha=0.38, transmission=0.60)",
            "後擋快背玻璃", "Rear Liftgate Glass", "glass", "est",
            "整合於電動掀背尾門上的傾斜大面積後窗，隨尾門連動上掀。", "強化隔熱玻璃")

    win_fl_grid = [
        [(990, 874, 1028), (520, 880, 1044), (48, 880, 1060)],
        [(360, 698, 1584), (160, 702, 1602), (-52, 704, 1608)],
    ]
    cb.part("win_fl", f"{sheet_expr(win_fl_grid, t=10.0)} | mat(\"glass\", color=glass_c, roughness=0.04, alpha=0.36, transmission=0.64)",
            "左前無框聲學車窗", "Door Glass FL", "glass", "official", "雙層隔音無框車窗，隨左前門連動旋開。", "雙層聲學玻璃")
    cb.part("win_fr", "win_fl | scale(1, -1, 1)", "右前無框聲學車窗", "Door Glass FR", "glass", "official",
            "右前雙層隔音無框車窗，隨右前門連動旋開。", "雙層聲學玻璃")

    win_rl_grid = [
        [(20, 880, 1062), (-420, 880, 1078), (-882, 878, 1094)],
        [(-64, 704, 1608), (-640, 696, 1606), (-1170, 686, 1570)],
    ]
    cb.part("win_rl", f"{sheet_expr(win_rl_grid, t=10.0)} | mat(\"glass\", color=glass_c, roughness=0.04, alpha=0.36, transmission=0.64)",
            "左後無框聲學車窗", "Door Glass RL", "glass", "official", "Juniper 升級後排雙層隔音玻璃，隨左後門開啟。", "雙層聲學玻璃")
    cb.part("win_rr", "win_rl | scale(1, -1, 1)", "右後無框聲學車窗", "Door Glass RR", "glass", "official",
            "右後雙層隔音無框玻璃，隨右後門連動開啟。", "雙層聲學玻璃")

    # ---- 3. LIGHTS (Juniper signature continuous front & rear lightbars!) ----
    cb.part(
        "front_drl_bar",
        "union([box(24, 920, 22) | bevel(all, 4, segs=1) | move(2368, 0, 718), "
        "(box(24, 340, 22) | bevel(all, 4, segs=1) | rot(0, 0, -18) | move(2318, 596, 720) | mirror(y))]) | mat(\"drl\", color=drl_c, emissive=(1.0,0.98,0.95))",
        "Juniper 貫穿式前日行燈條", "Full-Width Front DRL Bar", "light", "official",
        "2025 Model Y Juniper 最大辨識特徵：三段無縫貫穿前臉的超纖細 LED 日行燈光刀！", "高亮度白光 LED 導光條",
    )
    cb.part(
        "headlights",
        "((box(28, 220, 62) | bevel(all, 8, segs=1) | rot(0, 0, -24) | move(2320, 640, 560)) | mirror(y)) | mat(\"headlight\", color=(1.0,0.98,0.92), emissive=(0.95,0.93,0.88))",
        "下嵌矩陣式 LED 主頭燈", "Matrix LED Headlights", "light", "official",
        "移至前保桿兩側導流口內嵌的分離式自適應遠光矩陣燈組。", "自適應矩陣 LED",
    )
    cb.part(
        "rear_lightbar",
        "((box(30, 1460, 32) | bevel(all, 6, segs=1) | move(-2378, 0, 962))"
        " | add((box(140, 30, 34) | move(-2312, 740, 962)) | mirror(y))) | mat(\"taillight\", color=red_led, emissive=(1.0,0.06,0.04))",
        "Juniper 漫反射貫穿尾燈條", "Indirect Rear Lightbar", "light", "official",
        "全球首創大面積間接漫反射尾燈光幕，橫貫電動掀背尾門並隨尾門同步上掀！", "間接漫反射紅光 LED",
    )
    cb.part(
        "high_mount_stop",
        "box(26, 520, 18) | move(-2200, 0, 1185) | mat(\"marker_red\", color=red_led, emissive=(0.95,0.04,0.03))",
        "高位第三煞車燈", "Center High-Mount Stop", "light", "est",
        "隱藏於掀背尾門鴨尾玻璃上緣的高亮度 LED 煞車燈條。", "紅光 LED 陣列",
    )
    cb.part(
        "frunk_light",
        "box(20, 680, 14) | move(1960, 0, 818) | mat(\"frunk_led\", color=(0.95,0.98,1.0), emissive=(0.75,0.88,1.0))",
        "前備箱 LED 照明條", "Frunk LED Light", "light", "est", "開蓋自動點亮 117 L 前備箱內部空間。", "冷白 LED",
    )

    # ---- 4. CARGO ----
    cb.part(
        "frunk_tub",
        "box(640, 1080, 310) | bevel(all, 45, segs=2) | shell(16, open_top=true) | move(1780, 0, 648) | mat(\"vault\", color=(0.09,0.096,0.105), roughness=0.76)",
        "前備箱儲物槽 (117 L)", "Frunk Tub (117 L)", "cargo", "official",
        "Juniper 新增底部排水孔之 117 L 前置物槽，方便露營或冰敷收納後直接沖洗。", "耐衝擊複合塑槽",
    )
    cb.part(
        "trunk_bay",
        "box(920, 1260, 320) | bevel(all, 28, segs=2) | shell(16, open_top=true) | move(-1720, 0, 560) | mat(\"vault\", color=(0.088,0.092,0.10), roughness=0.80)",
        "後行李廂空間 (822–854 L)", "Rear Trunk Well", "cargo", "official",
        "五座標準容積約 822–854 L，後座電動傾倒後最大可達 2,138 L。", "植絨耐磨複合內襯",
    )
    cb.part(
        "sub_trunk",
        "box(460, 1020, 165) | bevel(all, 22, segs=2) | shell(12, open_top=true) | move(-1980, 0, 365) | mat(\"vault\", color=(0.075,0.08,0.088), roughness=0.80)",
        "後廂地板下隱藏深井", "Rear Sub-Trunk", "cargo", "est",
        "掀背尾廂地板下方的超深隱蔽儲物格，可垂直放置隨車旅行包或充電槍。", "防水複合塑槽",
    )
    cb.part(
        "parcel_shelf",
        "box(520, 1240, 18) | move(-1840, 0, 1005) | mat(\"clad\", color=(0.11,0.115,0.125), roughness=0.84)",
        "可折疊後廂障板", "Folding Parcel Shelf", "cargo", "est", "隔絕後廂視線與行駛噪音的磁吸式折疊行李廂隔板。", "織布包覆蜂巢板",
    )
    cb.part(
        "frunk_struts",
        "((cyl(11, 280, segs=12) | rot(0, -48, 0) | move(1680, 535, 835)) | mirror(y)) | mat(\"alloy\", color=(0.24,0.26,0.30), metallic=0.88, roughness=0.25)",
        "前蓋雙氣壓撐桿", "Frunk Gas Struts", "cargo", "est", "支撐蛤殼式鋁合金前蓋平順開啟與緩衝閉合。", "陽極處理氮氣撐桿",
    )

    # ---- 5. CABIN ----
    cb.part(
        "cabin_floor",
        "(box(2250, 1480, 26) | move(-120, 0, 368))"
        " | add(box(16, 52, 112) | rot(0, -24, 0) | move(890, 300, 480) | mat(\"alloy\", color=alloy_c, metallic=0.9, roughness=0.25))"
        " | add(box(16, 92, 80) | rot(0, -24, 0) | move(890, 415, 488) | mat(\"alloy\", color=alloy_c, metallic=0.9, roughness=0.25))"
        " | mat(\"clad\", color=(0.075,0.08,0.09), roughness=0.84)",
        "平坦座艙地板與踏板", "Flat Floor & Pedals", "cabin", "est", "無中央通道隆起的平整純電底盤地坪與金屬電門／煞車踏板。", "聲學地毯＋拉絲鋁",
    )
    cb.part(
        "dashboard",
        "(box(460, 1540, 215) | bevel(sharp, 16, segs=2) | move(840, 0, 935) | mat(\"dash\", color=(0.10,0.105,0.115), roughness=0.68))"
        " | add(box(190, 1520, 38) | bevel(sharp, 6, segs=1) | move(690, 0, 885) | mat(\"white_i\", color=white_i, roughness=0.58))",
        "極簡環抱式儀表台", "Minimalist Dashboard", "cabin", "est", "Juniper 改款取消傳統撥桿並導入織布／白色橫貫飾條與隱藏式出風縫。", "軟質聚合物＋織布飾板",
    )
    cb.part(
        "cabin_ambient",
        "union([box(16, 1500, 12) | move(615, 0, 956), (box(1960, 12, 12) | move(55, 795, 965) | mirror(y))]) | mat(\"ambient\", color=cyan_amb, emissive=(0.10,0.78,1.0))",
        "環艙 RGB 氛圍燈條", "Wrap-Around Ambient LED", "cabin", "official",
        "Juniper 標配貫穿儀表台並延伸至四門門板的細長 RGB 氛圍燈；可於「動態」切換 6 色！", "RGB 光纖導光條",
    )
    cb.part(
        "screen_front",
        "box(20, 341, 192) | bevel(all, 6, segs=1) | rot(0, -10, 0) | move(592, 0, 1020) | mat(\"screen\", color=(0.06,0.11,0.18), metallic=0.25, roughness=0.08, emissive=(0.08,0.24,0.38))",
        "15.4 吋前排中控螢幕", "15.4\" Center Touchscreen", "cabin", "official",
        "官方規格 15.4 吋窄邊框觸控螢幕（約 341×192 mm），整合 P/R/N/D 滑動換檔與全車控制。", "防眩光鋼化觸控面板",
    )
    cb.part(
        "screen_rear",
        "box(16, 177, 100) | bevel(all, 4, segs=1) | rot(0, 14, 0) | move(-385, 0, 745) | mat(\"screen\", color=(0.06,0.11,0.18), metallic=0.25, roughness=0.08, emissive=(0.07,0.22,0.34))",
        "8.0 吋後排乘客螢幕", "8.0\" Rear Touchscreen", "cabin", "official",
        "Juniper 全新導入 8.0 吋後排螢幕（約 177×100 mm），控制後座空調、座椅加熱與串流影音。", "鋼化觸控螢幕",
    )
    cb.part(
        "steering_wheel",
        "(torus(174, 18, segs=36, rings=12) | rot(0, 70, 0) | move(480, 380, 995))"
        " | add(box(24, 240, 32) | move(480, 380, 995))"
        " | add(cyl(38, 220, segs=18, axis=x) | rot(0, -20, 0) | move(590, 380, 955)) | mat(\"steer\", color=(0.075,0.08,0.09), roughness=0.58)",
        "多功能方向盤 (含轉向燈撥桿)", "Steering Wheel", "cabin", "official",
        "Juniper 改款保留細緻金屬滾輪與方向燈控制撥桿，提升日常轉向直覺度。", "素皮包覆＋金屬滾輪",
    )
    cb.part(
        "center_console",
        "(box(860, 315, 310) | bevel(sharp, 16, segs=2) | move(160, 0, 560) | mat(\"dash\", color=(0.10,0.105,0.115), roughness=0.66))"
        " | add(box(360, 285, 22) | rot(0, -10, 0) | move(420, 0, 735) | mat(\"clad\", color=clad_c, roughness=0.84))",
        "中央扶手箱與無線充電", "Center Console", "cabin", "est", "雙手機絨面無線充電座、滑蓋置杯架與深層扶手置物空間。", "軟質包覆＋絨面墊",
    )

    def front_seat(sy):
        return (
            f"union([box(520, 495, 120) | bevel(all, 32, segs=2) | move(160, {sy}, 520), "
            f"box(126, 485, 595) | bevel(all, 28, segs=2) | rot(0, -16, 0) | move(-95, {sy}, 835), "
            f"box(98, 238, 185) | bevel(all, 22, segs=2) | rot(0, -12, 0) | move(-195, {sy}, 1190)]) | mat(\"seat\", color=seat_c, roughness=0.68)"
        )
    cb.part("seats_front_l", front_seat(385), "左前通風加熱駕駛座", "Front Seat L", "cabin", "official",
            "官方第一排頭部 1,041 mm、腿部 1,063 mm、肩寬 1,433 mm；Juniper 新增打孔通風座椅。", "透氣素皮＋電動骨架")
    cb.part("seats_front_r", front_seat(-385), "右前通風加熱副駕座", "Front Seat R", "cabin", "official",
            "與駕駛座對稱的電動通風加熱座椅。", "透氣素皮＋電動骨架")
    cb.part(
        "seats_rear",
        "union([box(485, 1340, 126) | bevel(all, 32, segs=2) | move(-760, 0, 540), "
        "box(124, 1320, 545) | bevel(all, 28, segs=2) | rot(0, -18, 0) | move(-1020, 0, 825), "
        "union([box(88, 220, 165) | bevel(all, 20, segs=2) | rot(0, -10, 0) | move(-1125, yy, 1145) for yy in [-410, 0, 410]])]) | mat(\"seat\", color=seat_c, roughness=0.68)",
        "後排三人電動傾倒長椅", "Rear 60/40 Bench", "cabin", "official",
        "官方第二排頭部 1,001 mm、腿部 1,029 mm、肩寬 1,351 mm；Juniper 升級後廂一鍵電動傾倒與椅背加長。", "透氣素皮＋電動摺疊",
    )
    cb.part("rearview_mirror", "box(32, 220, 62) | bevel(all, 8, segs=2) | move(590, 0, 1390) | mat(\"trim\", color=trim_c, roughness=0.4)",
            "自動防眩車內後視鏡", "Rearview Mirror", "cabin", "est", "無邊框防眩光後視鏡與頂燈控制台。", "光學鏡＋複合殼")
    cb.part("audio_speakers", "union([(cyl(76, 20, segs=18, axis=y) | move(620, 845, 560) | mirror(y)), (cyl(68, 20, segs=18, axis=y) | move(-380, 845, 555) | mirror(y)), box(210, 360, 145) | bevel(all, 12, segs=2) | move(-1880, 520, 540)]) | mat(\"steel\", color=(0.24,0.27,0.32), metallic=0.72, roughness=0.35)",
            "15 揚聲器＋重低音音響", "15-Speaker Audio", "cabin", "official", "Long Range AWD 標配 15 揚聲器與後置低音砲環繞音響。", "複合振膜單體")

    # ---- 6. POWERTRAIN ----
    cb.part(
        "battery_pack",
        "(box(2380, 1450, 24) | move(40, 0, 190))"
        " | add(box(2380, 1450, 122) | shell(28, open_top=true) | move(40, 0, 240))"
        " | add(union([box(22, 1400, 96) | move(-860 + i * 360, 0, 248) for i in range(6)])) | mat(\"battery\", color=(0.14,0.16,0.20), metallic=0.64, roughness=0.40)",
        "79 kWh 2170 電池包外殼", "79 kWh Battery Pack", "powertrain", "teardown",
        "底面緊貼未載重離地高 167 mm；內分 4 組縱向模組配置，採用高效液冷板與鋁合金防護外殼。", "高強鋁鋼複合箱體",
    )
    cells_code, n_cells = battery_cells_expr(
        modules=[(-1040, 1120, -640, -350), (-1040, 1120, -290, -20), (-1040, 1120, 20, 290), (-1040, 1120, 350, 640)],
        cell_r=10.5, cell_h=70.0, z0=206.0, pitch_x=180.0, pitch_y=92.0,
        mat_name="cell_silver", name="cell_my", group="powertrain/battery_cells",
    )
    cb.inst_part(
        "cells_2170", cells_code,
        f"2170 圓柱電芯陣列 (×{n_cells})", f"2170 Cell Matrix (x{n_cells})", "powertrain", "teardown",
        f"真實 Ø21×70 mm 圓柱電芯（實車約 4,416 顆分 4 模組；此處以 InstancedMesh 繪製 {n_cells} 顆 1:1 比例代表陣列）。",
        "鍍鎳鋼殼圓柱電芯",
    )
    cb.part(
        "hv_controller",
        "(box(290, 860, 82) | bevel(all, 12, segs=2) | move(-1040, 0, 360) | mat(\"hv_org\", color=hv_org, roughness=0.42))"
        " | add(tube([(1460, 90, 320), (1120, 160, 285), (-980, 160, 350), (-1320, 120, 365)], r=16) | mat(\"hv_org\", color=hv_org, roughness=0.48))",
        "高壓 Penthouse 與橘色線束", "HV Penthouse & Cables", "powertrain", "teardown",
        "400V 高壓配電匯流箱、BMS 控制器與前後馬達高壓動力纜線。", "絕緣橘色高壓線束",
    )
    cb.part(
        "motor_front",
        "(cyl(142, 360, segs=24, axis=y) | move(X_FA, 0, 390) | add(box(310, 360, 230) | bevel(all, 24, segs=2) | move(X_FA - 70, 0, 395))) | mat(\"motor\", color=(0.35,0.38,0.42), metallic=0.85, roughness=0.32)",
        "前感應異步驅動單元", "Front Induction Motor", "powertrain", "teardown",
        "Long Range AWD 前軸輔助感應馬達＋減速箱，巡航時可完全斷電零拖曳。", "壓鑄鋁外殼＋銅線定子",
    )
    cb.part(
        "motor_rear",
        "(cyl(162, 410, segs=26, axis=y) | move(X_RA, 0, 395) | add(box(370, 420, 260) | bevel(all, 26, segs=2) | move(X_RA + 80, 0, 405))) | mat(\"motor\", color=(0.33,0.36,0.40), metallic=0.86, roughness=0.30)",
        "後永磁同步主驅動單元", "Rear PM Motor & Inverter", "powertrain", "teardown",
        "後軸主力永磁同步馬達與 SiC 碳化矽逆變器（全車 AWD 輸出約 384–514 hp，視市場軟體版本而定）。", "壓鑄鋁殼＋SiC 逆變器",
    )
    cb.part(
        "heat_pump_radiator",
        "(box(95, 960, 320) | rot(0, -16, 0) | move(2060, 0, 445) | mat(\"radiator\", color=(0.50,0.54,0.58), metallic=0.78, roughness=0.38))"
        " | add(cyl(80, 160, segs=18) | move(1910, -280, 505) | mat(\"alloy\", color=alloy_c, metallic=0.86, roughness=0.28))"
        " | add((cyl(132, 36, segs=20, axis=x) | rot(0, -16, 0) | move(1995, 220, 430) | mirror(y)) | mat(\"clad\", color=clad_c, roughness=0.6))",
        "熱泵 Octovalve 與散熱排", "Heat Pump & Radiator", "powertrain", "teardown",
        "Tesla 經典八通閥熱泵模組與前斜置雙風扇散熱排，兼顧冬季低溫續航與超充預熱。", "釺焊鋁散熱排＋閥體",
    )
    cb.part(
        "cooling_lines",
        "union([tube([(1900,-280,450),(1420,-340,310),(860,-440,260),(-860,-440,260),(-1260,-300,320)], r=13), "
        "tube([(1900,-220,450),(1420,-280,310),(860,-500,260),(-860,-500,260),(-1260,-240,320)], r=13)]) | mat(\"coolant\", color=(0.18,0.62,0.92), metallic=0.45, roughness=0.32)",
        "電池雙迴路冷卻鋁管", "Coolant Manifolds", "powertrain", "est", "串聯 Octovalve、電池包與雙馬達逆變器之液冷管路。", "陽極鋁製冷卻管",
    )

    # ---- 7. CHASSIS ----
    cb.part(
        "gigacasting_front",
        "(union([(box(1060, 130, 195) | bevel(sharp, 12, segs=1) | move(1580, 470, 420) | mirror(y)), "
        "(cyl(115, 310, segs=18) | move(X_FA, 520, 625) | mirror(y)), "
        "box(185, 1020, 125) | move(2095, 0, 445), "
        "(box(160, 24, 135) | rot(0, 26, 0) | move(1350, 470, 490) | mirror(y))])) | mat(\"casting\", color=(0.56,0.59,0.64), metallic=0.84, roughness=0.36)",
        "前鋁合金一體壓鑄車體", "Front Gigacasting", "chassis", "teardown",
        "由大型壓鑄機一體成型的鋁合金前車體，整合避震塔與前防撞樑結構。", "免熱處理壓鑄鋁",
    )
    cb.part(
        "gigacasting_rear",
        "(union([(box(1220, 135, 220) | bevel(sharp, 12, segs=1) | move(-1540, 495, 445) | mirror(y)), "
        "(cyl(122, 290, segs=18) | move(X_RA, 530, 610) | mirror(y)), "
        "box(210, 1080, 145) | move(-1060, 0, 430), "
        "box(195, 1080, 135) | move(-2080, 0, 460)])) | mat(\"casting\", color=(0.56,0.59,0.64), metallic=0.84, roughness=0.36)",
        "後鋁合金一體壓鑄車體", "Rear Gigacasting", "chassis", "teardown",
        "6,000 噸級 Giga Press 一體壓鑄後車體，取代 70 多件沖壓焊接件。", "免熱處理壓鑄鋁",
    )
    cb.part("steering_rack", f"(cyl(32, 1260, segs=18, axis=y) | move({f(X_FA - 160)}, 0, 315) | add(cyl(52, 140, segs=18, axis=y) | move({f(X_FA - 160)}, 220, 315))) | mat(\"steel\", color=steel_c, metallic=0.88, roughness=0.30)",
            "電動輔助轉向機 (EPS)", "EPS Steering Rack", "chassis", "est", "雙小齒輪電動轉向機，動態示範前輪 ±26° 同步偏轉。", "合金鋼殼＋無刷馬達")
    cb.part("tie_rods_f", f"(cyl(12, 1380, segs=12, axis=y) | move({f(X_FA - 125)}, 0, 325)) | mat(\"steel\", color=(0.32,0.35,0.40), metallic=0.88, roughness=0.32)",
            "前轉向拉桿", "Front Tie Rods", "chassis", "est", "連接轉向機與左右前輪轉向節羊角。", "鍛造合金鋼")

    for tag, ax, sy, zh_s in [
        ("fl", X_FA, 560, "左前"), ("fr", X_FA, -560, "右前"),
        ("rl", X_RA, 575, "左後"), ("rr", X_RA, -575, "右後"),
    ]:
        helix_pts = ", ".join(
            pt3(ax + 58 * math.cos(2 * math.pi * i / 24), sy + 58 * math.sin(2 * math.pi * i / 24), 420 + i * 4.2)
            for i in range(48)
        )
        cb.part(
            f"strut_{tag}",
            f"(cyl(46, 360, segs=18) | move({f(ax)}, {f(sy)}, 535) | mat(\"steel\", color=(0.24,0.27,0.31), metallic=0.84, roughness=0.30))"
            f" | add(tube([{helix_pts}], r=8.5) | mat(\"shock_gold\", color=(0.14,0.16,0.20), metallic=0.80, roughness=0.32))"
            f" | add(cyl(66, 34, segs=18) | move({f(ax)}, {f(sy)}, 720) | mat(\"alloy\", color=alloy_c, metallic=0.88, roughness=0.25))",
            f"{zh_s}減震支柱與螺旋彈簧", f"Suspension Strut {tag.upper()}", "chassis", "official",
            "Juniper 全面調校頻率感應減震阻尼器（FSD），大幅改善碎震過濾與行路質感。", "高強鋼筒＋頻率感應閥",
        )

    cb.part(
        "control_arms_f",
        f"((box(235, 360, 32) | bevel(all, 6, segs=1) | move({f(X_FA)}, 540, 275)) | add(box(195, 300, 26) | bevel(all, 6, segs=1) | move({f(X_FA)}, 555, 485))) | mirror(y) | mat(\"alloy\", color=alloy_c, metallic=0.86, roughness=0.32)",
        "前鍛造鋁雙 A 臂懸吊", "Front Double Wishbone", "chassis", "est", "高剛性上下雙叉臂前懸吊幾何。", "鍛造鋁合金",
    )
    cb.part(
        "control_arms_r",
        f"((box(245, 370, 34) | bevel(all, 6, segs=1) | move({f(X_RA)}, 545, 285)) | add(box(210, 310, 28) | bevel(all, 6, segs=1) | move({f(X_RA)}, 555, 480))) | mirror(y) | mat(\"alloy\", color=alloy_c, metallic=0.86, roughness=0.32)",
        "後五連桿獨立懸吊", "Rear Multi-Link Arms", "chassis", "est", "兼顧舒適抑震與彎道循跡性的多連桿後懸吊。", "鍛造鋁合金",
    )
    cb.part("half_shafts_f", f"(cyl(26, 1380, segs=18, axis=y) | move({f(X_FA)}, 0, {f(Z_WHEEL)})) | mat(\"steel\", color=steel_c, metallic=0.90, roughness=0.28)",
            "前等速傳動半軸", "Front Half Shafts", "chassis", "est", "將前感應馬達扭力傳遞至前輪。", "高強合金鋼")
    cb.part("half_shafts_r", f"(cyl(28, 1380, segs=18, axis=y) | move({f(X_RA)}, 0, {f(Z_WHEEL)})) | mat(\"steel\", color=steel_c, metallic=0.90, roughness=0.28)",
            "後等速傳動半軸", "Rear Half Shafts", "chassis", "est", "將後永磁馬達扭力傳遞至後輪。", "高強合金鋼")
    cb.part("sway_bars", f"union([cyl(16, 1180, segs=14, axis=y) | move({f(X_FA - 135)}, 0, 275), cyl(16, 1180, segs=14, axis=y) | move({f(X_RA + 135)}, 0, 285)]) | mat(\"steel\", color=(0.28,0.30,0.34), metallic=0.85, roughness=0.36)",
            "前後防傾穩定桿", "Anti-Roll Sway Bars", "chassis", "est", "降低高重心 SUV 過彎側傾。", "彈簧鋼")

    # ---- 8. WHEELS & BRAKES (255/45R19 OD=712.1 mm, Ø355/Ø335 brakes!) ----
    wheel_l_def = tire_rim_expr(R_TIRE, W_TIRE, R_RIM, spoke_count=10, rim_w=241.3, lug_count=5, pcd=114.3, hub_r=32.0, offset_y=28.0, outer_side=1)
    cb.raw(f"_w_my_l = {wheel_l_def}")
    cb.part("wheel_fl", f"_w_my_l | move({f(X_FA)}, {f(Y_WHEEL)}, {f(Z_WHEEL)})",
            "左前 19 吋輪胎與輪圈", "Wheel FL (255/45R19)", "wheel", "official",
            "官方 255/45R19（計算外徑 712.1 mm，底面精確貼地 Y=0），19×9.5J ET45，5×114.3 mm 鎖附扭力 175 Nm。", "全季胎＋19 吋合金圈")
    cb.part("wheel_fr", f"(_w_my_l | rot(0, 0, 180)) | move({f(X_FA)}, {f(-Y_WHEEL)}, {f(Z_WHEEL)})",
            "右前 19 吋輪胎與輪圈", "Wheel FR (255/45R19)", "wheel", "official",
            "官方前輪距 1,636 mm（輪心 ±818 mm），軸距 2,890 mm。", "全季胎＋19 吋合金圈")
    cb.part("wheel_rl", f"_w_my_l | move({f(X_RA)}, {f(Y_WHEEL)}, {f(Z_WHEEL)})",
            "左後 19 吋輪胎與輪圈", "Wheel RL (255/45R19)", "wheel", "official",
            "拆下 Crossflow 氣動輪蓋後可見 10 輻合金圈與 5×114.3 螺帽。", "全季胎＋19 吋合金圈")
    cb.part("wheel_rr", f"(_w_my_l | rot(0, 0, 180)) | move({f(X_RA)}, {f(-Y_WHEEL)}, {f(Z_WHEEL)})",
            "右後 19 吋輪胎與輪圈", "Wheel RR (255/45R19)", "wheel", "official",
            "官方後輪距 1,636 mm，外徑 712.1 mm 貼齊地面基準。", "全季胎＋19 吋合金圈")

    cb.raw(f"_cov_my = {aero_cover_expr(R_RIM, blade_count=7)}")
    for tag, ax, side_s, zh_s in [
        ("fl", X_FA, 1, "左前"), ("fr", X_FA, -1, "右前"),
        ("rl", X_RA, 1, "左後"), ("rr", X_RA, -1, "右後"),
    ]:
        cb.part(f"aero_cover_{tag}", f"_cov_my | move({f(ax)}, {f(side_s * (Y_WHEEL + 108.0))}, {f(Z_WHEEL)})",
                f"{zh_s} Crossflow 氣動輪蓋", f"Crossflow Cover {tag.upper()}", "wheel", "official",
                "Juniper 專屬低風阻氣動輪圈蓋，可於「動態」一鍵拆卸檢視 10 輻合金裸圈。", "ABS 消光空力護蓋")

    for tag, ax, side_s, r_d, t_d, zh_s in [
        ("fl", X_FA, 1, 177.5, 25.0, "左前"), ("fr", X_FA, -1, 177.5, 25.0, "右前"),
        ("rl", X_RA, 1, 167.5, 20.0, "左後"), ("rr", X_RA, -1, 167.5, 20.0, "右後"),
    ]:
        by = side_s * (Y_WHEEL - 72.0)
        ox = -124.0 if ax > 0 else 120.0
        cal_h = 166 if ax > 0 else 142
        desc = f"官方通風煞車碟 Ø{int(r_d*2)}×{int(t_d)} mm，配{'固定式多活塞' if ax > 0 else '整合 EPB 單活塞浮動'}卡鉗。"
        cb.part(
            f"brake_{tag}",
            f"((cyl({f(r_d)}, {f(t_d)}, segs=36, axis=y) | move({f(ax)}, {f(by)}, {f(Z_WHEEL)})) | mat(\"brake_disc\", color=(0.58,0.60,0.64), metallic=0.90, roughness=0.30))"
            f" | add((box(102, 72, {cal_h}) | bevel(all, 12, segs=2) | move({f(ax + ox)}, {f(by + side_s * 12)}, {f(Z_WHEEL + 14)})) | mat(\"caliper\", color=(0.30,0.32,0.36), metallic=0.72, roughness=0.36))",
            f"{zh_s}通風煞車碟與卡鉗", f"Brake Assembly {tag.upper()}", "wheel", "official", desc, "通風鑄鐵碟＋鋁製卡鉗",
        )
        cb.part(
            f"hub_knuckle_{tag}",
            f"(cyl(94, 62, segs=18, axis=y) | move({f(ax)}, {f(side_s * (Y_WHEEL - 138.0))}, {f(Z_WHEEL)}) | add(box(112, 74, 225) | bevel(all, 8, segs=1) | move({f(ax)}, {f(side_s * (Y_WHEEL - 138.0))}, {f(Z_WHEEL)}))) | mat(\"alloy\", color=(0.48,0.52,0.56), metallic=0.84, roughness=0.35)",
            f"{zh_s}轉向節羊角", f"Hub Knuckle {tag.upper()}", "wheel", "est", "鋁合金轉向節與輪軸軸承座。", "鍛造鋁合金",
        )

    sculta_path = out_dir / "008_ModelY_Juniper.sculta"
    parts_path = proj_dir / "scripts/my_parts.json"
    glb_path = out_dir / "008_ModelY_Juniper.glb"
    png_path = out_dir / "008_ModelY_Juniper_quad.png"
    svg_path = out_dir / "008_ModelY_Juniper.svg"
    cb.write(sculta_path, parts_path)
    stats = eval_and_audit_sculta(sculta_path, glb_path, png_path, svg_path, cb.parts, cell_prefix="cell_my")
    (proj_dir / "scripts/my_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Model Y Juniper DONE: {len(cb.parts)} selectable parts, {stats['cell_count']} cells!")


if __name__ == "__main__":
    main()
