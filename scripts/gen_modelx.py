#!/usr/bin/env python3
"""Generate Tesla Model X Plaid (Tri-Motor, 6-Seat, True 2-Stage Falcon Wing Doors) Sculta model."""
import json
import math
from pathlib import Path
from sculta_car_lib import (
    CarBuilder, f, pt2, pt3, poly2, poly3,
    make_cross_section_2d, side_ring_2d, loft_expr, sheet_expr,
    beam_expr, tire_rim_expr, aero_cover_expr,
    battery_cells_expr, eval_and_audit_sculta,
)

# Official Tesla Owner's Manual (tesla.cn) — Model X Plaid
LEN = 5065.0
X_F = LEN * 0.5          # +2532.5
X_R = -LEN * 0.5         # -2532.5
FRONT_OH = 996.0
WHEELBASE = 2965.0
REAR_OH = 1104.0         # 996 + 2965 + 1104 = 5065.0 exact!
X_FA = X_F - FRONT_OH    # +1536.5
X_RA = X_FA - WHEELBASE  # -1428.5

W_BODY = 1999.0          # excl mirrors -> ±999.5
W_FOLD = 2072.0          # folded mirrors -> ±1036.0
W_EXT = 2271.0           # extended mirrors -> ±1135.5
Y_BODY = W_BODY * 0.5    # 999.5
Y_EXT = W_EXT * 0.5      # 1135.5
TRACK_F = 1705.0
TRACK_R = 1710.0
Y_WF = TRACK_F * 0.5     # 852.5
Y_WR = TRACK_R * 0.5     # 855.0

H_MED = 1680.0
GC_LOW, GC_MED, GC_HIGH = 146.0, 166.0, 206.0

# Staggered 20" Cyberstream Wheels: Front 265/45R20 (9.0J ET40), Rear 275/45R20 (10.0J ET35), 5x120 CB64.1
R_RIM = 20 * 25.4 * 0.5  # 254.0
W_TF, R_TF = 265.0, R_RIM + 265.0 * 0.45   # 373.25 -> OD = 746.5 mm
W_TR, R_TR = 275.0, R_RIM + 275.0 * 0.45   # 377.75 -> OD = 755.5 mm
Z_WF, Z_WR = R_TF, R_TR


def main():
    out_dir = Path("/home/ken/桌面/sculta_demo")
    proj_dir = Path("/home/ken/桌面/專案作品/Tesla_全車系3D展示_20261223")

    cb = CarBuilder("""# ==============================================================================
# Tesla Model X Plaid (Tri-Motor, 6-Seat, Falcon Wing Doors) — Sculta 參數化還原模型
# 單位: mm | 座標: Z 向上, 車頭 +X, 左側(駕駛座) +Y, 右側 -Y | 基準: Medium 氣壓懸吊
# 官方 tesla.cn 尺寸:
#   總長 5,065 mm (前懸 996 + 軸距 2,965 + 後懸 1,104 = 5,065 mm)
#   車寬 1,999 mm (不含鏡) / 折鏡 2,072 mm / 展鏡 2,271 mm
#   車高 1,680 mm (Medium; Low 1,660 / High 1,720) | 離地 146 / 166 / 206 mm
#   輪距 前 1,705 mm / 後 1,710 mm | 輪胎 前 265/45R20 / 後 275/45R20 (5×120)
#   煞車 前 Ø395×32 mm (4活塞 Brembo) / 後 Ø365×28 mm (單活塞 EPB)
#   電池 100 kWh (7,920 顆 18650 圓柱電芯, 5橫向模組 110s72p) | 1,020 hp 三馬達
#   螢幕 17" 中控 + 12.3" 儀表 + 9.4" 後座 | Yoke 方向盤 | 6 座獨立 2+2+2
# ==============================================================================""")

    cb.raw(f"""
X_F = {f(X_F)}
X_R = {f(X_R)}
X_FA = {f(X_FA)}
X_RA = {f(X_RA)}
Y_BODY = {f(Y_BODY)}
Y_WF = {f(Y_WF)}
Y_WR = {f(Y_WR)}
R_RIM = {f(R_RIM)}

paint_c  = (0.90, 0.91, 0.93)   # Pearl White Multi-Coat
trim_c   = (0.036, 0.040, 0.048)
clad_c   = (0.062, 0.066, 0.074)
glass_c  = (0.06, 0.10, 0.14)
rubber_c = (0.042, 0.045, 0.050)
rim_c    = (0.14, 0.15, 0.17)
aero_c   = (0.095, 0.10, 0.112)
alloy_c  = (0.66, 0.69, 0.74)
steel_c  = (0.44, 0.47, 0.52)
hv_org   = (0.95, 0.36, 0.05)
white_i  = (0.89, 0.88, 0.86)
seat_c   = (0.14, 0.145, 0.155)
plaid_r  = (0.84, 0.08, 0.10)
cyan_amb = (0.12, 0.84, 1.0)
red_led  = (0.96, 0.05, 0.05)

def arch_cut(cx, z0_e, z1_e, r_a, cz) = cyl(r_a, z1_e - z0_e, segs=44, axis=y) | move(cx, (z0_e + z1_e) * 0.5, cz)
""")

    # ---- 1. BODY (Wide SUV 1,999 mm + TRUE 2-Stage Falcon Wing Doors!) ----
    ff_secs = [
        (1060, side_ring_2d(235, 650, 1086, 875, 960, 992, 916)),
        (1360, side_ring_2d(235, 650, 1036, 882, 972, 999.5, 922)),
        (1536.5, side_ring_2d(235, 650, 1002, 882, 976, 999.5, 918)),
        (1880, side_ring_2d(260, 635, 938,  855, 955, 982, 898)),
        (2220, side_ring_2d(285, 615, 868,  790, 902, 935, 855)),
        (2445, side_ring_2d(325, 595, 795,  680, 775, 815, 745)),
    ]
    cb.part(
        "front_fender_l",
        f"(({loft_expr(ff_secs)}) | cut(arch_cut(X_FA, 740, 1060, 428, {f(Z_WF)})) | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.35, roughness=0.20)",
        "左前寬體葉子板", "Front Fender L", "body", "official",
        "旗艦 SUV 寬體外廓，定義官方不含鏡總寬 1,999 mm（±999.5 mm）。", "珍珠白多層烤漆",
    )
    cb.part("front_fender_r", "front_fender_l | scale(1, -1, 1)", "右前寬體葉子板", "Front Fender R", "body", "official",
            "右側寬體前葉子板，精確對齊官方車寬 1,999 mm。", "珍珠白多層烤漆")

    rq_secs = [
        (-2448, side_ring_2d(345, 715, 1142, 720, 825, 885, 796)),
        (-2100, side_ring_2d(305, 705, 1164, 835, 920, 968, 880)),
        (-1740, side_ring_2d(255, 685, 1168, 875, 966, 995, 912)),
        (-1428.5, side_ring_2d(245, 685, 1165, 885, 976, 999.5, 920)),
        (-1120, side_ring_2d(240, 670, 1152, 885, 968, 997, 918)),
        (-955,  side_ring_2d(235, 660, 1142, 880, 960, 990, 915)),
    ]
    cb.part(
        "rear_quarter_l",
        f"(({loft_expr(rq_secs)}) | cut(arch_cut(X_RA, 740, 1060, 434, {f(Z_WR)})) | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.35, roughness=0.20)",
        "左後寬體側圍", "Rear Quarter L", "body", "official",
        "後輪拱寬體外張銜接 275/45R20 寬胎，支撐第三排座艙與電動尾門。", "珍珠白多層烤漆",
    )
    cb.part("rear_quarter_r", "rear_quarter_l | scale(1, -1, 1)", "右後寬體側圍", "Rear Quarter R", "body", "official",
            "右側寬體後輪拱側圍，對齊官方車寬 1,999 mm。", "珍珠白多層烤漆")

    # Auto-presenting front doors
    dfl_secs = [
        (42,   side_ring_2d(260, 665, 1114, 926, 964, 994, 924)),
        (555,  side_ring_2d(260, 658, 1102, 926, 966, 996, 924)),
        (1054, side_ring_2d(260, 650, 1086, 926, 960, 992, 918)),
    ]
    def make_door_mx(secs, sgn, cx, l_card, h_card, z_card, w_trim, z_trim, h_trim, hx, hz):
        skin = f"({loft_expr(secs)} | smooth(45))"
        if sgn < 0:
            skin = f"({skin} | scale(1, -1, 1))"
        return (
            f"({skin} | mat(\"paint\", color=paint_c, metallic=0.35, roughness=0.20))"
            f" | add(box({l_card}, 40, {h_card}) | bevel(sharp, 10, segs=1) | move({cx}, {sgn * 898}, {z_card}) | mat(\"clad\", color=(0.085,0.09,0.10), roughness=0.72))"
            f" | add(box({w_trim}, 22, {h_trim}) | move({cx}, {sgn * 876}, {z_trim}) | mat(\"white_i\", color=white_i, roughness=0.55))"
            f" | add(box(170, 14, 28) | bevel(all, 4, segs=1) | move({hx}, {sgn * 992}, {hz}) | mat(\"trim\", color=trim_c, metallic=0.45, roughness=0.26))"
        )
    cb.part(
        "door_fl",
        make_door_mx(dfl_secs, 1, 555, 940, 650, 685, 880, 975, 76, 190, 995),
        "左前自動感應電動門", "Auto-Present Front Door L", "body", "official",
        "Model X 招牌自動感應迎賓前門（靠近自動開啟，踩煞車自動關門）；動態面板可開啟 62°。", "鋁合金外板＋電動驅動機構",
    )
    cb.part(
        "door_fr",
        make_door_mx(dfl_secs, -1, 555, 940, 650, 685, 880, 975, 76, 190, 995),
        "右前自動感應電動門", "Auto-Present Front Door R", "body", "official",
        "右前電動迎賓車門，含無框車窗與右後視鏡連動開啟。", "鋁合金外板＋電動驅動機構",
    )

    # ★ TRUE 2-STAGE ARTICULATED FALCON WING DOORS (Roof Hinge + Elbow Hinge!) ★
    # Roof center spine leaves y in [-140, 140], upper Falcon wing spans y from ±145 to ±725 at roof z=1672..1658!
    # Lower Falcon panel spans z=260..1142, y=924..996, x=-948..+32!
    # Upper elbow glass/frame spans from (y=725, z=1660) down to (y=924, z=1142)!
    def falcon_upper(sgn):
        grid = [
            [(-945, sgn * 148, 1662), (-460, sgn * 148, 1678), (28, sgn * 148, 1674)],
            [(-945, sgn * 450, 1650), (-460, sgn * 450, 1666), (28, sgn * 450, 1662)],
            [(-945, sgn * 725, 1632), (-460, sgn * 725, 1648), (28, sgn * 725, 1644)],
        ]
        if sgn < 0:
            grid = list(reversed(grid))
        sensor = f"box(72, 42, 22) | bevel(all, 6, segs=1) | move(-460, {f(sgn * 710)}, 1654) | mat(\"trim\", color=trim_c, roughness=0.35)"
        return f"({sheet_expr(grid, t=22.0)} | mat(\"paint\", color=paint_c, metallic=0.35, roughness=0.20)) | add({sensor})"

    cb.part("falcon_upper_l", falcon_upper(1), "左鷹翼門上臂頂板", "Falcon Wing Upper L", "body", "official",
            "雙節式鷹翼門（Falcon Wing Door）上段鋁合金頂板＋超音波防撞感測器！點擊「鷹翼門」體驗真實雙鉸鏈上掀展開！", "鋁合金骨架＋超音波感測器")
    cb.part("falcon_upper_r", falcon_upper(-1), "右鷹翼門上臂頂板", "Falcon Wing Upper R", "body", "official",
            "右後雙節式鷹翼門上段頂板，與左門共用車頂中央高剛性鋼骨縱樑。", "鋁合金骨架＋超音波感測器")

    fll_secs = [
        (-946, side_ring_2d(260, 675, 1142, 926, 964, 996, 924)),
        (-460, side_ring_2d(260, 670, 1128, 926, 966, 997, 924)),
        (32,   side_ring_2d(260, 665, 1114, 926, 964, 995, 924)),
    ]
    cb.part(
        "falcon_lower_l",
        make_door_mx(fll_secs, 1, -460, 900, 660, 695, 850, 998, 74, -72, 1010),
        "左鷹翼門下段門體", "Falcon Wing Lower L", "body", "official",
        "透過肘部雙鉸鏈連桿於開啟時自動垂直內摺，狹窄車位僅需約 30 cm 側邊空間即可進出二/三排！", "鋁合金外板＋防夾膠條",
    )
    cb.part(
        "falcon_lower_r",
        make_door_mx(fll_secs, -1, -460, 900, 660, 695, 850, 998, 74, -72, 1010),
        "右鷹翼門下段門體", "Falcon Wing Lower R", "body", "official",
        "右後雙節式鷹翼門下段門體，開啟時隨上臂同步雙關節展開。", "鋁合金外板＋防夾膠條",
    )

    # Hood (x: 1060 .. 2445)
    hood_grid = [
        [(1065, -868, 1084), (1500, -876, 1008), (1960, -836, 922), (2320, -748, 834), (2450, -580, 772)],
        [(1065, 0,    1098), (1500, 0,    1028), (1960, 0,    944), (2320, 0,    854), (2470, 0,    788)],
        [(1065, 868,  1084), (1500, 876,  1008), (1960, 836,  922), (2320, 748,  834), (2450, 580,  772)],
    ]
    cb.part("frunk_hood", f"({sheet_expr(hood_grid, t=18.0)} | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.35, roughness=0.20)",
            "前備箱蓋 (183 L)", "Front Hood", "body", "official", "寬闊鋁合金前蓋，掀開露出官方 183 L 前備箱空間。", "沖壓鋁合金烤漆")

    # Power liftgate + active wing spoiler (x_hinge = -1820, z_hinge = 1522)
    lg_panel = loft_expr([
        (-2526, make_cross_section_2d(700, 710, 790, 945, 765, 1140, 705, 1156, crown=12, bot_chamf=24)),
        (-2400, make_cross_section_2d(745, 710, 825, 960, 795, 1158, 725, 1180, crown=14, bot_chamf=24)),
        (-2325, make_cross_section_2d(750, 1055, 810, 1125, 785, 1190, 715, 1205, crown=12, bot_chamf=18)),
    ])
    wing_sup = "((box(42, 22, 82) | move(-2320, 460, 1218)) | mirror(y)) | mat(\"trim\", color=trim_c, roughness=0.32)"
    wing_blade = "box(170, 1340, 22) | bevel(all, 8, segs=2) | rot(0, -10, 0) | move(-2355, 0, 1265) | mat(\"trim\", color=(0.05,0.055,0.064), metallic=0.45, roughness=0.26)"
    cb.part(
        "liftgate",
        f"(({lg_panel} | smooth(42)) | mat(\"paint\", color=paint_c, metallic=0.35, roughness=0.20)) | add({wing_sup}) | add({wing_blade})",
        "電動掀背尾門與主動尾翼", "Power Liftgate & Wing", "body", "official",
        "高開啟高度電動掀背尾門（官方全開最高約 2.5 m），附 Plaid 專屬車速感應式雙柱尾翼。", "鋁鋼複合＋碳黑尾翼",
    )

    # Plaid Badge
    cb.part(
        "plaid_badge",
        "box(8, 124, 34) | bevel(sharp, 2, segs=1) | move(-2533, -460, 955) | mat(\"plaid_red\", color=plaid_r, metallic=0.65, roughness=0.22)",
        "Plaid 格紋立體徽章", "Plaid Rear Badge", "body", "official", "1,020 hp 三馬達旗艦專屬紅黑格紋金屬徽章，隨尾門連動開啟。", "陽極金屬浮雕",
    )

    # Front Bumper (exact X_F = +2532.5 mm!)
    fb_secs = [
        (2250, make_cross_section_2d(780, 200, 930, 430, 900, 680, 790, 770, crown=8, bot_chamf=48)),
        (2450, make_cross_section_2d(710, 218, 845, 455, 800, 685, 675, 756, crown=6, bot_chamf=48)),
        (2532.5, make_cross_section_2d(480, 255, 610, 455, 580, 655, 490, 708, crown=4, bot_chamf=36)),
    ]
    cb.part(
        "front_bumper",
        f"(({loft_expr(fb_secs)} | cut(box(130, 980, 130) | move(2518, 0, 315)) | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.35, roughness=0.20))"
        f" | add(box(32, 950, 114) | bevel(all, 10, segs=1) | move(2492, 0, 315) | mat(\"clad\", color=clad_c, roughness=0.72))"
        f" | add(box(190, 1360, 26) | bevel(all, 6, segs=1) | move(2415, 0, 208) | mat(\"trim\", color=trim_c, roughness=0.45))",
        "Plaid 運動化前保險桿", "Front Bumper (Plaid)", "body", "official",
        "前緣精確落在 +2,532.5 mm，加大前下進氣口供應 1,020 hp 三馬達與 100 kWh 散熱需求。", "烤漆保桿＋主動格柵",
    )

    # Rear Bumper (exact X_R = -2532.5 mm!)
    rb_secs = [
        (-2532.5, make_cross_section_2d(540, 270, 680, 480, 665, 695, 595, 718, crown=4, bot_chamf=34)),
        (-2435, make_cross_section_2d(725, 240, 865, 495, 840, 716, 745, 738, crown=4, bot_chamf=40)),
        (-2195, make_cross_section_2d(840, 220, 965, 490, 940, 734, 835, 756, crown=4, bot_chamf=45)),
    ]
    cb.part(
        "rear_bumper",
        f"(({loft_expr(rb_secs)} | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.35, roughness=0.20))"
        f" | add(box(250, 1420, 128) | bevel(all, 18, segs=2) | move(-2395, 0, 286) | mat(\"clad\", color=clad_c, roughness=0.76))"
        f" | add(union([box(185, 18, 68) | move(-2430, -460 + i * 230, 260) for i in range(5)]) | mat(\"trim\", color=trim_c, roughness=0.52))",
        "後保險桿與導流擴散器", "Rear Bumper & Diffuser", "body", "official",
        "後緣精確落在 -2,532.5 mm，整合五鰭式導流擴散器與隱藏拖車鉤蓋（最大拖曳 2,268 kg）。", "烤漆保桿＋消光擴散器",
    )

    # Wheel arch claddings, rockers, underbody
    for tag, ax, side_s, r_a, cz, zh_s in [
        ("fl", X_FA, 1, 440, Z_WF, "左前"), ("fr", X_FA, -1, 440, Z_WF, "右前"),
        ("rl", X_RA, 1, 446, Z_WR, "左後"), ("rr", X_RA, -1, 446, Z_WR, "右後"),
    ]:
        cb.part(
            f"fender_flare_{tag}",
            f"(pipe({r_a}, {r_a - 28}, 58, segs=44) | rot(90, 0, 0) | cut(box(1060, 150, 600) | move(0, 0, -300)) | move({f(ax)}, {f(side_s * (Y_BODY - 18.0))}, {f(cz)})) | mat(\"clad\", color=clad_c, roughness=0.78)",
            f"{zh_s}輪拱飾條", f"Wheel Arch Trim {tag.upper()}", "body", "est", "包覆 20 吋寬胎上緣之消光黑輪拱護板。", "消光防刮聚合物",
        )
    cb.part("rocker_panels", "((box(2120, 92, 130) | bevel(sharp, 12, segs=1) | move(55, 960, 226)) | mirror(y)) | mat(\"clad\", color=clad_c, roughness=0.78)",
            "雙側裙護板", "Side Rocker Panels", "body", "est", "保護 100 kWh 電池包兩側之加厚側裙護板。", "消光防刮聚合物")
    cb.part("aero_underbody", "(box(3820, 1600, 18) | move(40, 0, 178)) | mat(\"clad\", color=(0.05,0.054,0.06), roughness=0.82)",
            "底部平整空力護板", "Aero Underbody Panels", "body", "est", "全平整底盤整流護板，讓大型 SUV 仍具 Cd 0.24 低風阻係數。", "增強複合護板")

    # Central roof spine (holds Falcon Wing Door hinges!) + A/B/C/D pillars
    spine = "box(1040, 290, 44) | bevel(all, 14, segs=2) | move(-458, 0, 1658)"
    a_p_l = beam_expr((1058, 868, 1086), (110, 720, 1666), 66, 44)
    a_p_r = beam_expr((1058, -868, 1086), (110, -720, 1666), 66, 44)
    b_p_l = beam_expr((38, 920, 1114), (36, 728, 1664), 84, 38)
    b_p_r = beam_expr((38, -920, 1114), (36, -728, 1664), 84, 38)
    c_p_l = beam_expr((-960, 910, 1142), (-960, 725, 1648), 96, 42)
    c_p_r = beam_expr((-960, -910, 1142), (-960, -725, 1648), 96, 42)
    d_p_l = beam_expr((-2080, 840, 1166), (-1820, 712, 1522), 105, 44)
    d_p_r = beam_expr((-2080, -840, 1166), (-1820, -712, 1522), 105, 44)
    r_rear_l = "tube([(-960, 725, 1648), (-1420, 720, 1608), (-1820, 712, 1522)], r=28)"
    r_rear_r = "tube([(-960, -725, 1648), (-1420, -720, 1608), (-1820, -712, 1522)], r=28)"
    hdr_f = "box(86, 1440, 38) | move(110, 0, 1660)"
    hdr_r = "box(92, 1420, 42) | move(-1820, 0, 1516)"
    cb.part(
        "pillars_frame",
        f"union([{spine}, {a_p_l}, {a_p_r}, {b_p_l}, {b_p_r}, {c_p_l}, {c_p_r}, {d_p_l}, {d_p_r}, {r_rear_l}, {r_rear_r}, {hdr_f}, {hdr_r}]) | mat(\"trim\", color=trim_c, metallic=0.30, roughness=0.36)",
        "車頂雙鉸鏈脊樑與支柱骨架", "Roof Spine & Pillars", "body", "teardown",
        "鷹翼門中央高剛性雙鉸鏈承重脊樑＋硼鋼 A/B/C/D 柱，無傳統側邊車頂樑讓後排視野極度開闊。", "熱成型硼鋼骨架",
    )

    # Side Mirrors (exact extended width 2,271 mm -> ±1,135.5 mm!)
    def make_mirror(sgn):
        my_in = sgn * 926.0
        my_out = sgn * Y_EXT
        my_mid = (my_in + my_out) * 0.5
        mw = abs(my_out - my_in)
        return (
            f"((box(156, {f(mw - 4)}, 96) | bevel(all, 28, segs=3) | move(805, {f(my_mid - sgn * 2)}, 1152))"
            f" | add(box(72, 102, 36) | rot({f(sgn * 18)}, 0, 0) | move(835, {f(sgn * 940)}, 1098))"
            f" | mat(\"paint\", color=paint_c, metallic=0.35, roughness=0.20))"
            f" | add(box(14, {f(mw - 26)}, 76) | move(726, {f(my_mid)}, 1152) | mat(\"mirror_glass\", color=(0.56,0.64,0.74), metallic=0.95, roughness=0.05))"
        )
    cb.part("mirror_l", make_mirror(1), "左側後視鏡", "Side Mirror L", "body", "official",
            "展開外緣精確為 +1,135.5 mm（全車含鏡寬 2,271 mm）；支援收折（折鏡寬 2,072 mm）與隨左前門開啟。", "烤漆殼＋防眩鏡片")
    cb.part("mirror_r", make_mirror(-1), "右側後視鏡", "Side Mirror R", "body", "official",
            "展開外緣精確為 -1,135.5 mm，隨右前電動門連動開啟。", "烤漆殼＋防眩鏡片")

    cb.part(
        "hw4_cameras",
        "union([cyl(13, 24, segs=16, axis=x) | move(2522, 0, 620), cyl(12, 22, segs=16, axis=x) | move(-2448, 0, 1045), "
        "(box(86, 26, 36) | bevel(all, 4, segs=1) | move(1180, 990, 932) | mirror(y)), "
        "(box(26, 14, 44) | move(36, 838, 1390) | mirror(y)), "
        "box(160, 230, 50) | bevel(all, 8, segs=1) | rot(0, 32, 0) | move(520, 0, 1445)]) | mat(\"trim\", color=(0.025,0.028,0.032), metallic=0.52, roughness=0.22)",
        "HW4 自動輔助駕駛鏡頭組", "HW4 Autopilot Cameras", "body", "est", "全車環景與前擋三鏡頭模組，支援 FSD 自動輔助駕駛。", "亮黑光學模組",
    )
    cb.part(
        "charge_port",
        "(box(130, 18, 118) | bevel(all, 6, segs=1) | move(-2270, 868, 965) | mat(\"trim\", color=trim_c, roughness=0.35))"
        " | add(cyl(24, 18, segs=20, axis=y) | move(-2270, 876, 965) | mat(\"led_cyan\", color=cyan_amb, emissive=(0.12,0.85,1.0)))",
        "左後充電孔蓋", "Charge Port Door", "body", "est", "隱藏於左後尾燈側邊，支援 250 kW 超充。", "亮黑飾蓋＋狀態 LED",
    )

    # ---- 2. GLASS (MASSIVE Panoramic Helicopter Windshield!) ----
    ws_grid = [
        [(1065, -860, 1086), (620, -792, 1386), (110, -718, 1666)],
        [(1085, 0,    1102), (630, 0,    1405), (110, 0,    1680)],
        [(1065, 860,  1086), (620, 792,  1386), (110, 718,  1666)],
    ]
    cb.part("windshield", f"{sheet_expr(ws_grid, t=12.0)} | mat(\"glass\", color=glass_c, metallic=0.08, roughness=0.04, alpha=0.36, transmission=0.64)",
            "巨型全景延伸前擋 (Big Sky)", "Panoramic Windshield", "glass", "official",
            "量產車史上最大一體成型延伸前擋玻璃，自引擎蓋上緣一路越過前排乘客頭頂（頂點精確對齊 Medium 總高 1,680 mm）！", "漸層隔熱夾層玻璃")

    # Rear roof glass between Falcon Doors & Liftgate
    rr_grid = [
        [(-960, -718, 1646), (-1420, -712, 1606), (-1820, -708, 1520)],
        [(-960, 0,    1660), (-1420, 0,    1620), (-1820, 0,    1532)],
        [(-960, 718,  1646), (-1420, 712,  1606), (-1820, 708,  1520)],
    ]
    cb.part("glass_roof_rear", f"{sheet_expr(rr_grid, t=12.0)} | mat(\"glass\", color=(0.05,0.08,0.11), roughness=0.04, alpha=0.40, transmission=0.58)",
            "第三排後段天窗玻璃", "Rear Cargo Glass Roof", "glass", "est", "銜接鷹翼門脊樑與後掀背尾門間之隔熱玻璃頂。", "UV/IR 隔熱玻璃")

    rg_grid = [
        [(-1820, -708, 1518), (-2325, -710, 1204)],
        [(-1820, 0,    1528), (-2338, 0,    1214)],
        [(-1820, 708,  1518), (-2325, 710,  1204)],
    ]
    cb.part("rear_glass", f"{sheet_expr(rg_grid, t=12.0)} | mat(\"glass\", color=glass_c, roughness=0.04, alpha=0.38, transmission=0.60)",
            "掀背尾門後擋玻璃", "Rear Liftgate Glass", "glass", "est", "隨電動尾門同步掀起的傾斜大視野後窗。", "強化深色隔熱玻璃")

    win_fl_grid = [
        [(1025, 914, 1086), (550, 922, 1102), (48, 922, 1114)],
        [(112, 722, 1660), (75, 726, 1662), (36, 728, 1660)],
    ]
    cb.part("win_fl", f"{sheet_expr(win_fl_grid, t=10.0)} | mat(\"glass\", color=glass_c, roughness=0.04, alpha=0.36, transmission=0.64)",
            "左前無框車窗", "Door Glass FL", "glass", "est", "隨左前電動門連動旋開。", "雙層隔音玻璃")
    cb.part("win_fr", "win_fl | scale(1, -1, 1)", "右前無框車窗", "Door Glass FR", "glass", "est", "隨右前電動門連動旋開。", "雙層隔音玻璃")

    # Falcon Wing integrated side/elbow glass (attached to falcon_lower!)
    win_fll_grid = [
        [(28, 922, 1114), (-460, 922, 1128), (-940, 918, 1142)],
        [(28, 726, 1640), (-460, 726, 1644), (-940, 724, 1630)],
    ]
    cb.part("win_rl", f"{sheet_expr(win_fll_grid, t=10.0)} | mat(\"glass\", color=glass_c, roughness=0.04, alpha=0.38, transmission=0.62)",
            "左鷹翼門側弧車窗", "Falcon Wing Glass L", "glass", "official", "隨左鷹翼門下段一併彎折上掀的標誌性環繞車窗。", "深色隔熱強化玻璃")
    cb.part("win_rr", "win_rl | scale(1, -1, 1)", "右鷹翼門側弧車窗", "Falcon Wing Glass R", "glass", "official", "隨右鷹翼門下段連動開啟之環繞車窗。", "深色隔熱強化玻璃")

    # Quarter 3rd row fixed windows
    qwin_l = [
        [(-960, 910, 1142), (-1450, 882, 1164), (-2050, 838, 1168)],
        [(-960, 725, 1642), (-1420, 720, 1600), (-1820, 712, 1518)],
    ]
    cb.part("win_quarter_l", f"{sheet_expr(qwin_l, t=10.0)} | mat(\"glass\", color=glass_c, roughness=0.04, alpha=0.42, transmission=0.56)",
            "左第三排固定三角窗", "3rd Row Quarter Glass L", "glass", "est", "確保 6 座第三排乘客依然保有充裕採光。", "隱私隔熱玻璃")
    cb.part("win_quarter_r", "win_quarter_l | scale(1, -1, 1)", "右第三排固定三角窗", "3rd Row Quarter Glass R", "glass", "est", "右側第三排隱私三角窗。", "隱私隔熱玻璃")

    # ---- 3. LIGHTS ----
    cb.part("headlights", "((box(140, 390, 68) | bevel(all, 18, segs=2) | rot(0, -10, -22) | move(2420, 635, 742)) | mirror(y)) | mat(\"headlight\", color=(1.0,0.98,0.93), emissive=(0.95,0.94,0.90))",
            "矩陣式 LED 主頭燈", "Matrix LED Headlights", "light", "official", "自適應光束主頭燈，內建銳利 L 型日行燈光刃。", "矩陣式 LED")
    cb.part("front_drl_bar", "((box(32, 340, 18) | rot(0, 0, -22) | move(2472, 628, 766)) | mirror(y)) | mat(\"drl\", color=(1.0,0.99,0.96), emissive=(1.0,0.98,0.94))",
            "LED 眉狀日行燈條", "Signature DRL Blades", "light", "est", "強化車頭旗艦寬闊視覺的銳利白光導光眉燈。", "高亮度白光 LED")
    cb.part("front_fog_lights", "((box(28, 175, 22) | move(2476, 615, 385)) | mirror(y)) | mat(\"drl\", color=(0.96,0.98,1.0), emissive=(0.82,0.88,1.0))",
            "前下霧燈與導光飾條", "Front Fog Lights", "light", "est", "整合於前保桿兩側氣簾入口內的低位置輔助霧燈。", "白光 LED 霧燈")
    cb.part("rear_lightbar", "((box(42, 460, 84) | bevel(all, 16, segs=2) | move(-2485, 585, 1005)) | mirror(y) | add(box(24, 1520, 20) | move(-2515, 0, 1008))) | mat(\"taillight\", color=red_led, emissive=(1.0,0.06,0.04))",
            "Model X 尾燈與燻黑飾條", "Rear LED Taillights", "light", "official", "立體 LED 尾燈總成，隨掀背尾門一體設計。", "紅光 LED 光帶")
    cb.part("high_mount_stop", "box(24, 480, 16) | move(-2320, 0, 1214) | mat(\"marker_red\", color=red_led, emissive=(0.95,0.04,0.03))",
            "高位第三煞車燈", "Center Stop Light", "light", "est", "位於主動尾翼下方之高亮度煞車燈條。", "紅光 LED")

    # ---- 4. CARGO ----
    cb.part("frunk_tub", "box(720, 1180, 340) | bevel(all, 45, segs=2) | shell(16, open_top=true) | move(1880, 0, 680) | mat(\"vault\", color=(0.09,0.096,0.105), roughness=0.76)",
            "前備箱儲物槽 (183 L)", "Frunk Tub (183 L)", "cargo", "official", "官方前備箱容積 183 L，寬深足以平放登機箱與露營器材。", "耐衝擊複合塑槽")
    cb.part("trunk_bay", "box(780, 1340, 310) | bevel(all, 28, segs=2) | shell(16, open_top=true) | move(-2050, 0, 565) | mat(\"vault\", color=(0.088,0.092,0.10), roughness=0.80)",
            "後行李廂空間 (最大 2,654 L)", "Rear Cargo Area", "cargo", "official", "6 座折疊後最大裝載容積可達 2,410–2,654 L（依量測基準）。", "植絨耐磨內襯")
    cb.part("sub_trunk", "box(420, 1080, 150) | bevel(all, 20, segs=2) | shell(12, open_top=true) | move(-2220, 0, 372) | mat(\"vault\", color=(0.075,0.08,0.088), roughness=0.80)",
            "後廂地板下隱蔽格", "Rear Sub-Trunk", "cargo", "est", "收納充電轉接頭、急救包與小型工具。", "防水複合塑槽")
    cb.part("tow_hitch", "(box(210, 72, 72) | cut(box(225, 50, 50)) | move(-2420, 0, 345) | add(box(95, 1140, 82) | move(-2320, 0, 345))) | mat(\"steel\", color=(0.20,0.22,0.25), metallic=0.84, roughness=0.38)",
            "原廠 2 吋拖車鉤座", "Factory Tow Hitch", "cargo", "official", "Model X Plaid 最大拖曳能力達 2,268 kg (5,000 lb)；拖曳模式自動升至最高懸吊。", "結構碳鋼")

    # ---- 5. CABIN (6-Seat 2+2+2 Captain's Chairs + Yoke + 3 Screens!) ----
    cb.part("cabin_floor", "(box(2950, 1560, 26) | move(-280, 0, 378)) | mat(\"clad\", color=(0.075,0.08,0.09), roughness=0.84)",
            "三排平坦純電地坪", "Flat 3-Row Floor", "cabin", "est", "無排氣隆起的 6 座平坦地坪，提供第二排走道直通第三排。", "聲學地毯")
    cb.part("dashboard", "(box(480, 1620, 215) | bevel(sharp, 16, segs=2) | move(910, 0, 985) | mat(\"dash\", color=(0.10,0.105,0.115), roughness=0.68)) | add(box(195, 1590, 40) | move(755, 0, 945) | mat(\"white_i\", color=white_i, roughness=0.55))",
            "旗艦水平碳纖／白飾儀表台", "Flagship Dashboard", "cabin", "est", "寬闊開放的前景視野，配合無邊框出風口與環艙氛圍燈。", "軟質皮面＋飾板")
    cb.part("cabin_ambient", "union([box(16, 1560, 12) | move(675, 0, 1002), (box(2250, 12, 12) | move(40, 842, 1018) | mirror(y))]) | mat(\"ambient\", color=cyan_amb, emissive=(0.10,0.78,1.0))",
            "環艙氛圍燈", "Ambient Lightbar", "cabin", "est", "可於動態面板即時切換 6 種座艙燈色。", "RGB LED 光纖條")
    cb.part("screen_front", "box(22, 376, 222) | bevel(all, 6, segs=1) | rot(0, -8, 0) | move(635, 0, 1068) | mat(\"screen\", color=(0.06,0.11,0.18), metallic=0.25, roughness=0.08, emissive=(0.08,0.24,0.38))",
            "17 吋電動旋轉中控螢幕", "17\" Tilting Display", "cabin", "official", "官方 17 吋橫式 2200×1300 高亮觸控螢幕（約 376×222 mm），可電動左右偏轉。", "鋼化防眩光螢幕")
    cb.part("screen_cluster", "box(18, 294, 126) | bevel(all, 4, segs=1) | rot(0, -14, 0) | move(785, 425, 1105) | mat(\"screen\", color=(0.05,0.10,0.16), roughness=0.08, emissive=(0.08,0.22,0.36))",
            "12.3 吋駕駛儀表螢幕", "12.3\" Instrument Cluster", "cabin", "official", "專為駕駛視野配置的全數位 12.3 吋儀表，顯示 AP 視覺與 Plaid 彈射動力曲線。", "高解析度液晶儀表")
    cb.part("screen_rear", "box(16, 202, 127) | bevel(all, 4, segs=1) | rot(0, 14, 0) | move(-320, 0, 775) | mat(\"screen\", color=(0.06,0.11,0.18), roughness=0.08, emissive=(0.07,0.22,0.34))",
            "9.4 吋後排娛樂螢幕", "9.4\" Rear Display", "cabin", "official", "官方 9.4 吋後座專屬觸控螢幕（約 202×127 mm），整合空調與遊戲影音。", "鋼化觸控螢幕")
    # Yoke Steering Wheel!
    cb.part(
        "yoke_wheel",
        "((box(32, 370, 198) | bevel(all, 18, segs=3) | cut(box(52, 260, 130) | bevel(all, 14, segs=2)) | cut(box(58, 390, 90) | move(0, 0, 108)))"
        " | add(box(38, 165, 92) | bevel(all, 14, segs=2) | move(0, 0, -20))"
        " | add(cyl(40, 230, segs=18, axis=x) | move(120, 0, 0))) | rot(0, -18, 0) | move(530, 425, 1035) | mat(\"steer\", color=(0.075,0.08,0.09), roughness=0.55)",
        "Yoke 平頂矩形方向盤", "Yoke Steering Wheel", "cabin", "official", "Model X Plaid 招牌無上緣 Yoke 設計，讓 12.3 吋儀表與全景前擋視野完全無遮蔽。", "真皮包覆＋觸控鍵",
    )
    cb.part("center_console", "(box(920, 340, 325) | bevel(sharp, 16, segs=2) | move(190, 0, 575) | mat(\"dash\", color=(0.10,0.105,0.115), roughness=0.66)) | add(box(380, 300, 22) | rot(0, -8, 0) | move(470, 0, 755) | mat(\"clad\", color=clad_c, roughness=0.84))",
            "中央扶手箱與滑蓋置杯", "Center Console", "cabin", "est", "雙手機無線快充板、大容量滑蓋置物箱。", "軟質包覆＋絨面墊")

    def seat_box(sx, sy, bw=490, bh=590):
        return (
            f"union([box(510, {bw}, 122) | bevel(all, 30, segs=2) | move({sx}, {sy}, 548), "
            f"box(126, {bw - 10}, {bh}) | bevel(all, 26, segs=2) | rot(0, -15, 0) | move({sx - 245}, {sy}, {548 + bh * 0.54:.1f}), "
            f"box(96, 230, 175) | bevel(all, 20, segs=2) | rot(0, -12, 0) | move({sx - 340}, {sy}, {548 + bh + 60:.1f})]) | mat(\"seat\", color=seat_c, roughness=0.66)"
        )
    cb.part("seats_front_l", seat_box(220, 425), "左前運動通風駕駛座", "Front Seat L", "cabin", "official",
            "官方第一排頭部 1,059 mm、腿部 1,046 mm、肩寬 1,543 mm。", "透氣素皮＋電動骨架")
    cb.part("seats_front_r", seat_box(220, -425), "右前運動通風副駕座", "Front Seat R", "cabin", "official",
            "右前通風加熱座椅，獨立電動滑軌。", "透氣素皮＋電動骨架")
    # 2nd Row Captain's Chairs (6-seat layout signature!)
    cb.part("seats_row2_l", seat_box(-520, 435, bw=470, bh=580), "左二排獨立船長椅", "2nd Row Captain L", "cabin", "official",
            "6 座版標配！官方二排頭部 1,040 mm、腿部 1,012 mm，單柱底座釋放超寬敞中央走道。", "透氣素皮＋單柱電動座")
    cb.part("seats_row2_r", seat_box(-520, -435, bw=470, bh=580), "右二排獨立船長椅", "2nd Row Captain R", "cabin", "official",
            "右側獨立電動船長椅，鷹翼門全開後站姿進出極為從容。", "透氣素皮＋單柱電動座")
    # 3rd Row 2 Seats
    cb.part("seats_row3", f"({seat_box(-1320, 325, bw=420, bh=480)}) | add({seat_box(-1320, -325, bw=420, bh=480)})",
            "第三排雙獨立折疊座椅", "3rd Row Twin Seats", "cabin", "official",
            "官方三排頭部 944 mm、腿部 820 mm、肩寬 1,033 mm；可 50/50 放平擴充後廂。", "透氣素皮＋折疊鋼骨")
    cb.part("audio_speakers", "union([(cyl(80, 20, segs=18, axis=y) | move(660, 880, 610) | mirror(y)), box(230, 390, 155) | bevel(all, 12, segs=2) | move(-2080, 560, 560)]) | mat(\"steel\", color=(0.24,0.27,0.32), metallic=0.72, roughness=0.35)",
            "22 揚聲器主動降噪音響", "22-Speaker Audio", "cabin", "official", "960W 22 揚聲器音響與道路主動降噪 (ANC) 系統。", "複合單體＋重低音")

    # ---- 6. POWERTRAIN (100 kWh 5-Module 18650 Pack + Tri-Motor Plaid 1,020 hp!) ----
    cb.part(
        "battery_pack",
        "(box(2620, 1540, 26) | move(55, 0, 190))"
        " | add(box(2620, 1540, 128) | shell(30, open_top=true) | move(55, 0, 242))"
        " | add(union([box(24, 1480, 102) | move(-720 + i * 510, 0, 250) for i in range(4)])) | mat(\"battery\", color=(0.14,0.16,0.20), metallic=0.64, roughness=0.40)",
        "100 kWh 5 模組電池包外殼", "100 kWh Plaid Pack", "powertrain", "teardown",
        "Munro 拆解確認：Plaid 採用 5 組橫向壓鑄鋁隔離模組，總容量 100 kWh（可用 ~95 kWh），承受 2,300A 超過 1 MW 放電！", "壓鑄鋁鋼結構箱體",
    )
    # ★ 5 TRANSVERSE MODULES of real 18650 cells (Ø18×65 mm)!
    mods_5 = [
        (-1160, -760, -680, 680),
        (-670,  -270, -680, 680),
        (-180,   220, -680, 680),
        (310,    710, -680, 680),
        (800,   1200, -680, 680),
    ]
    cells_code, n_cells = battery_cells_expr(
        modules=mods_5, cell_r=9.0, cell_h=65.0, z0=208.0, pitch_x=130.0, pitch_y=94.0,
        mat_name="cell_silver", name="cell_mx", group="powertrain/battery_cells",
    )
    cb.inst_part(
        "cells_18650", cells_code,
        f"18650 圓柱電芯陣列 (×{n_cells})", f"18650 Cell Matrix (x{n_cells})", "powertrain", "teardown",
        f"Plaid 實車使用 7,920 顆 Panasonic 18650 電芯（110s72p，Ø18×65 mm，非 2170！）；此處以 InstancedMesh 繪製 {n_cells} 顆 5 模組 1:1 比例陣列。",
        "鍍鎳鋼殼 18650 電芯",
    )
    cb.part(
        "hv_controller",
        "(box(320, 920, 88) | bevel(all, 12, segs=2) | move(-1120, 0, 368) | mat(\"hv_org\", color=hv_org, roughness=0.42))"
        " | add(tube([(1490, 100, 330), (1180, 160, 290), (-1060, 160, 355), (-1390, 130, 375)], r=18) | mat(\"hv_org\", color=hv_org, roughness=0.48))",
        "高壓匯流箱與橘色纜線", "HV Penthouse & Cables", "powertrain", "teardown",
        "支援 1 MW 以上瞬時放電電流之高壓銅排與 BMS 系統。", "高壓絕緣橘色線束",
    )
    cb.part(
        "motor_front",
        "(cyl(154, 385, segs=26, axis=y) | move(X_FA, 0, 408) | add(box(330, 370, 250) | bevel(all, 26, segs=2) | move(X_FA - 75, 0, 415))) | mat(\"motor\", color=(0.35,0.38,0.42), metallic=0.85, roughness=0.32)",
        "前碳纖轉子永磁馬達", "Front Carbon-Sleeve Motor", "powertrain", "teardown",
        "Plaid 前軸碳纖維包覆轉子永磁同步馬達，轉速突破 20,000 rpm。", "壓鑄鋁殼＋碳纖轉子",
    )
    cb.part(
        "motor_rear_dual",
        "(cyl(162, 330, segs=26, axis=y) | move(X_RA, 215, 415) | add(cyl(162, 330, segs=26, axis=y) | move(X_RA, -215, 415))"
        " | add(box(430, 680, 270) | bevel(all, 28, segs=2) | move(X_RA, 0, 412))"
        " | add(box(290, 560, 115) | bevel(all, 14, segs=2) | move(X_RA, 0, 602))) | mat(\"motor\", color=(0.33,0.36,0.40), metallic=0.86, roughness=0.30)",
        "後雙碳纖轉子 Plaid 馬達", "Rear Dual Plaid Motors", "powertrain", "teardown",
        "旗艦雙獨立後碳纖轉子永磁馬達，綜效 1,020 hp（0-100 km/h 2.6 秒），具備即時雙輪扭力向量分配！", "壓鑄鋁殼＋SiC 逆變器",
    )
    cb.part(
        "heat_pump_radiator",
        "(box(108, 1080, 345) | rot(0, -16, 0) | move(2175, 0, 470) | mat(\"radiator\", color=(0.50,0.54,0.58), metallic=0.78, roughness=0.38))"
        " | add(cyl(88, 170, segs=18) | move(2020, -320, 535) | mat(\"alloy\", color=alloy_c, metallic=0.86, roughness=0.28))"
        " | add((cyl(148, 38, segs=22, axis=x) | rot(0, -16, 0) | move(2108, 250, 455) | mirror(y)) | mat(\"clad\", color=clad_c, roughness=0.6))",
        "加大熱泵與雙風扇水箱", "Plaid Thermal Module", "powertrain", "teardown",
        "專為連續彈射起步與 1 MW 高功率放電設計之加強版熱泵散熱模組。", "釺焊鋁散熱排",
    )
    cb.part(
        "cooling_lines",
        "union([tube([(2010,-320,475),(1520,-370,320),(950,-480,265),(-950,-480,265),(-1320,-330,335)], r=15), "
        "tube([(2010,-250,475),(1520,-310,320),(950,-540,265),(-950,-540,265),(-1320,-270,335)], r=15)]) | mat(\"coolant\", color=(0.18,0.62,0.92), metallic=0.45, roughness=0.32)",
        "電池雙迴路冷卻管路", "Coolant Manifolds", "powertrain", "est", "串聯三具碳纖馬達與 100 kWh 電池包液冷迴路。", "陽極鋁製冷卻管",
    )

    # ---- 7. CHASSIS (Adaptive 3-Stage Air Suspension!) ----
    cb.part(
        "subframe_front",
        "(union([(box(1180, 138, 205) | bevel(sharp, 12, segs=1) | move(1650, 500, 435) | mirror(y)), "
        "(cyl(126, 330, segs=18) | move(X_FA, 550, 650) | mirror(y)), "
        "box(195, 1100, 135) | move(2210, 0, 460)])) | mat(\"casting\", color=(0.56,0.59,0.64), metallic=0.84, roughness=0.36)",
        "前鋁合金副車架與避震塔", "Front Aluminum Subframe", "chassis", "teardown", "輕量化高剛性鋁合金壓鑄前結構。", "壓鑄鋁合金",
    )
    cb.part(
        "subframe_rear",
        "(union([(box(1340, 142, 235) | bevel(sharp, 12, segs=1) | move(-1580, 520, 460) | mirror(y)), "
        "(cyl(132, 305, segs=18) | move(X_RA, 560, 635) | mirror(y)), "
        "box(215, 1140, 150) | move(-1100, 0, 445), box(200, 1140, 140) | move(-2180, 0, 475)])) | mat(\"casting\", color=(0.56,0.59,0.64), metallic=0.84, roughness=0.36)",
        "後鋁合金副車架與承載樑", "Rear Aluminum Subframe", "chassis", "teardown", "承載後雙 Plaid 馬達與 2,268 kg 拖車鉤負載。", "壓鑄鋁合金",
    )
    cb.part("air_tank_compressor", "(cyl(78, 520, segs=22, axis=y) | move(-1920, 0, 445) | mat(\"steel\", color=(0.24,0.27,0.31), metallic=0.82, roughness=0.35))"
            " | add(box(190, 195, 145) | bevel(all, 14, segs=2) | move(-1920, 380, 455) | mat(\"motor\", color=(0.40,0.42,0.45), metallic=0.8, roughness=0.35))",
            "氣壓懸吊儲氣罐與壓縮機", "Air Suspension Tank", "chassis", "est", "驅動三段智慧氣壓懸吊（離地 146 / 166 / 206 mm，總行程 60 mm）。", "高壓鋼罐＋空壓機")
    cb.part("steering_rack", f"(cyl(34, 1320, segs=18, axis=y) | move({f(X_FA - 170)}, 0, 325)) | mat(\"steel\", color=steel_c, metallic=0.88, roughness=0.30)",
            "電動輔助轉向機", "EPS Steering Rack", "chassis", "est", "可變齒比電動轉向機，動態示範前輪 ±26° 偏轉。", "合金鋼殼")

    for tag, ax, sy, zh_s in [
        ("fl", X_FA, 590, "左前"), ("fr", X_FA, -590, "右前"),
        ("rl", X_RA, 600, "左後"), ("rr", X_RA, -600, "右後"),
    ]:
        cb.part(
            f"air_strut_{tag}",
            f"(cyl(78, 220, segs=22) | move({f(ax)}, {f(sy)}, 595) | mat(\"clad\", color=(0.08,0.085,0.095), roughness=0.72))"
            f" | add(cyl(32, 200, segs=16) | move({f(ax)}, {f(sy)}, 440) | mat(\"alloy\", color=(0.76,0.79,0.84), metallic=0.94, roughness=0.18))"
            f" | add(cyl(84, 38, segs=22) | move({f(ax)}, {f(sy)}, 715) | mat(\"shock_gold\", color=(0.88,0.60,0.14), metallic=0.82, roughness=0.28))",
            f"{zh_s}自適應氣壓避震支柱", f"Air Strut {tag.upper()}", "chassis", "official",
            "主動式阻尼氣壓避震（Low 146 / Medium 166 / High 206 mm），切換懸吊高度時支柱會即時伸縮！", "雙室空氣彈簧＋陽極塔頂",
        )

    cb.part("control_arms_f", f"((box(250, 380, 36) | bevel(all, 6, segs=1) | move({f(X_FA)}, 565, 290)) | add(box(205, 315, 28) | bevel(all, 6, segs=1) | move({f(X_FA)}, 580, 505))) | mirror(y) | mat(\"alloy\", color=alloy_c, metallic=0.86, roughness=0.32)",
            "前鍛造鋁雙 A 臂", "Front Double Wishbone", "chassis", "est", "強化前懸吊上下叉臂。", "鍛造鋁合金")
    cb.part("control_arms_r", f"((box(260, 390, 38) | bevel(all, 6, segs=1) | move({f(X_RA)}, 570, 300)) | add(box(220, 325, 30) | bevel(all, 6, segs=1) | move({f(X_RA)}, 580, 500))) | mirror(y) | mat(\"alloy\", color=alloy_c, metallic=0.86, roughness=0.32)",
            "後多連桿懸吊", "Rear Multi-Link Arms", "chassis", "est", "承載 1,020 hp 瞬時彈射載荷之強化後連桿。", "鍛造鋁合金")
    cb.part("half_shafts_f", f"(cyl(28, 1440, segs=18, axis=y) | move({f(X_FA)}, 0, {f(Z_WF)})) | mat(\"steel\", color=steel_c, metallic=0.90, roughness=0.28)",
            "前等速傳動半軸", "Front Half Shafts", "chassis", "est", "強化型前輪 CV 傳動軸。", "高強合金鋼")
    cb.part("half_shafts_r", f"(cyl(32, 1440, segs=18, axis=y) | move({f(X_RA)}, 0, {f(Z_WR)})) | mat(\"steel\", color=steel_c, metallic=0.90, roughness=0.28)",
            "後等速傳動半軸", "Rear Half Shafts", "chassis", "est", "承載雙後 Plaid 馬達巨額扭力輸出。", "強化合金鋼")
    cb.part("sway_bars", f"union([cyl(18, 1220, segs=14, axis=y) | move({f(X_FA - 140)}, 0, 290), cyl(18, 1220, segs=14, axis=y) | move({f(X_RA + 140)}, 0, 300)]) | mat(\"steel\", color=(0.28,0.30,0.34), metallic=0.85, roughness=0.36)",
            "前後防傾桿", "Anti-Roll Sway Bars", "chassis", "est", "抑制寬體大型 SUV 高速過彎側傾。", "彈簧鋼")

    # ---- 8. WHEELS & BRAKES (Staggered 265/45R20 & 275/45R20, 5x120, Ø395/Ø365!) ----
    cb.raw(f"_w_mx_f = {tire_rim_expr(R_TF, W_TF, R_RIM, spoke_count=10, rim_w=228.6, lug_count=5, pcd=120.0, hub_r=32.0, offset_y=28.0, outer_side=1)}")
    cb.raw(f"_w_mx_r = {tire_rim_expr(R_TR, W_TR, R_RIM, spoke_count=10, rim_w=254.0, lug_count=5, pcd=120.0, hub_r=32.0, offset_y=32.0, outer_side=1)}")
    cb.part("wheel_fl", f"_w_mx_f | move({f(X_FA)}, {f(Y_WF)}, {f(Z_WF)})",
            "左前 20 吋輪胎與輪圈", "Wheel FL (265/45R20)", "wheel", "official",
            "官方前配 265/45R20（OD 746.5 mm，貼地 Y=0），20×9.0J ET40，5×120 mm CB64.1。", "四季胎＋20 吋合金圈")
    cb.part("wheel_fr", f"(_w_mx_f | rot(0, 0, 180)) | move({f(X_FA)}, {f(-Y_WF)}, {f(Z_WF)})",
            "右前 20 吋輪胎與輪圈", "Wheel FR (265/45R20)", "wheel", "official", "官方前輪距 1,705 mm（輪心 ±852.5 mm）。", "四季胎＋20 吋合金圈")
    cb.part("wheel_rl", f"_w_mx_r | move({f(X_RA)}, {f(Y_WR)}, {f(Z_WR)})",
            "左後 20 吋寬胎與輪圈", "Wheel RL (275/45R20)", "wheel", "official",
            "官方前後配後寬胎 275/45R20（OD 755.5 mm，貼地 Y=0），20×10.0J ET35！", "四季寬胎＋10J 合金圈")
    cb.part("wheel_rr", f"(_w_mx_r | rot(0, 0, 180)) | move({f(X_RA)}, {f(-Y_WR)}, {f(Z_WR)})",
            "右後 20 吋寬胎與輪圈", "Wheel RR (275/45R20)", "wheel", "official", "官方後輪距 1,710 mm（輪心 ±855.0 mm）。", "四季寬胎＋10J 合金圈")

    cb.raw(f"_cov_mx = {aero_cover_expr(R_RIM, blade_count=5)}")
    for tag, ax, wy, wz, side_s, off, zh_s in [
        ("fl", X_FA, Y_WF, Z_WF, 1, 108, "左前"), ("fr", X_FA, -Y_WF, Z_WF, -1, -108, "右前"),
        ("rl", X_RA, Y_WR, Z_WR, 1, 120, "左後"), ("rr", X_RA, -Y_WR, Z_WR, -1, -120, "右後"),
    ]:
        cb.part(f"aero_cover_{tag}", f"_cov_mx | move({f(ax)}, {f(wy + off)}, {f(wz)})",
                f"{zh_s} Cyberstream 氣動輪蓋", f"Cyberstream Cover {tag.upper()}", "wheel", "official",
                "原廠五芒渦流空力輪蓋，可於「動態」一鍵拆卸檢視 5×120 螺帽與紅色 Brembo 卡鉗！", "ABS 消光空力護蓋")

    for tag, ax, wy, wz, side_s, r_d, t_d, zh_s in [
        ("fl", X_FA, Y_WF, Z_WF, 1, 197.5, 32.0, "左前"), ("fr", X_FA, -Y_WF, Z_WF, -1, 197.5, 32.0, "右前"),
        ("rl", X_RA, Y_WR, Z_WR, 1, 182.5, 28.0, "左後"), ("rr", X_RA, -Y_WR, Z_WR, -1, 182.5, 28.0, "右後"),
    ]:
        by = wy - side_s * 76.0
        ox = -140.0 if ax > 0 else 132.0
        cal_h = 192 if ax > 0 else 158
        desc = (
            f"官方 Model X Plaid 煞車碟 Ø{int(r_d*2)}×{int(t_d)} mm，"
            + ("配紅色塗裝 4 活塞固定式 Brembo 卡鉗。" if ax > 0 else "配紅色單活塞浮動卡鉗（整合電子手煞車）。")
        )
        cb.part(
            f"brake_{tag}",
            f"((cyl({f(r_d)}, {f(t_d)}, segs=36, axis=y) | move({f(ax)}, {f(by)}, {f(wz)})) | mat(\"brake_disc\", color=(0.58,0.60,0.64), metallic=0.90, roughness=0.30))"
            f" | add((box(118, 82, {cal_h}) | bevel(all, 14, segs=2) | move({f(ax + ox)}, {f(by + side_s * 12)}, {f(wz + 16)})) | mat(\"caliper_red\", color=plaid_r, metallic=0.55, roughness=0.26))",
            f"{zh_s} Plaid 煞車碟與紅卡鉗", f"Plaid Brake {tag.upper()}", "wheel", "official", desc, "通風大碟盤＋Plaid 紅卡鉗",
        )
        cb.part(
            f"hub_knuckle_{tag}",
            f"(cyl(102, 66, segs=18, axis=y) | move({f(ax)}, {f(wy - side_s * 145)}, {f(wz)}) | add(box(122, 80, 240) | bevel(all, 8, segs=1) | move({f(ax)}, {f(wy - side_s * 145)}, {f(wz)}))) | mat(\"alloy\", color=(0.48,0.52,0.56), metallic=0.84, roughness=0.35)",
            f"{zh_s}轉向節羊角", f"Hub Knuckle {tag.upper()}", "wheel", "est", "鋁合金轉向節與重載輪軸軸承座。", "鍛造鋁合金",
        )

    sculta_path = out_dir / "009_ModelX_Plaid.sculta"
    parts_path = proj_dir / "scripts/mx_parts.json"
    glb_path = out_dir / "009_ModelX_Plaid.glb"
    png_path = out_dir / "009_ModelX_Plaid_quad.png"
    svg_path = out_dir / "009_ModelX_Plaid.svg"
    cb.write(sculta_path, parts_path)
    stats = eval_and_audit_sculta(sculta_path, glb_path, png_path, svg_path, cb.parts, cell_prefix="cell_mx")
    (proj_dir / "scripts/mx_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Model X Plaid DONE: {len(cb.parts)} selectable parts, {stats['cell_count']} cells!")


if __name__ == "__main__":
    main()
