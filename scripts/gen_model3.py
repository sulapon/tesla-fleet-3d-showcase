#!/usr/bin/env python3
"""Generate Tesla Model 3 Highland v2 (Long Range AWD) — upgraded sculpted 90+ part Sculta model."""
import json
import math
from pathlib import Path
from sculta_car_lib import (
    CarBuilder, f, pt2, pt3, poly2, poly3,
    make_cross_section_2d, side_ring_2d, loft_expr, sheet_expr,
    beam_expr, tire_rim_expr, aero_cover_expr,
    battery_cells_expr, eval_and_audit_sculta,
)

# Official Tesla Owner's Manual (tesla.cn) — Model 3 Highland RWD / Long Range
LEN = 4720.0
X_F = LEN * 0.5          # +2360.0
X_R = -LEN * 0.5         # -2360.0
FRONT_OH = 868.0
WHEELBASE = 2875.0
REAR_OH = 977.0          # 868 + 2875 + 977 = 4720.0 exact!
X_FA = X_F - FRONT_OH    # +1492.0
X_RA = X_FA - WHEELBASE  # -1383.0

W_BODY = 1848.0          # excl mirrors -> ±924.0
W_FOLD = 1933.0          # folded mirrors -> ±966.5
W_EXT = 2089.0           # extended mirrors -> ±1044.5
Y_BODY = W_BODY * 0.5    # 924.0
Y_EXT = W_EXT * 0.5      # 1044.5
TRACK = 1584.0
Y_WHEEL = TRACK * 0.5    # 792.0

H_TOT = 1442.0
GC = 138.0

# 235/45R18 Photon Wheels (18x8.5J ET38, 5x114.3, CB 64.1, 175 Nm)
W_TIRE = 235.0
R_RIM = 18 * 25.4 * 0.5          # 228.6
R_TIRE = R_RIM + W_TIRE * 0.45   # 334.35 -> OD = 668.7 mm exact!
Z_WHEEL = R_TIRE


def main():
    out_dir = Path("/home/ken/桌面/sculta_demo")
    proj_dir = Path("/home/ken/桌面/專案作品/Tesla_全車系3D展示_20261223")

    cb = CarBuilder("""# ==============================================================================
# Tesla Model 3 Highland v2 (Long Range AWD) — Sculta 升級版參數化還原模型
# 單位: mm | 座標: Z 向上, 車頭 +X, 左側(駕駛座) +Y, 右側 -Y | 基準: 官方標準車高
# 官方 tesla.cn 尺寸:
#   總長 4,720 mm (前懸 868 + 軸距 2,875 + 後懸 977 = 4,720 mm)
#   車寬 1,848 mm (不含鏡) / 折鏡 1,933 mm / 展鏡 2,089 mm | 總高 1,442 mm
#   離地高 138 mm | 輪距 前後 1,584 mm
#   輪胎 235/45R18 (外徑 668.7 mm, 18×8.5J ET38, 5×114.3, CB64.1, 175 Nm)
#   煞車 前 Ø320×25 mm / 後 Ø335×20 mm | 電池 ~79 kWh (2170 四模組)
#   螢幕 前 15.4" / 後 8.0" | 行李廂 前 88 L / 後 594 L (傾倒 977 L)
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

paint_c  = (0.78, 0.08, 0.11)   # Ultra Red signature Highland color!
trim_c   = (0.035, 0.038, 0.045)
clad_c   = (0.062, 0.066, 0.074)
glass_c  = (0.06, 0.10, 0.14)
rubber_c = (0.042, 0.045, 0.050)
rim_c    = (0.16, 0.17, 0.19)
aero_c   = (0.10, 0.106, 0.118)
alloy_c  = (0.66, 0.69, 0.74)
steel_c  = (0.44, 0.47, 0.52)
hv_org   = (0.95, 0.36, 0.05)
white_i  = (0.89, 0.88, 0.86)
seat_c   = (0.10, 0.106, 0.118)
cyan_amb = (0.12, 0.84, 1.0)
red_led  = (0.98, 0.05, 0.05)

def arch_cut(cx, z0_e, z1_e, r_a, cz) = cyl(r_a, z1_e - z0_e, segs=44, axis=y) | move(cx, (z0_e + z1_e) * 0.5, cz)
""")

    # ---- 1. BODY (Sleek Sport Sedan Lofts!) ----
    ff_secs = [
        (1000, side_ring_2d(195, 540, 946, 800, 882, 918, 840)),
        (1310, side_ring_2d(195, 540, 898, 810, 896, 924, 846)),
        (1492, side_ring_2d(195, 540, 862, 810, 900, 924, 842)),
        (1810, side_ring_2d(218, 525, 805, 785, 880, 908, 825)),
        (2100, side_ring_2d(240, 510, 742, 725, 828, 865, 784)),
        (2290, side_ring_2d(275, 495, 678, 620, 710, 748, 686)),
    ]
    cb.part(
        "front_fender_l",
        f"(({loft_expr(ff_secs)}) | cut(arch_cut(X_FA, 690, 980, 386, Z_WHEEL)) | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.68, roughness=0.20)",
        "左前低趴葉子板", "Front Fender L", "body", "official",
        "Highland 全新低風阻雕塑前翼子板（Cd 0.219），精確對齊官方車寬 1,848 mm（±924 mm）。", "烈焰紅多層烤漆",
    )
    cb.part("front_fender_r", "front_fender_l | scale(1, -1, 1)", "右前低趴葉子板", "Front Fender R", "body", "official",
            "右側低趴流線前葉子板，定義官方車寬 1,848 mm。", "烈焰紅多層烤漆")

    rq_secs = [
        (-2288, side_ring_2d(295, 620, 982, 665, 765, 818, 735)),
        (-1980, side_ring_2d(250, 610, 1002, 765, 855, 896, 815)),
        (-1660, side_ring_2d(215, 590, 1006, 805, 896, 922, 842)),
        (-1383, side_ring_2d(205, 588, 1004, 810, 902, 924, 848)),
        (-1100, side_ring_2d(200, 578, 994, 810, 896, 922, 846)),
        (-920,  side_ring_2d(198, 568, 986, 805, 890, 918, 842)),
    ]
    cb.part(
        "rear_quarter_l",
        f"(({loft_expr(rq_secs)}) | cut(arch_cut(X_RA, 690, 980, 386, Z_WHEEL)) | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.68, roughness=0.20)",
        "左後流線側圍", "Rear Quarter L", "body", "official",
        "房車寬肩後輪拱側圍，收束至一體式鴨尾行李廂蓋。", "烈焰紅多層烤漆",
    )
    cb.part("rear_quarter_r", "rear_quarter_l | scale(1, -1, 1)", "右後流線側圍", "Rear Quarter R", "body", "official",
            "右側流線後輪拱側圍，精確對齊官方車寬 1,848 mm。", "烈焰紅多層烤漆")

    # 4 Frameless Doors
    dfl_secs = [
        (25,  side_ring_2d(220, 565, 968, 852, 892, 920, 852)),
        (510, side_ring_2d(220, 560, 956, 852, 894, 922, 852)),
        (992, side_ring_2d(220, 555, 944, 852, 888, 918, 846)),
    ]
    def make_door_m3(secs, sgn, cx, l_card, h_card, z_card, w_trim, z_trim, h_trim, hx, hw, hz):
        skin = f"({loft_expr(secs)} | smooth(45))"
        if sgn < 0:
            skin = f"({skin} | scale(1, -1, 1))"
        return (
            f"({skin} | mat(\"paint\", color=paint_c, metallic=0.68, roughness=0.20))"
            f" | add(box({l_card}, 36, {h_card}) | bevel(sharp, 10, segs=1) | move({cx}, {sgn * 826}, {z_card}) | mat(\"clad\", color=(0.085,0.09,0.10), roughness=0.72))"
            f" | add(box({w_trim}, 20, {h_trim}) | move({cx}, {sgn * 806}, {z_trim}) | mat(\"white_i\", color=white_i, roughness=0.55))"
            f" | add(box({hw}, 12, 24) | bevel(all, 4, segs=1) | move({hx}, {sgn * 916}, {hz}) | mat(\"trim\", color=trim_c, metallic=0.40, roughness=0.30))"
        )
    cb.part(
        "door_fl",
        make_door_m3(dfl_secs, 1, 510, 890, 560, 595, 840, 846, 68, 175, 155, 868),
        "左前無框隔音車門", "Front Door L", "body", "official",
        "Highland 新增雙層隔音玻璃與強化防側撞門扣；動態一鍵開啟 62°（含無框車窗與後視鏡）。", "鋁合金外板＋環抱內飾",
    )
    cb.part(
        "door_fr",
        make_door_m3(dfl_secs, -1, 510, 890, 560, 595, 840, 846, 68, 175, 155, 868),
        "右前無框隔音車門", "Front Door R", "body", "official",
        "右前無框隔音車門總成，連動車窗與後視鏡。", "鋁合金外板＋環抱內飾",
    )

    drl_secs = [
        (-912, side_ring_2d(220, 575, 986, 852, 892, 920, 850)),
        (-440, side_ring_2d(220, 570, 976, 852, 894, 922, 852)),
        (17,   side_ring_2d(220, 565, 968, 852, 892, 920, 852)),
    ]
    cb.part(
        "door_rl",
        make_door_m3(drl_secs, 1, -445, 845, 550, 602, 795, 868, 66, -750, 150, 896),
        "左後無框隔音車門", "Rear Door L", "body", "official",
        "升級雙層聲學玻璃的後排無框車門，與前門連成一致的 RGB 環艙光線。", "高張力鋼＋環抱內飾",
    )
    cb.part(
        "door_rr",
        make_door_m3(drl_secs, -1, -445, 845, 550, 602, 795, 868, 66, -750, 150, 896),
        "右後無框隔音車門", "Rear Door R", "body", "official",
        "右後無框隔音車門總成。", "高張力鋼＋環抱內飾",
    )

    # Hood (x: 1000 .. 2295)
    hood_grid = [
        [(1005, -792, 946), (1440, -802, 870), (1880, -762, 786), (2180, -688, 706), (2305, -530, 650)],
        [(1005, 0,    962), (1440, 0,    888), (1880, 0,    804), (2180, 0,    722), (2320, 0,    662)],
        [(1005, 792,  946), (1440, 802,  870), (1880, 762,  786), (2180, 688,  706), (2305, 530,  650)],
    ]
    cb.part("frunk_hood", f"({sheet_expr(hood_grid, t=16.0)} | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.68, roughness=0.20)",
            "流線前備箱蓋 (88 L)", "Front Frunk Hood", "body", "official", "更俐落的 Highland 下壓式前蓋，掀開露出官方 88 L 前行李廂。", "鋁合金烤漆")

    # Sedan Trunk Lid with integrated C-shape taillight support + ducktail lip (hinged at -1775, 0, 1008!)
    tk_grid = [
        [(-1770, -690, 1012), (-2120, -685, 998), (-2310, -640, 962)],
        [(-1770, 0,    1022), (-2120, 0,    1014), (-2328, 0,    980)],
        [(-1770, 690,  1012), (-2120, 685,  998), (-2310, 640,  962)],
    ]
    tk_rear = loft_expr([
        (-2355, make_cross_section_2d(640, 675, 705, 815, 690, 956, 638, 966, crown=10, bot_chamf=22)),
        (-2285, make_cross_section_2d(665, 675, 735, 830, 710, 976, 650, 988, crown=12, bot_chamf=22)),
    ])
    cb.part(
        "trunk_lid",
        f"({sheet_expr(tk_grid, t=18.0)} | add({tk_rear}) | smooth(42)) | mat(\"paint\", color=paint_c, metallic=0.68, roughness=0.20)",
        "電動行李廂蓋 (整合 C 型燈座)", "Power Trunk Lid", "body", "official",
        "Highland 最大外觀變革：整個 C 型尾燈直接整合在電動尾廂蓋上，開啟時一併向上掀開（動態 64°）！", "複合鋁鋼烤漆",
    )

    # Front Bumper (exact X_F = +2360.0 mm!)
    fb_secs = [
        (2100, make_cross_section_2d(710, 180, 855, 360, 830, 580, 730, 658, crown=6, bot_chamf=44)),
        (2290, make_cross_section_2d(645, 198, 765, 385, 725, 590, 610, 646, crown=5, bot_chamf=44)),
        (2360.0, make_cross_section_2d(440, 228, 560, 395, 520, 570, 440, 610, crown=4, bot_chamf=32)),
    ]
    cb.part(
        "front_bumper",
        f"(({loft_expr(fb_secs)} | cut(box(120, 860, 102) | move(2348, 0, 268)) | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.68, roughness=0.20))"
        f" | add(box(30, 840, 86) | bevel(all, 10, segs=1) | move(2326, 0, 268) | mat(\"clad\", color=clad_c, roughness=0.72))"
        f" | add(box(170, 1220, 22) | bevel(all, 6, segs=1) | move(2255, 0, 188) | mat(\"clad\", color=clad_c, roughness=0.74))",
        "Highland 極簡前保險桿", "Front Bumper (Highland)", "body", "official",
        "取消霧燈並簡化為銳利氣簾線條，前緣精確落在 +2,360.0 mm。", "烤漆保桿＋消光進氣罩",
    )

    # Rear Bumper (exact X_R = -2360.0 mm!)
    rb_secs = [
        (-2360.0, make_cross_section_2d(495, 240, 615, 425, 600, 628, 535, 650, crown=4, bot_chamf=32)),
        (-2270, make_cross_section_2d(665, 212, 785, 440, 765, 646, 680, 668, crown=4, bot_chamf=38)),
        (-2060, make_cross_section_2d(775, 195, 885, 435, 860, 662, 770, 684, crown=4, bot_chamf=42)),
    ]
    cb.part(
        "rear_bumper",
        f"(({loft_expr(rb_secs)} | smooth(45)) | mat(\"paint\", color=paint_c, metallic=0.68, roughness=0.20))"
        f" | add(box(230, 1280, 106) | bevel(all, 18, segs=2) | move(-2240, 0, 248) | mat(\"clad\", color=clad_c, roughness=0.76))"
        f" | add(union([box(175, 16, 56) | move(-2265, -400 + i * 200, 224) for i in range(5)]) | mat(\"trim\", color=trim_c, roughness=0.55))",
        "後保險桿與導流擴散器", "Rear Bumper & Diffuser", "body", "official",
        "後緣精確落在 -2,360.0 mm，結合大型消光五鰭擴散器，成就 0.219 超低風阻。", "烤漆保桿＋消光擴散器",
    )

    cb.part("rocker_panels", "((box(1980, 82, 102) | bevel(sharp, 12, segs=1) | move(55, 886, 188)) | mirror(y)) | mat(\"clad\", color=clad_c, roughness=0.76)",
            "雙側裙空力護板", "Side Rocker Panels", "body", "est", "包覆電池包下緣並導流前輪亂流。", "消光防刮聚合物")
    cb.part("aero_underbody", "(box(3480, 1460, 18) | move(40, 0, 146)) | mat(\"clad\", color=(0.05,0.054,0.06), roughness=0.82)",
            "底部平整空力護板", "Aero Underbody Panels", "body", "est", "底盤全平整流護板，貼合 138 mm 官方離地基準。", "玻璃纖維增強護板")

    # Pillars & roof arch rails (exact 1,442 mm peak!)
    a_p_l = beam_expr((995, 792, 948), (285, 652, 1424), 56, 38)
    a_p_r = beam_expr((995, -792, 948), (285, -652, 1424), 56, 38)
    b_p_l = beam_expr((22, 846, 970), (-80, 662, 1434), 72, 34)
    b_p_r = beam_expr((22, -846, 970), (-80, -662, 1434), 72, 34)
    c_p_l = beam_expr((-955, 836, 996), (-1180, 650, 1340), 82, 36)
    c_p_r = beam_expr((-955, -836, 996), (-1180, -650, 1340), 82, 36)
    r_rail_l = "tube([(285, 652, 1424), (-160, 660, 1438), (-620, 655, 1418), (-1180, 650, 1340), (-1770, 690, 1016)], r=24)"
    r_rail_r = "tube([(285, -652, 1424), (-160, -660, 1438), (-620, -655, 1418), (-1180, -650, 1340), (-1770, -690, 1016)], r=24)"
    hdr_f = "box(80, 1300, 34) | move(285, 0, 1418)"
    hdr_m = "box(74, 1310, 32) | move(-80, 0, 1428)"
    cb.part(
        "pillars_frame",
        f"union([{a_p_l}, {a_p_r}, {b_p_l}, {b_p_r}, {c_p_l}, {c_p_r}, {r_rail_l}, {r_rail_r}, {hdr_f}, {hdr_m}]) | mat(\"trim\", color=trim_c, metallic=0.28, roughness=0.38)",
        "A/B/C 柱與車頂鋼骨樑", "Pillars & Roof Frame", "body", "est", "全車亮黑無鍍鉻飾條窗框與硼鋼防翻滾橫樑。", "高強度硼鋼＋亮黑飾條",
    )

    # Mirrors (exact extended width 2,089 mm -> ±1,044.5 mm!)
    def make_mirror(sgn):
        my_in = sgn * 856.0
        my_out = sgn * Y_EXT
        my_mid = (my_in + my_out) * 0.5
        mw = abs(my_out - my_in)
        return (
            f"((box(142, {f(mw - 4)}, 86) | bevel(all, 24, segs=3) | move(745, {f(my_mid - sgn * 2)}, 1015))"
            f" | add(box(64, 88, 32) | rot({f(sgn * 18)}, 0, 0) | move(775, {f(sgn * 870)}, 966))"
            f" | mat(\"paint\", color=paint_c, metallic=0.68, roughness=0.20))"
            f" | add(box(12, {f(mw - 24)}, 68) | move(674, {f(my_mid)}, 1015) | mat(\"mirror_glass\", color=(0.56,0.64,0.74), metallic=0.95, roughness=0.05))"
        )
    cb.part("mirror_l", make_mirror(1), "左側後視鏡", "Side Mirror L", "body", "official",
            "展開外緣精確為 +1,044.5 mm（官方含鏡寬 2,089 mm）；支援電動收折（折鏡寬 1,933 mm）。", "烤漆殼＋防眩鏡片")
    cb.part("mirror_r", make_mirror(-1), "右側後視鏡", "Side Mirror R", "body", "official",
            "展開外緣精確為 -1,044.5 mm，隨右前無框車門連動开启。", "烤漆殼＋防眩鏡片")

    cb.part(
        "hw4_cameras",
        "union([cyl(12, 22, segs=16, axis=x) | move(-2346, 0, 865), "
        "(box(78, 22, 32) | bevel(all, 4, segs=1) | move(1100, 916, 815) | mirror(y)), "
        "(box(24, 12, 40) | move(-20, 756, 1235) | mirror(y)), "
        "box(148, 210, 44) | bevel(all, 8, segs=1) | rot(0, 34, 0) | move(615, 0, 1220)]) | mat(\"trim\", color=(0.025,0.028,0.032), metallic=0.52, roughness=0.22)",
        "HW4 自動輔助駕駛鏡頭組", "HW4 Autopilot Cameras", "body", "est", "升級 500 萬畫素高解析鏡頭組，支援 FSD。", "亮黑光學模組",
    )
    cb.part(
        "charge_port",
        "(box(122, 18, 112) | bevel(all, 6, segs=1) | move(-2190, 795, 840) | mat(\"trim\", color=trim_c, roughness=0.35))"
        " | add(cyl(22, 18, segs=20, axis=y) | move(-2190, 804, 840) | mat(\"led_cyan\", color=cyan_amb, emissive=(0.12,0.85,1.0)))",
        "左後充電孔蓋", "Charge Port Door", "body", "est", "左後翼整合式快充孔，最高支援 250 kW 超級充電。", "亮黑飾蓋＋狀態 LED",
    )
    cb.part(
        "tesla_badges",
        "union([box(8, 48, 38) | bevel(sharp, 2, segs=1) | rot(0, 16, 0) | move(2222, 0, 718), "
        "box(12, 320, 16) | move(-2335, 0, 868)]) | mat(\"alloy\", color=(0.82,0.85,0.90), metallic=0.92, roughness=0.18)",
        "TESLA 徽章與尾標字體", "Tesla Badges & Wordmark", "body", "est", "車頭 T 字徽標與 Highland 尾箱蓋鍍鉻 TESLA 字標。", "鍍鉻金屬徽飾",
    )

    # ---- 2. GLASS ----
    ws_grid = [
        [(1002, -784, 948), (645, -720, 1196), (285, -650, 1424)],
        [(1022, 0,    964), (660, 0,    1212), (288, 0,    1436)],
        [(1002, 784,  948), (645, 720,  1196), (285, 650,  1424)],
    ]
    cb.part("windshield", f"{sheet_expr(ws_grid, t=12.0)} | mat(\"glass\", color=glass_c, roughness=0.04, alpha=0.38, transmission=0.62)",
            "雙層隔音前擋玻璃", "Acoustic Windshield", "glass", "official", "高傾角低風阻聲學夾層玻璃。", "雙層隔音夾層玻璃")

    roof_grid = [
        [(285, -648, 1422), (-160, -656, 1436), (-620, -650, 1416), (-1180, -646, 1338)],
        [(288, 0,    1434), (-160, 0,    1442), (-620, 0,    1424), (-1180, 0,    1348)],
        [(285, 648,  1422), (-160, 656,  1436), (-620, 650,  1416), (-1180, 646,  1338)],
    ]
    cb.part("glass_roof", f"{sheet_expr(roof_grid, t=12.0)} | mat(\"glass\", color=(0.05,0.08,0.11), roughness=0.04, alpha=0.40, transmission=0.58)",
            "全景隔熱玻璃車頂", "Panoramic Glass Roof", "glass", "official", "頂點精確鎖定官方總高 1,442.0 mm！", "UV/IR 鍍銀隔熱玻璃")

    rg_grid = [
        [(-1180, -646, 1336), (-1770, -686, 1014)],
        [(-1180, 0,    1346), (-1770, 0,    1024)],
        [(-1180, 646,  1336), (-1770, 686,  1014)],
    ]
    cb.part("rear_glass", f"{sheet_expr(rg_grid, t=12.0)} | mat(\"glass\", color=glass_c, roughness=0.04, alpha=0.38, transmission=0.60)",
            "後擋斜背玻璃", "Rear Fastback Glass", "glass", "est", "延伸至行李廂前端的流線後擋玻璃。", "強化隔熱玻璃")

    win_fl_grid = [
        [(970, 838, 946), (510, 845, 956), (34, 845, 968)],
        [(285, 654, 1418), (95, 660, 1430), (-72, 662, 1428)],
    ]
    cb.part("win_fl", f"{sheet_expr(win_fl_grid, t=10.0)} | mat(\"glass\", color=glass_c, roughness=0.04, alpha=0.36, transmission=0.64)",
            "左前無框聲學車窗", "Door Glass FL", "glass", "official", "隨左前門連動旋開。", "雙層聲學玻璃")
    cb.part("win_fr", "win_fl | scale(1, -1, 1)", "右前無框聲學車窗", "Door Glass FR", "glass", "official", "隨右前門連動旋開。", "雙層聲學玻璃")

    win_rl_grid = [
        [(10, 845, 968), (-440, 845, 976), (-902, 842, 986)],
        [(-84, 662, 1428), (-620, 655, 1412), (-1170, 650, 1336)],
    ]
    cb.part("win_rl", f"{sheet_expr(win_rl_grid, t=10.0)} | mat(\"glass\", color=glass_c, roughness=0.04, alpha=0.36, transmission=0.64)",
            "左後無框聲學車窗", "Door Glass RL", "glass", "official", "Highland 改款全車標配雙層隔音玻璃。", "雙層聲學玻璃")
    cb.part("win_rr", "win_rl | scale(1, -1, 1)", "右後無框聲學車窗", "Door Glass RR", "glass", "official", "右後雙層聲學玻璃。", "雙層聲學玻璃")

    # ---- 3. LIGHTS (Highland Razor-Slim Headlights & C-Shape Taillights!) ----
    cb.part("headlights", "((box(148, 380, 44) | bevel(all, 12, segs=2) | rot(0, -10, -24) | move(2258, 595, 654)) | mirror(y)) | mat(\"headlight\", color=(1.0,0.98,0.92), emissive=(0.95,0.93,0.88))",
            "Highland 銳利細長矩陣頭燈", "Highland Slim Headlights", "light", "official", "較改款前更纖細銳利的新世代矩陣式 LED 頭燈模組。", "自適應矩陣 LED")
    cb.part("front_drl_bar", "((box(32, 340, 14) | rot(0, -10, -24) | move(2305, 590, 672)) | mirror(y)) | mat(\"drl\", color=(1.0,0.99,0.96), emissive=(1.0,0.98,0.94))",
            "銳利眉狀日行燈條", "Highland DRL Blades", "light", "official", "整合於頭燈下緣的細長高辨識度 DRL 光刀。", "高亮度白光 LED")
    cb.part("rear_lightbar", "((box(28, 340, 22) | move(-2348, 505, 926)) | add(box(28, 340, 22) | move(-2348, 505, 814)) | add(box(28, 28, 134) | move(-2348, 668, 870))) | mirror(y) | mat(\"taillight\", color=red_led, emissive=(1.0,0.05,0.04))",
            "一體式 C 型 LED 尾燈", "Integrated C-Shape Tails", "light", "official", "Highland 招牌雙側 C 型發光燈條，直接固定於電動行李廂蓋上隨蓋上掀！", "紅光 LED 光條")
    cb.part("high_mount_stop", "box(22, 420, 14) | move(-1215, 0, 1338) | mat(\"marker_red\", color=red_led, emissive=(0.95,0.04,0.03))",
            "高位第三煞車燈", "High-Mount Stop Light", "light", "est", "後擋頂緣 LED 煞車燈。", "紅光 LED")

    # ---- 4. CARGO ----
    cb.part("frunk_tub", "box(620, 1020, 280) | bevel(all, 40, segs=2) | shell(16, open_top=true) | move(1740, 0, 565) | mat(\"vault\", color=(0.09,0.096,0.105), roughness=0.76)",
            "前行李廂儲物槽 (88 L)", "Frunk Tub (88 L)", "cargo", "official", "官方前備箱容積 88 L，平整易於取放。", "耐衝擊複合塑槽")
    cb.part("trunk_bay", "box(880, 1220, 285) | bevel(all, 26, segs=2) | shell(16, open_top=true) | move(-1740, 0, 500) | mat(\"vault\", color=(0.088,0.092,0.10), roughness=0.80)",
            "後行李廂 (594 L)", "Rear Trunk (594 L)", "cargo", "official", "官方房車後廂容積 594 L（含下層儲物格），傾倒後座可擴至 977 L。", "植絨耐磨內襯")
    cb.part("sub_trunk", "box(420, 960, 140) | bevel(all, 18, segs=2) | shell(12, open_top=true) | move(-1950, 0, 320) | mat(\"vault\", color=(0.075,0.08,0.088), roughness=0.80)",
            "後廂地板下隱蔽格", "Rear Sub-Trunk", "cargo", "est", "隱藏式收納深格。", "防水複合塑槽")

    # ---- 5. CABIN ----
    cb.part("cabin_floor", "(box(2180, 1400, 24) | move(-120, 0, 318)) | mat(\"clad\", color=(0.075,0.08,0.09), roughness=0.84)",
            "平坦座艙地板", "Flat Cabin Floor", "cabin", "est", "低重心純電平坦地坪。", "聲學地毯")
    cb.part("dashboard", "(box(440, 1470, 195) | bevel(sharp, 14, segs=2) | move(800, 0, 855) | mat(\"dash\", color=(0.10,0.105,0.115), roughness=0.68)) | add(box(175, 1450, 34) | move(655, 0, 815) | mat(\"white_i\", color=white_i, roughness=0.58))",
            "Highland 極簡環抱儀表台", "Highland Dashboard", "cabin", "est", "取消木紋飾板改以編織科技織布與簡約線條包覆。", "織布＋軟質聚合物")
    cb.part("cabin_ambient", "union([box(14, 1430, 12) | move(578, 0, 875), (box(1920, 12, 12) | move(45, 760, 882) | mirror(y))]) | mat(\"ambient\", color=cyan_amb, emissive=(0.10,0.78,1.0))",
            "環艙 RGB 氛圍燈條", "Wrap-Around Ambient LED", "cabin", "official", "Highland 改款標誌性 256 色環繞氛圍燈；可於「動態」即時切換！", "RGB 光纖導光條")
    cb.part("screen_front", "box(20, 341, 192) | bevel(all, 6, segs=1) | rot(0, -10, 0) | move(558, 0, 945) | mat(\"screen\", color=(0.06,0.11,0.18), metallic=0.25, roughness=0.08, emissive=(0.08,0.24,0.38))",
            "15.4 吋前排中控螢幕", "15.4\" Center Touchscreen", "cabin", "official", "官方 15.4 吋高亮度窄邊框螢幕（約 341×192 mm），整合螢幕滑動換檔。", "防眩光鋼化面板")
    cb.part("screen_rear", "box(16, 177, 100) | bevel(all, 4, segs=1) | rot(0, 14, 0) | move(-390, 0, 685) | mat(\"screen\", color=(0.06,0.11,0.18), roughness=0.08, emissive=(0.07,0.22,0.34))",
            "8.0 吋後排觸控螢幕", "8.0\" Rear Touchscreen", "cabin", "official", "官方 8.0 吋後排控制螢幕（約 177×100 mm），控制空調與影音串流。", "鋼化觸控面板")
    cb.part("steering_wheel", "(torus(170, 18, segs=36, rings=12) | rot(0, 72, 0) | move(450, 365, 922)) | add(box(22, 232, 30) | move(450, 365, 922)) | add(cyl(36, 210, segs=18, axis=x) | rot(0, -18, 0) | move(555, 365, 886)) | mat(\"steer\", color=(0.075,0.08,0.09), roughness=0.58)",
            "無撥桿電容觸控方向盤", "Stalkless Steering Wheel", "cabin", "official", "取消傳統方向燈與排檔撥桿，整合觸控按鍵與雙金屬滾輪。", "素皮＋觸控按鍵")
    cb.part("center_console", "(box(840, 295, 290) | bevel(sharp, 14, segs=2) | move(140, 0, 495) | mat(\"dash\", color=(0.10,0.105,0.115), roughness=0.66)) | add(box(340, 265, 20) | rot(0, -10, 0) | move(390, 0, 656) | mat(\"clad\", color=clad_c, roughness=0.84))",
            "中央扶手箱與雙充座", "Center Console", "cabin", "est", "鋁質飾條雙滑蓋置物箱與雙無線充電板。", "軟質包覆＋絨面墊")

    def front_seat(sy):
        return (
            f"union([box(500, 475, 112) | bevel(all, 30, segs=2) | move(145, {sy}, 452), "
            f"box(120, 465, 555) | bevel(all, 26, segs=2) | rot(0, -17, 0) | move(-95, {sy}, 745), "
            f"box(92, 225, 168) | bevel(all, 18, segs=2) | rot(0, -12, 0) | move(-195, {sy}, 1075)]) | mat(\"seat\", color=seat_c, roughness=0.68)"
        )
    cb.part("seats_front_l", front_seat(365), "左前通風加熱座椅", "Front Seat L", "cabin", "official",
            "官方前排頭部 1,023 mm、腿部 1,084 mm、肩寬 1,441 mm；標配座椅通風與加熱。", "打孔透氣素皮")
    cb.part("seats_front_r", front_seat(-365), "右前通風加熱座椅", "Front Seat R", "cabin", "official",
            "對稱設計之通風加熱副駕座椅。", "打孔透氣素皮")
    cb.part("seats_rear", "union([box(465, 1280, 118) | bevel(all, 30, segs=2) | move(-765, 0, 472), box(118, 1260, 505) | bevel(all, 26, segs=2) | rot(0, -18, 0) | move(-1010, 0, 735), union([box(82, 210, 150) | bevel(all, 18, segs=2) | rot(0, -10, 0) | move(-1105, yy, 1028) for yy in [-390, 0, 390]])]) | mat(\"seat\", color=seat_c, roughness=0.68)",
            "後排三人座長椅", "Rear 60/40 Bench", "cabin", "official",
            "官方後排頭部 961 mm、腿部 877 mm、肩寬 1,376 mm。", "透氣素皮＋摺疊鋼骨")
    cb.part("audio_speakers", "union([(cyl(72, 20, segs=18, axis=y) | move(595, 810, 498) | mirror(y)), box(195, 340, 130) | bevel(all, 12, segs=2) | move(-1850, 480, 475)]) | mat(\"steel\", color=(0.24,0.27,0.32), metallic=0.72, roughness=0.35)",
            "17 揚聲器雙重低音音響", "17-Speaker Audio", "cabin", "official", "Long Range AWD 升級 17 揚聲器含雙重低音砲環繞音響。", "複合振膜單體")

    # ---- 6. POWERTRAIN ----
    cb.part("battery_pack", "(box(2360, 1390, 22) | move(40, 0, 158)) | add(box(2360, 1390, 114) | shell(26, open_top=true) | move(40, 0, 206)) | add(union([box(20, 1340, 90) | move(-860 + i * 360, 0, 212) for i in range(6)])) | mat(\"battery\", color=(0.14,0.16,0.20), metallic=0.64, roughness=0.40)",
            "79 kWh 2170 電池包外殼", "79 kWh Battery Pack", "powertrain", "teardown",
            "底面貼合 138 mm 官方離地基準，內置 4 組縱向模組與高效液冷底板。", "鋁鋼複合防護箱")
    cells_code, n_cells = battery_cells_expr(
        modules=[(-1030, 1110, -610, -335), (-1030, 1110, -275, -20), (-1030, 1110, 20, 275), (-1030, 1110, 335, 610)],
        cell_r=10.5, cell_h=70.0, z0=172.0, pitch_x=185.0, pitch_y=92.0,
        mat_name="cell_silver", name="cell_m3", group="powertrain/battery_cells",
    )
    cb.inst_part("cells_2170", cells_code, f"2170 圓柱電芯陣列 (×{n_cells})", f"2170 Cell Matrix (x{n_cells})", "powertrain", "teardown",
                 f"實車約 4,416 顆 Ø21×70 mm 電芯；此處以 InstancedMesh 繪製 {n_cells} 顆 1:1 比例陣列。", "鍍鎳鋼殼圓柱電芯")
    cb.part("hv_controller", "(box(280, 820, 78) | bevel(all, 12, segs=2) | move(-1040, 0, 318) | mat(\"hv_org\", color=hv_org, roughness=0.42)) | add(tube([(1450, 90, 285), (1120, 150, 250), (-980, 150, 310), (-1310, 115, 330)], r=15) | mat(\"hv_org\", color=hv_org, roughness=0.48))",
            "400V 高壓配電盒與纜線", "HV Penthouse & Cables", "powertrain", "teardown", "BMS 與前後驅動單元高壓動力線。", "絕緣橘色高壓線束")
    cb.part("motor_front", "(cyl(136, 345, segs=24, axis=y) | move(X_FA, 0, 352) | add(box(295, 345, 215) | bevel(all, 24, segs=2) | move(X_FA - 65, 0, 358))) | mat(\"motor\", color=(0.35,0.38,0.42), metallic=0.85, roughness=0.32)",
            "前感應異步馬達", "Front Induction Motor", "powertrain", "teardown", "AWD 輔助感應驅動單元。", "壓鑄鋁外殼")
    cb.part("motor_rear", "(cyl(156, 395, segs=26, axis=y) | move(X_RA, 0, 360) | add(box(355, 405, 245) | bevel(all, 24, segs=2) | move(X_RA + 75, 0, 368))) | mat(\"motor\", color=(0.33,0.36,0.40), metallic=0.86, roughness=0.30)",
            "後永磁同步主馬達", "Rear PM Motor & Inverter", "powertrain", "teardown", "AWD 綜效約 366 kW (~491–498 hp)，配碳化矽逆變器。", "壓鑄鋁殼＋SiC 逆變器")
    cb.part("heat_pump_radiator", "(box(90, 920, 290) | rot(0, -16, 0) | move(2025, 0, 405) | mat(\"radiator\", color=(0.50,0.54,0.58), metallic=0.78, roughness=0.38)) | add(cyl(76, 150, segs=18) | move(1880, -265, 465) | mat(\"alloy\", color=alloy_c, metallic=0.86, roughness=0.28))",
            "熱泵 Octovalve 與散熱排", "Heat Pump & Radiator", "powertrain", "teardown", "八通閥熱管理系統與前斜置冷卻散熱器。", "釺焊鋁散熱排")
    cb.part("cooling_lines", "union([tube([(1870,-265,410),(1400,-320,270),(850,-420,220),(-850,-420,220),(-1250,-280,285)], r=12)]) | mat(\"coolant\", color=(0.18,0.62,0.92), metallic=0.45, roughness=0.32)",
            "電池冷卻鋁管", "Coolant Manifolds", "powertrain", "est", "串聯熱泵、電池與逆變器液冷管路。", "陽極鋁管")

    # ---- 7. CHASSIS ----
    cb.part("subframe_front", "(union([(box(1020, 124, 180) | bevel(sharp, 12, segs=1) | move(1560, 450, 378) | mirror(y)), (cyl(108, 280, segs=18) | move(X_FA, 500, 565) | mirror(y)), box(175, 980, 115) | move(2060, 0, 405)])) | mat(\"casting\", color=(0.56,0.59,0.64), metallic=0.84, roughness=0.36)",
            "前鋁合金一體副車架", "Front Subframe Casting", "chassis", "teardown", "高剛性輕量鋁合金前結構件。", "壓鑄鋁合金")
    cb.part("subframe_rear", "(union([(box(1160, 128, 200) | bevel(sharp, 12, segs=1) | move(-1520, 470, 405) | mirror(y)), (cyl(112, 265, segs=18) | move(X_RA, 510, 555) | mirror(y)), box(195, 1020, 130) | move(-1040, 0, 390), box(185, 1020, 120) | move(-2040, 0, 415)])) | mat(\"casting\", color=(0.56,0.59,0.64), metallic=0.84, roughness=0.36)",
            "後鋁合金一體壓鑄車體", "Rear Gigacasting", "chassis", "teardown", "一體壓鑄後車體大幅提升扭轉剛性與靜肅性。", "免熱處理壓鑄鋁")
    cb.part("steering_rack", f"(cyl(30, 1220, segs=18, axis=y) | move({f(X_FA - 150)}, 0, 285)) | mat(\"steel\", color=steel_c, metallic=0.88, roughness=0.30)",
            "電動轉向機 (EPS)", "EPS Steering Rack", "chassis", "est", "轉向反應精準之房車調校齒比轉向機。", "合金鋼殼")
    cb.part("tie_rods_f", f"(cyl(11, 1340, segs=12, axis=y) | move({f(X_FA - 118)}, 0, 295)) | mat(\"steel\", color=(0.32,0.35,0.40), metallic=0.88, roughness=0.32)",
            "前轉向拉桿", "Front Tie Rods", "chassis", "est", "連結轉向機與前轉向節。", "鍛造合金鋼")

    for tag, ax, sy, zh_s in [
        ("fl", X_FA, 540, "左前"), ("fr", X_FA, -540, "右前"),
        ("rl", X_RA, 550, "左後"), ("rr", X_RA, -550, "右後"),
    ]:
        helix_pts = ", ".join(
            pt3(ax + 52 * math.cos(2 * math.pi * i / 24), sy + 52 * math.sin(2 * math.pi * i / 24), 385 + i * 3.8)
            for i in range(44)
        )
        cb.part(
            f"strut_{tag}",
            f"(cyl(42, 325, segs=18) | move({f(ax)}, {f(sy)}, 490) | mat(\"steel\", color=(0.24,0.27,0.31), metallic=0.84, roughness=0.30))"
            f" | add(tube([{helix_pts}], r=8.0) | mat(\"shock_gold\", color=(0.14,0.16,0.20), metallic=0.80, roughness=0.32))"
            f" | add(cyl(62, 30, segs=18) | move({f(ax)}, {f(sy)}, 660) | mat(\"alloy\", color=alloy_c, metallic=0.88, roughness=0.25))",
            f"{zh_s} FSD 減震支柱", f"FSD Strut {tag.upper()}", "chassis", "official", "Highland 全新頻率感應減震器，兼顧過彎支撐與舒適濾震。", "頻率感應阻尼筒",
        )
    cb.part("control_arms_f", f"((box(220, 345, 30) | bevel(all, 6, segs=1) | move({f(X_FA)}, 520, 250)) | add(box(185, 290, 24) | bevel(all, 6, segs=1) | move({f(X_FA)}, 535, 445))) | mirror(y) | mat(\"alloy\", color=alloy_c, metallic=0.86, roughness=0.32)",
            "前鍛造鋁雙 A 臂", "Front Double Wishbone", "chassis", "est", "運動化雙叉臂前懸吊。", "鍛造鋁合金")
    cb.part("control_arms_r", f"((box(230, 355, 32) | bevel(all, 6, segs=1) | move({f(X_RA)}, 525, 260)) | add(box(195, 295, 26) | bevel(all, 6, segs=1) | move({f(X_RA)}, 535, 440))) | mirror(y) | mat(\"alloy\", color=alloy_c, metallic=0.86, roughness=0.32)",
            "後多連桿懸吊", "Rear Multi-Link Arms", "chassis", "est", "兼顧高速穩定性與操控感。", "鍛造鋁合金")
    cb.part("half_shafts_f", f"(cyl(24, 1340, segs=18, axis=y) | move({f(X_FA)}, 0, {f(Z_WHEEL)})) | mat(\"steel\", color=steel_c, metallic=0.90, roughness=0.28)",
            "前等速傳動半軸", "Front Half Shafts", "chassis", "est", "前輪驅動傳動軸。", "高強合金鋼")
    cb.part("half_shafts_r", f"(cyl(26, 1340, segs=18, axis=y) | move({f(X_RA)}, 0, {f(Z_WHEEL)})) | mat(\"steel\", color=steel_c, metallic=0.90, roughness=0.28)",
            "後等速傳動半軸", "Rear Half Shafts", "chassis", "est", "後輪驅動傳動軸。", "高強合金鋼")
    cb.part("sway_bars", f"union([cyl(15, 1140, segs=14, axis=y) | move({f(X_FA - 130)}, 0, 250), cyl(15, 1140, segs=14, axis=y) | move({f(X_RA + 130)}, 0, 260)]) | mat(\"steel\", color=(0.28,0.30,0.34), metallic=0.85, roughness=0.36)",
            "前後防傾桿", "Anti-Roll Sway Bars", "chassis", "est", "降低彎道側傾角。", "彈簧鋼")

    # ---- 8. WHEELS & BRAKES (235/45R18 OD=668.7 mm, Ø320/Ø335 brakes!) ----
    cb.raw(f"_w_m3 = {tire_rim_expr(R_TIRE, W_TIRE, R_RIM, spoke_count=10, rim_w=215.9, lug_count=5, pcd=114.3, hub_r=32.0, offset_y=26.0, outer_side=1)}")
    cb.part("wheel_fl", f"_w_m3 | move({f(X_FA)}, {f(Y_WHEEL)}, {f(Z_WHEEL)})",
            "左前 18 吋輪胎與輪圈", "Wheel FL (235/45R18)", "wheel", "official",
            "官方 235/45R18（外徑 668.7 mm，底面精確貼地 Y=0），18×8.5J ET38，5×114.3 mm CB64.1，扭力 175 Nm。", "靜音胎＋18 吋合金圈")
    cb.part("wheel_fr", f"(_w_m3 | rot(0, 0, 180)) | move({f(X_FA)}, {f(-Y_WHEEL)}, {f(Z_WHEEL)})",
            "右前 18 吋輪胎與輪圈", "Wheel FR (235/45R18)", "wheel", "official", "官方前輪距 1,584 mm（輪心 ±792 mm）。", "靜音胎＋18 吋合金圈")
    cb.part("wheel_rl", f"_w_m3 | move({f(X_RA)}, {f(Y_WHEEL)}, {f(Z_WHEEL)})",
            "左後 18 吋輪胎與輪圈", "Wheel RL (235/45R18)", "wheel", "official", "拆卸 Photon 氣動輪蓋可檢視 10 輻合金圈。", "靜音胎＋18 吋合金圈")
    cb.part("wheel_rr", f"(_w_m3 | rot(0, 0, 180)) | move({f(X_RA)}, {f(-Y_WHEEL)}, {f(Z_WHEEL)})",
            "右後 18 吋輪胎與輪圈", "Wheel RR (235/45R18)", "wheel", "official", "官方後輪距 1,584 mm。", "靜音胎＋18 吋合金圈")

    cb.raw(f"_cov_m3 = {aero_cover_expr(R_RIM, blade_count=8)}")
    for tag, ax, side_s, zh_s in [
        ("fl", X_FA, 1, "左前"), ("fr", X_FA, -1, "右前"),
        ("rl", X_RA, 1, "左後"), ("rr", X_RA, -1, "右後"),
    ]:
        cb.part(f"aero_cover_{tag}", f"_cov_m3 | move({f(ax)}, {f(side_s * (Y_WHEEL + 100.0))}, {f(Z_WHEEL)})",
                f"{zh_s} Photon 氣動輪蓋", f"Photon Cover {tag.upper()}", "wheel", "official",
                "Highland 原廠 18 吋低風阻 Photon 輪蓋，動態可一鍵拆卸。", "ABS 消光空力護蓋")

    for tag, ax, side_s, r_d, t_d, zh_s in [
        ("fl", X_FA, 1, 160.0, 25.0, "左前"), ("fr", X_FA, -1, 160.0, 25.0, "右前"),
        ("rl", X_RA, 1, 167.5, 20.0, "左後"), ("rr", X_RA, -1, 167.5, 20.0, "右後"),
    ]:
        by = side_s * (Y_WHEEL - 66.0)
        ox = -114.0 if ax > 0 else 118.0
        cal_h = 148 if ax > 0 else 140
        desc = f"官方通風煞車碟 Ø{int(r_d*2)}×{int(t_d)} mm。"
        cb.part(
            f"brake_{tag}",
            f"((cyl({f(r_d)}, {f(t_d)}, segs=36, axis=y) | move({f(ax)}, {f(by)}, {f(Z_WHEEL)})) | mat(\"brake_disc\", color=(0.58,0.60,0.64), metallic=0.90, roughness=0.30))"
            f" | add((box(92, 66, {cal_h}) | bevel(all, 12, segs=2) | move({f(ax + ox)}, {f(by + side_s * 10)}, {f(Z_WHEEL + 12)})) | mat(\"caliper\", color=(0.30,0.32,0.36), metallic=0.72, roughness=0.36))",
            f"{zh_s}通風煞車碟與卡鉗", f"Brake Assembly {tag.upper()}", "wheel", "official", desc, "通風鑄鐵碟＋鋁卡鉗",
        )
        cb.part(
            f"hub_knuckle_{tag}",
            f"(cyl(88, 58, segs=18, axis=y) | move({f(ax)}, {f(side_s * (Y_WHEEL - 130.0))}, {f(Z_WHEEL)}) | add(box(104, 70, 208) | bevel(all, 8, segs=1) | move({f(ax)}, {f(side_s * (Y_WHEEL - 130.0))}, {f(Z_WHEEL)}))) | mat(\"alloy\", color=(0.48,0.52,0.56), metallic=0.84, roughness=0.35)",
            f"{zh_s}轉向節羊角", f"Hub Knuckle {tag.upper()}", "wheel", "est", "鋁合金轉向節與輪軸軸承座。", "鍛造鋁合金",
        )

    sculta_path = out_dir / "010_Model3_Highland_v2.sculta"
    parts_path = proj_dir / "scripts/m3_parts.json"
    glb_path = out_dir / "010_Model3_Highland_v2.glb"
    png_path = out_dir / "010_Model3_Highland_v2_quad.png"
    svg_path = out_dir / "010_Model3_Highland_v2.svg"
    cb.write(sculta_path, parts_path)
    stats = eval_and_audit_sculta(sculta_path, glb_path, png_path, svg_path, cb.parts, cell_prefix="cell_m3")
    (proj_dir / "scripts/m3_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Model 3 Highland v2 DONE: {len(cb.parts)} selectable parts, {stats['cell_count']} cells!")


if __name__ == "__main__":
    main()
