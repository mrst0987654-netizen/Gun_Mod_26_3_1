#!/usr/bin/env python3
"""Erzeugt die 3D-Modelle (*_3d.json) und alle PNG-Texturen der Mod.

Wird vom GitHub-Workflow vor dem Gradle-Build ausgefuehrt. Lokal: python3 tools/generate_assets.py
Braucht nur Python 3 (keine Zusatzpakete).
"""
import base64
import json
import struct
import zlib
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "sniper-mod/src/main/resources/assets/sniper"

# Gemeinsame Farbpalette aller Waffenmodelle (16 Felder zu je 4x4 Pixeln -> gun_palette.png)
PALETTE_RGB = {
    'dark': (52, 56, 64),  # Zelle 0,0
    'steel': (84, 90, 100),  # Zelle 1,0
    'brown': (120, 82, 48),  # Zelle 2,0
    'red': (190, 50, 40),  # Zelle 3,0
    'black': (20, 20, 24),  # Zelle 0,1
    'gray': (110, 116, 126),  # Zelle 1,1
    'orange': (230, 120, 30),  # Zelle 2,1
    'gold': (220, 180, 60),  # Zelle 3,1
    'light': (150, 156, 166),  # Zelle 0,2
    'dbrown': (96, 62, 34),  # Zelle 1,2
    'olive': (78, 90, 56),  # Zelle 2,2
    'dolive': (50, 60, 36),  # Zelle 3,2
    'cyan': (60, 220, 255),  # Zelle 0,3
    'glass': (50, 130, 185),  # Zelle 1,3
    'chrome': (200, 206, 216),  # Zelle 2,3
    'tan': (165, 145, 105),  # Zelle 3,3
}

# Allgemeine Einstellungen der Modelle (Texturen + Halteposition in Hand)
REST = {"textures":{"0":"sniper:item/gun_palette","particle":"sniper:item/gun_palette"},"display":{"thirdperson_righthand":{"rotation":[0,0,0],"translation":[0,3,-2],"scale":[0.9,0.9,0.9]},"thirdperson_lefthand":{"rotation":[0,0,0],"translation":[0,3,-2],"scale":[0.9,0.9,0.9]},"firstperson_righthand":{"rotation":[0,0,0],"translation":[3.5,-2.5,-4],"scale":[1.0,1.0,1.0]},"firstperson_lefthand":{"rotation":[0,0,0],"translation":[-3.5,-2.5,-4],"scale":[1.0,1.0,1.0]}}}

# Elemente: [Name, from, to, uv] oder [Name, from, to, uv, rotation]; alle 6 Seiten teilen sich die UV-Flaeche.
MODELS = {
    'pistol_3d': [
        ["slide",[7.2,8.6,2.0],[8.8,10.0,11.5],[0,0,4,4]],
        ["slide_top",[7.5,10.0,2.4],[8.5,10.15,11.2],[0,4,4,8]],
        ["muzzle",[7.55,8.9,1.3],[8.45,9.7,2.0],[4,0,8,4]],
        ["bore",[7.75,9.05,1.25],[8.25,9.55,1.3],[0,4,4,8]],
        ["front_sight",[7.8,10.15,2.6],[8.2,10.55,3.1],[0,4,4,8]],
        ["rear_sight_l",[7.5,10.15,10.5],[7.85,10.5,11.1],[0,4,4,8]],
        ["rear_sight_r",[8.15,10.15,10.5],[8.5,10.5,11.1],[0,4,4,8]],
        ["rib_l0",[7.12,8.8,8.7],[7.2,9.9,8.95],[0,4,4,8]],
        ["rib_r0",[8.8,8.8,8.7],[8.88,9.9,8.95],[0,4,4,8]],
        ["rib_l1",[7.12,8.8,9.25],[7.2,9.9,9.5],[0,4,4,8]],
        ["rib_r1",[8.8,8.8,9.25],[8.88,9.9,9.5],[0,4,4,8]],
        ["rib_l2",[7.12,8.8,9.8],[7.2,9.9,10.05],[0,4,4,8]],
        ["rib_r2",[8.8,8.8,9.8],[8.88,9.9,10.05],[0,4,4,8]],
        ["rib_l3",[7.12,8.8,10.35],[7.2,9.9,10.6],[0,4,4,8]],
        ["rib_r3",[8.8,8.8,10.35],[8.88,9.9,10.6],[0,4,4,8]],
        ["ejection_port",[8.8,9.0,5.6],[8.86,9.8,7.6],[0,4,4,8]],
        ["frame",[7.3,7.6,3.2],[8.7,8.6,10.8],[4,4,8,8]],
        ["dust_cover",[7.35,7.9,2.0],[8.65,8.6,3.2],[4,4,8,8]],
        ["guard_front",[7.4,6.7,5.5],[8.6,7.9,5.85],[0,0,4,4]],
        ["guard_bottom",[7.4,6.7,5.5],[8.6,7.05,8.4],[0,0,4,4]],
        ["trigger",[7.75,6.9,6.6],[8.25,8.0,6.95],[8,12,12,16]],
        ["grip",[7.3,3.2,8.0],[8.7,7.9,10.8],[0,0,4,4],{"origin":[8,7.9,9.4],"axis":"x","angle":-22.5}],
        ["grip_panel_l",[7.22,3.9,8.3],[7.3,7.4,10.5],[0,4,4,8],{"origin":[8,7.9,9.4],"axis":"x","angle":-22.5}],
        ["grip_panel_r",[8.7,3.9,8.3],[8.78,7.4,10.5],[0,4,4,8],{"origin":[8,7.9,9.4],"axis":"x","angle":-22.5}],
        ["mag_base",[7.4,2.7,8.5],[8.6,3.3,11.0],[4,0,8,4],{"origin":[8,7.9,9.4],"axis":"x","angle":-22.5}],
        ["hammer",[7.65,9.5,11.5],[8.35,10.0,11.9],[4,0,8,4]],
    ],
    'sniper_3d': [
        ["barrel",[7.65,8.4,0.4],[8.35,9.1,8.0],[4,0,8,4]],
        ["brake_a",[7.3,8.05,0.0],[8.7,9.45,0.45],[0,4,4,8]],
        ["brake_core",[7.5,8.25,0.45],[8.5,9.25,0.85],[0,0,4,4]],
        ["brake_b",[7.3,8.05,0.85],[8.7,9.45,1.3],[0,4,4,8]],
        ["brake_core2",[7.5,8.25,1.3],[8.5,9.25,1.65],[0,0,4,4]],
        ["brake_c",[7.3,8.05,1.65],[8.7,9.45,2.1],[0,4,4,8]],
        ["forend",[7.1,7.7,3.2],[8.9,9.3,8.6],[8,8,12,12]],
        ["forend_rail",[7.5,9.3,3.4],[8.5,9.45,8.4],[0,0,4,4]],
        ["bipod_mount",[7.4,7.3,4.2],[8.6,7.7,4.9],[4,0,8,4]],
        ["bipod_l",[7.0,5.9,4.2],[7.35,7.4,4.6],[4,0,8,4],{"origin":[7.2,7.4,4.4],"axis":"x","angle":22.5}],
        ["bipod_r",[8.65,5.9,4.2],[9.0,7.4,4.6],[4,0,8,4],{"origin":[8.8,7.4,4.4],"axis":"x","angle":22.5}],
        ["bipod_foot_l",[6.95,5.6,3.4],[7.4,5.95,4.1],[0,4,4,8]],
        ["bipod_foot_r",[8.6,5.6,3.4],[9.05,5.95,4.1],[0,4,4,8]],
        ["receiver",[7.1,8.0,8.4],[8.9,9.9,12.4],[0,0,4,4]],
        ["receiver_top",[7.5,9.9,8.4],[8.5,10.15,12.4],[0,4,4,8]],
        ["bolt_arm",[8.9,9.0,10.2],[9.85,9.4,10.55],[4,0,8,4]],
        ["bolt_knob",[9.85,8.8,10.05],[10.4,9.6,10.75],[0,4,4,8]],
        ["magazine",[7.5,5.7,8.7],[8.5,8.0,10.5],[4,0,8,4]],
        ["mag_base",[7.4,5.4,8.6],[8.6,5.7,10.6],[0,4,4,8]],
        ["guard_bottom",[7.6,6.9,10.9],[8.4,7.2,12.9],[0,0,4,4]],
        ["guard_front",[7.6,6.9,10.9],[8.4,8.0,11.2],[0,0,4,4]],
        ["trigger",[7.85,7.2,11.7],[8.15,8.1,12.0],[8,12,12,16]],
        ["ring_front",[7.4,10.15,8.0],[8.6,10.6,8.6],[4,0,8,4]],
        ["ring_rear",[7.4,10.15,10.7],[8.6,10.6,11.3],[4,0,8,4]],
        ["scope_tube",[7.4,10.6,6.6],[8.6,11.8,13.0],[0,4,4,8]],
        ["scope_bell",[7.1,10.3,5.8],[8.9,12.1,7.5],[0,0,4,4]],
        ["lens_front",[7.25,10.45,5.74],[8.75,11.95,5.8],[4,12,8,16]],
        ["scope_eye",[7.25,10.45,12.6],[8.75,11.95,13.7],[0,0,4,4]],
        ["lens_rear",[7.45,10.65,13.7],[8.55,11.75,13.75],[4,12,8,16]],
        ["turret_top",[7.75,11.8,9.2],[8.25,12.4,9.8],[4,0,8,4]],
        ["turret_side",[8.6,10.9,9.2],[9.2,11.5,9.8],[4,0,8,4]],
        ["pistol_grip",[7.4,4.4,12.2],[8.6,8.0,13.4],[0,0,4,4],{"origin":[8,8.0,12.8],"axis":"x","angle":-22.5}],
        ["stock_main",[7.3,7.1,12.4],[8.7,9.0,15.6],[8,8,12,12]],
        ["cheek",[7.3,9.0,12.6],[8.7,10.0,14.8],[8,8,12,12]],
        ["butt_pad",[7.2,6.5,15.6],[8.8,9.7,16.0],[0,4,4,8]],
        ["stock_strip",[7.8,6.9,13.0],[8.2,7.1,15.6],[12,8,16,12]],
    ],
    'rifle_3d': [
        ["flash_hider",[7.4,8.5,0.0],[8.6,9.7,1.0],[0,4,4,8]],
        ["flash_slot",[7.9,8.5,0.2],[8.1,9.7,0.8],[0,0,4,4]],
        ["barrel",[7.65,8.7,1.0],[8.35,9.5,5.5],[4,0,8,4]],
        ["front_sight_base",[7.5,9.5,1.4],[8.5,9.9,2.4],[0,0,4,4]],
        ["front_sight",[7.85,9.9,1.7],[8.15,10.8,2.0],[0,4,4,8]],
        ["gas_tube",[7.7,9.5,3.0],[8.3,9.95,8.8],[4,0,8,4]],
        ["gas_block",[7.5,9.4,2.8],[8.5,10.0,3.6],[0,0,4,4]],
        ["handguard_low",[7.2,7.6,3.8],[8.8,9.0,8.4],[4,8,8,12]],
        ["handguard_up",[7.3,9.0,5.0],[8.7,10.0,8.4],[4,8,8,12]],
        ["hg_cap",[7.15,7.5,3.6],[8.85,9.1,3.9],[4,0,8,4]],
        ["receiver",[7.2,7.8,8.4],[8.8,10.0,12.6],[0,0,4,4]],
        ["dust_cover",[7.4,10.0,8.8],[8.6,10.4,12.4],[4,0,8,4]],
        ["rear_sight",[7.55,10.4,8.9],[8.45,10.75,9.6],[0,4,4,8]],
        ["sight_notch",[7.95,10.75,9.1],[8.05,10.95,9.4],[0,4,4,8]],
        ["charge_handle",[8.8,9.2,9.8],[9.5,9.6,10.3],[4,0,8,4]],
        ["charge_knob",[9.5,9.0,9.7],[9.8,9.9,10.4],[0,4,4,8]],
        ["ejection_port",[8.8,9.0,9.0],[8.86,9.8,11.0],[0,4,4,8]],
        ["selector",[8.8,8.4,11.2],[9.0,9.2,11.7],[8,12,12,16]],
        ["mag_upper",[7.4,5.9,8.7],[8.6,7.9,10.2],[4,0,8,4]],
        ["mag_lower",[7.4,3.0,8.7],[8.6,5.9,10.2],[4,0,8,4],{"origin":[8,5.9,9.45],"axis":"x","angle":22.5}],
        ["mag_base",[7.35,2.7,8.65],[8.65,3.1,10.25],[0,0,4,4],{"origin":[8,5.9,9.45],"axis":"x","angle":22.5}],
        ["mag_rib_l",[7.34,4.0,8.9],[7.4,7.7,10.0],[0,0,4,4],{"origin":[8,5.9,9.45],"axis":"x","angle":22.5}],
        ["mag_rib_r",[8.6,4.0,8.9],[8.66,7.7,10.0],[0,0,4,4],{"origin":[8,5.9,9.45],"axis":"x","angle":22.5}],
        ["pistol_grip",[7.4,5.0,12.0],[8.6,8.0,13.3],[0,4,4,8],{"origin":[8,8.0,12.6],"axis":"x","angle":-22.5}],
        ["guard_front",[7.6,7.0,10.4],[8.4,7.9,10.7],[0,0,4,4]],
        ["guard_bottom",[7.6,7.0,10.4],[8.4,7.3,12.2],[0,0,4,4]],
        ["trigger",[7.85,7.3,11.2],[8.15,8.0,11.5],[8,12,12,16]],
        ["stock_neck",[7.35,7.6,12.6],[8.65,9.6,14.0],[4,8,8,12]],
        ["stock_butt",[7.3,6.7,14.0],[8.7,9.4,15.8],[4,8,8,12]],
        ["butt_plate",[7.2,6.5,15.8],[8.8,9.5,16.0],[0,4,4,8]],
    ],
    'shotgun_3d': [
        ["barrel",[7.55,9.0,0.0],[8.45,9.85,9.6],[4,0,8,4]],
        ["barrel_band",[7.4,8.9,0.0],[8.6,9.95,0.35],[0,0,4,4]],
        ["bead",[7.85,9.85,0.2],[8.15,10.25,0.6],[12,4,16,8]],
        ["rib",[7.8,9.85,0.6],[8.2,10.0,9.4],[0,0,4,4]],
        ["mag_tube",[7.55,8.05,2.6],[8.45,8.9,9.6],[4,0,8,4]],
        ["tube_cap",[7.4,7.95,2.4],[8.6,9.0,2.8],[0,0,4,4]],
        ["tube_clamp",[7.45,8.8,4.6],[8.55,9.1,5.0],[0,0,4,4]],
        ["forend",[7.2,7.5,5.2],[8.8,8.95,8.8],[4,8,8,12]],
        ["groove_l0",[7.15,7.6,5.5],[7.2,8.85,5.7],[0,4,4,8]],
        ["groove_r0",[8.8,7.6,5.5],[8.85,8.85,5.7],[0,4,4,8]],
        ["groove_l1",[7.15,7.6,6.1],[7.2,8.85,6.3],[0,4,4,8]],
        ["groove_r1",[8.8,7.6,6.1],[8.85,8.85,6.3],[0,4,4,8]],
        ["groove_l2",[7.15,7.6,6.7],[7.2,8.85,6.9],[0,4,4,8]],
        ["groove_r2",[8.8,7.6,6.7],[8.85,8.85,6.9],[0,4,4,8]],
        ["groove_l3",[7.15,7.6,7.3],[7.2,8.85,7.5],[0,4,4,8]],
        ["groove_r3",[8.8,7.6,7.3],[8.85,8.85,7.5],[0,4,4,8]],
        ["groove_l4",[7.15,7.6,7.9],[7.2,8.85,8.1],[0,4,4,8]],
        ["groove_r4",[8.8,7.6,7.9],[8.85,8.85,8.1],[0,4,4,8]],
        ["receiver",[7.2,8.2,9.6],[8.8,10.2,12.8],[0,0,4,4]],
        ["receiver_top",[7.5,10.2,9.8],[8.5,10.4,12.6],[0,4,4,8]],
        ["ejection_port",[8.8,9.0,10.0],[8.86,9.9,11.8],[0,4,4,8]],
        ["loading_gate",[7.5,7.9,10.0],[8.5,8.2,11.6],[4,0,8,4]],
        ["slide_release",[8.8,8.4,12.2],[9.0,8.8,12.6],[8,12,12,16]],
        ["guard_front",[7.6,7.3,11.4],[8.4,8.2,11.7],[0,0,4,4]],
        ["guard_bottom",[7.6,7.3,11.4],[8.4,7.6,13.2],[0,0,4,4]],
        ["trigger",[7.85,7.6,12.2],[8.15,8.3,12.5],[8,12,12,16]],
        ["stock_wrist",[7.35,7.6,12.8],[8.65,9.9,14.2],[4,8,8,12]],
        ["stock_mid",[7.3,7.0,14.2],[8.7,9.6,15.4],[4,8,8,12]],
        ["stock_butt",[7.3,6.3,15.4],[8.7,9.3,15.85],[4,8,8,12]],
        ["butt_pad",[7.25,6.2,15.85],[8.75,9.4,16.0],[0,4,4,8]],
    ],
    'railgun_3d': [
        ["rail_l",[6.9,8.1,0.0],[7.5,9.1,10.2],[8,12,12,16]],
        ["rail_r",[8.5,8.1,0.0],[9.1,9.1,10.2],[8,12,12,16]],
        ["channel",[7.5,8.3,0.2],[8.5,8.8,10.0],[0,12,4,16]],
        ["channel_base",[7.3,7.9,0.4],[8.7,8.3,10.0],[0,0,4,4]],
        ["coil0_top",[6.7,9.1,1.0],[9.3,9.6,1.9],[4,0,8,4]],
        ["coil0_l",[6.7,7.7,1.0],[7.2,9.6,1.9],[4,0,8,4]],
        ["coil0_r",[8.8,7.7,1.0],[9.3,9.6,1.9],[4,0,8,4]],
        ["coil0_bot",[7.2,7.7,1.0],[8.8,8.1,1.9],[4,0,8,4]],
        ["coil0_glow",[7.6,9.6,1.15],[8.4,9.75,1.75],[0,12,4,16]],
        ["coil1_top",[6.7,9.1,3.0],[9.3,9.6,3.9],[4,0,8,4]],
        ["coil1_l",[6.7,7.7,3.0],[7.2,9.6,3.9],[4,0,8,4]],
        ["coil1_r",[8.8,7.7,3.0],[9.3,9.6,3.9],[4,0,8,4]],
        ["coil1_bot",[7.2,7.7,3.0],[8.8,8.1,3.9],[4,0,8,4]],
        ["coil1_glow",[7.6,9.6,3.15],[8.4,9.75,3.75],[0,12,4,16]],
        ["coil2_top",[6.7,9.1,5.0],[9.3,9.6,5.9],[4,0,8,4]],
        ["coil2_l",[6.7,7.7,5.0],[7.2,9.6,5.9],[4,0,8,4]],
        ["coil2_r",[8.8,7.7,5.0],[9.3,9.6,5.9],[4,0,8,4]],
        ["coil2_bot",[7.2,7.7,5.0],[8.8,8.1,5.9],[4,0,8,4]],
        ["coil2_glow",[7.6,9.6,5.15],[8.4,9.75,5.75],[0,12,4,16]],
        ["coil3_top",[6.7,9.1,7.0],[9.3,9.6,7.9],[4,0,8,4]],
        ["coil3_l",[6.7,7.7,7.0],[7.2,9.6,7.9],[4,0,8,4]],
        ["coil3_r",[8.8,7.7,7.0],[9.3,9.6,7.9],[4,0,8,4]],
        ["coil3_bot",[7.2,7.7,7.0],[8.8,8.1,7.9],[4,0,8,4]],
        ["coil3_glow",[7.6,9.6,7.15],[8.4,9.75,7.75],[0,12,4,16]],
        ["muzzle_ring_l",[6.6,7.6,0.0],[7.2,9.7,0.6],[8,12,12,16]],
        ["muzzle_ring_r",[8.8,7.6,0.0],[9.4,9.7,0.6],[8,12,12,16]],
        ["muzzle_ring_t",[7.2,9.1,0.0],[8.8,9.7,0.6],[8,12,12,16]],
        ["body",[7.0,7.4,9.6],[9.0,9.8,13.0],[0,0,4,4]],
        ["body_cap",[7.2,9.8,9.8],[8.8,10.1,12.8],[4,0,8,4]],
        ["cell_cap_f",[7.3,10.1,9.7],[8.7,11.1,10.1],[0,4,4,8]],
        ["cell_cap_r",[7.3,10.1,12.3],[8.7,11.1,12.7],[0,4,4,8]],
        ["cell_glass",[7.2,10.2,10.1],[8.8,10.95,12.3],[0,12,4,16]],
        ["cell_core",[7.55,10.95,10.3],[8.45,11.15,12.1],[4,12,8,16]],
        ["status_light",[9.0,8.8,10.2],[9.15,9.2,10.6],[12,0,16,4]],
        ["status_cyan",[9.0,8.8,10.9],[9.15,9.2,11.3],[0,12,4,16]],
        ["foregrip",[7.4,5.9,5.6],[8.6,7.7,7.0],[0,4,4,8]],
        ["foregrip_cap",[7.3,5.6,5.5],[8.7,5.9,7.1],[4,0,8,4]],
        ["pistol_grip",[7.4,4.7,12.2],[8.6,7.6,13.5],[0,4,4,8],{"origin":[8,7.6,12.8],"axis":"x","angle":-22.5}],
        ["guard_bottom",[7.6,6.9,10.6],[8.4,7.2,12.4],[4,0,8,4]],
        ["guard_front",[7.6,6.9,10.6],[8.4,7.9,10.9],[4,0,8,4]],
        ["trigger",[7.85,7.2,11.5],[8.15,8.0,11.8],[0,12,4,16]],
        ["stock",[7.2,7.0,13.0],[8.8,9.4,15.6],[0,0,4,4]],
        ["stock_strip",[7.75,9.4,13.2],[8.25,9.55,15.4],[0,12,4,16]],
        ["stock_pad",[7.1,6.8,15.6],[8.9,9.6,16.0],[4,0,8,4]],
    ],
    'minigun_3d': [
        ["barrel0",[8.7,8.3,0.0],[9.3,8.9,9.4],[4,4,8,8]],
        ["barrel1",[8.2,9.166,0.0],[8.8,9.766,9.4],[4,4,8,8]],
        ["barrel2",[7.2,9.166,0.0],[7.8,9.766,9.4],[4,4,8,8]],
        ["barrel3",[6.7,8.3,0.0],[7.3,8.9,9.4],[4,4,8,8]],
        ["barrel4",[7.2,7.434,0.0],[7.8,8.034,9.4],[4,4,8,8]],
        ["barrel5",[8.2,7.434,0.0],[8.8,8.034,9.4],[4,4,8,8]],
        ["shaft",[7.5,8.1,0.0],[8.5,9.1,10.0],[0,4,4,8]],
        ["plate_front_h",[6.15,7.35,0.9],[9.85,9.85,1.5],[0,0,4,4]],
        ["plate_front_v",[6.75,6.75,0.9],[9.25,10.45,1.5],[0,0,4,4]],
        ["plate_mid_h",[6.15,7.35,4.8],[9.85,9.85,5.4],[0,0,4,4]],
        ["plate_mid_v",[6.75,6.75,4.8],[9.25,10.45,5.4],[0,0,4,4]],
        ["plate_rear_h",[6.15,7.35,8.6],[9.85,9.85,9.5],[0,0,4,4]],
        ["plate_rear_v",[6.75,6.75,8.6],[9.25,10.45,9.5],[0,0,4,4]],
        ["muzzle_ring",[6.1,7.3,0.0],[9.9,9.9,0.5],[4,0,8,4]],
        ["muzzle_ring_v",[6.7,6.7,0.0],[9.3,10.5,0.5],[4,0,8,4]],
        ["housing_h",[6.0,7.3,9.5],[10.0,9.9,14.0],[0,0,4,4]],
        ["housing_v",[6.7,6.6,9.5],[9.3,10.6,14.0],[0,0,4,4]],
        ["housing_band",[5.9,8.1,11.2],[10.1,9.1,11.9],[4,0,8,4]],
        ["motor",[6.4,7.0,14.0],[9.6,10.2,15.2],[4,0,8,4]],
        ["motor_cap",[7.0,7.6,15.2],[9.0,9.6,15.7],[0,4,4,8]],
        ["warning_stripe",[7.4,9.9,10.0],[8.6,9.95,13.4],[12,0,16,4]],
        ["carry_front",[7.6,9.9,10.2],[8.4,11.9,10.8],[0,4,4,8]],
        ["carry_rear",[7.6,9.9,12.8],[8.4,11.9,13.4],[0,4,4,8]],
        ["carry_bar",[7.6,11.5,10.2],[8.4,12.0,13.4],[0,0,4,4]],
        ["pistol_grip",[7.4,4.2,12.0],[8.6,6.9,13.3],[0,4,4,8],{"origin":[8,6.9,12.6],"axis":"x","angle":-22.5}],
        ["trigger_guard",[7.6,6.2,10.4],[8.4,6.45,12.2],[0,0,4,4]],
        ["trigger",[7.85,6.45,11.2],[8.15,7.0,11.5],[8,12,12,16]],
        ["ammo_box",[6.9,4.9,9.6],[9.1,6.4,13.0],[12,4,16,8]],
        ["ammo_lid",[6.8,6.4,9.5],[9.2,6.65,13.1],[4,0,8,4]],
        ["belt_feed",[8.9,6.6,9.6],[9.5,8.0,10.6],[4,0,8,4]],
        ["belt",[9.1,7.2,10.6],[9.4,7.6,11.4],[12,4,16,8]],
    ],
    'rpg_3d': [
        ["tube_h",[7.0,8.15,2.0],[9.0,9.45,12.6],[8,8,12,12]],
        ["tube_v",[7.35,7.8,2.0],[8.65,9.8,12.6],[8,8,12,12]],
        ["flare_h",[6.55,7.85,12.6],[9.45,9.75,14.8],[0,0,4,4]],
        ["flare_v",[7.05,7.35,12.6],[8.95,10.25,14.8],[0,0,4,4]],
        ["throat_h",[6.8,8.0,12.0],[9.2,9.6,12.6],[4,0,8,4]],
        ["throat_v",[7.2,7.6,12.0],[8.8,10.0,12.6],[4,0,8,4]],
        ["muzzle_h",[6.75,8.0,1.4],[9.25,9.6,2.2],[0,0,4,4]],
        ["muzzle_v",[7.2,7.55,1.4],[8.8,10.05,2.2],[0,0,4,4]],
        ["heatshield",[6.85,7.65,4.4],[9.15,9.95,7.6],[4,8,8,12]],
        ["band_a",[6.8,7.6,4.2],[9.2,10.0,4.45],[4,0,8,4]],
        ["band_b",[6.8,7.6,7.55],[9.2,10.0,7.8],[4,0,8,4]],
        ["warhead_h",[6.65,7.95,-2.6],[9.35,9.65,1.4],[12,8,16,12]],
        ["warhead_v",[7.15,7.45,-2.6],[8.85,10.15,1.4],[12,8,16,12]],
        ["warhead_band",[6.6,7.4,-0.4],[9.4,10.2,-0.1],[8,4,12,8]],
        ["nose_1",[7.0,7.8,-3.6],[9.0,9.8,-2.6],[12,8,16,12]],
        ["nose_2",[7.35,8.15,-4.4],[8.65,9.45,-3.6],[12,0,16,4]],
        ["nose_tip",[7.7,8.5,-5.0],[8.3,9.1,-4.4],[0,4,4,8]],
        ["foregrip",[7.5,5.6,4.0],[8.5,7.9,4.9],[4,8,8,12]],
        ["pistol_grip",[7.5,4.9,8.6],[8.5,7.9,9.7],[4,8,8,12],{"origin":[8,7.9,9.1],"axis":"x","angle":-22.5}],
        ["grip_mount",[7.4,7.8,8.2],[8.6,8.1,10.0],[0,0,4,4]],
        ["guard_bottom",[7.65,7.0,6.8],[8.35,7.25,8.6],[0,0,4,4]],
        ["guard_front",[7.65,7.0,6.8],[8.35,7.9,7.05],[0,0,4,4]],
        ["trigger",[7.9,7.25,7.6],[8.1,8.0,7.85],[8,12,12,16]],
        ["flip_sight_base",[7.7,9.8,3.0],[8.3,10.0,3.8],[0,4,4,8]],
        ["flip_sight",[7.9,10.0,3.2],[8.1,10.9,3.4],[0,4,4,8]],
        ["optic_mount",[9.0,9.3,5.2],[9.5,9.8,7.2],[0,0,4,4]],
        ["optic_body",[9.2,9.8,4.6],[10.0,10.8,7.6],[0,4,4,8]],
        ["optic_lens",[9.3,9.9,4.54],[9.9,10.7,4.6],[4,12,8,16]],
        ["optic_eye",[9.3,9.9,7.6],[9.9,10.7,7.9],[0,0,4,4]],
        ["safety",[8.9,8.5,9.0],[9.1,9.1,9.5],[12,0,16,4]],
    ],
}

# Weitere PNG-Dateien (Base64), Pfade relativ zu assets/sniper
PNGS = {
    'icon.png':
        'iVBORw0KGgoAAAANSUhEUgAAAIAAAACACAYAAADDPmHLAAABp0lEQVR4nO3bMUpDQRSG0USyACvBFApZgpVVChGrNAqCpStwCRaWksoVWElAsLIUi1RWWUJAiwhW7iDu4DWP59X857SDzIR8XBgy9noAAAAAAAAAAAAAAAAAAADAX9evPsDV23rdtP54tv9bR+nE+dN74/rdYb/0O9iq3Jx6AggngHACCCeAcAIIJ4BwAggngHACCCeAcAIIJ4BwAggngHDl7wHa2h3uNb4n+Fx9dPoZq/dvywQIJ4BwAggngHACCCeAcAIIV35HHR9NGu/RXbudTiu3b+10ctLq702AcAIIJ4BwAggngHACCCeAcIObi4PSe/jLV+Xuvd5isag9QDETIJwAwgkgnADCCSCcAMIJINyg+gDVZg8Pjevz1+fyNxNdMgHCCSCcAMIJIJwAwgkgnADCDZar7043GA23G9ePd1aN623Pdz9fbvQ9vi0TIJwAwgkgnADCCSCcAMIJIFzn7wGuZ4tW9/DL8aj0/xY2nQkQTgDhBBBOAOEEEE4A4QQQbuD38mwmQDgBhBNAOAGEE0A4AYQTAAAAAAAAAAAAAAAAwD/1A2R0LVZCUZX/AAAAAElFTkSuQmCC',
    'textures/item/heavy_palette.png':
        'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAZElEQVR4nGM0sXD4z4AEpJR+IHMZtH6g8t0eoPKZGCgEA28Ao4iIBEoYRCWkoSioYFmAwv9mI0ddFwy8AYzT5ixDCYNTi2pQFFz6h2rHuSN3qOuCgTeAkYGB4T9BVbR0wcAbAADA4hX9T1G+ogAAAABJRU5ErkJggg==',
    'textures/item/minigun.png':
        'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAfUlEQVR4nGNgGAWMklJy/0OjEvAqWr1sAcPzZ48YscmxMDAwMGhoaBC0yc7J5z8y/9C+LYxwA27cuEGUc5GBpJTc/+fPHjES7QJcgGgXzCv6AGfbpj2ChwlGwMCchi5+Z4sNPAyQDSAJNEUY/W+KMEIJTCaSTUEDFBswDAAAxkcqYku7o30AAAAASUVORK5CYII=',
    'textures/item/pistol.png':
        'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAc0lEQVR4nGNgGAUUA0ZkzrQ5y/4ToykrJQquD8UAOycfggbcvnGJgYGBgeH5s0eMDAwMDEzE2IgMVDX04JoZGBgYWJAlXcSeMTAwMDDseSUFtw1ZMTaA1wWqGnoEXcSCTdBF7BlD3YpzeG0mygV0MWAYAAA8kxoj1JNkqQAAAABJRU5ErkJggg==',
    'textures/item/railgun.png':
        'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAeUlEQVR4nGNgGAX0AXe22PzHxmZgYGBgRObYOfmgSEZERTEwMDAwuElMY9j1IguDzcDAwMBEqesY0W1FBv9mbWZgYGBgWHDDliFB4zAGm4GBgYEFn+lRB5ZDGBI42AxU8AIG2Gek8X+fkQaKt/DFAlEG4APU9wLdAQDGhyv1PzjUFwAAAABJRU5ErkJggg==',
    'textures/item/rifle.png':
        'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAh0lEQVR4nGNgGAWM2AQlpeT+I/OfP3uEVR0DAwMDE7qAnZPPf2wKcQEWbJpVNfRQFD1/9ginAYwJdkpwG++xaGEoiIiKwqm5ua4C0wukAhQXwMC+BwhzFVQ0UOQO7duCEqAoYYANoGtABywLDt2DK8DmGkIAq+lycipwgx49uoPXBRQH4sADAPlXIFxMR0noAAAAAElFTkSuQmCC',
    'textures/item/rpg.png':
        'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAkUlEQVR4nGNgGAVwsM9I4/+zCrn/+NRISmHKM+4z0vjPwMDAoOH2jYGBgYEh45EUQcs+vBBhYGBgYDi0bwsjk9O5G4zYFD159IbhyaM3WA0QkICI2zn5/GdiYGBgwGaIjJwIg4ycCEEX4HRmU4TR/6YIo/+4+DDAgtMENFC34hzcNjsnn/94bUe2lVgLRgEFAAD0EC/qlvxO7AAAAABJRU5ErkJggg==',
    'textures/item/shotgun.png':
        'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAcUlEQVR4nGNgGAUDDxixCdo5+fwn1gAmSl3AwsDAwNAUYYRi455XEDoiKgqnxqyUKEa4AfgUoRtet+IcirdZEuyU/t979oGBgYGBQUlKgIGBgYHBRewZw71nHxiU7JQIhgVeF2CzEa8ByIoTiLB9mAAA6Cocz7/ZCoUAAAAASUVORK5CYII=',
    'textures/item/sniper.png':
        'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAk0lEQVR4nGNgGAWM6AJ5J/7/Xx0kj1Vx6LqHDJMsGFH0MNHIYQwMklJy//HxYQDDC3ZOPigKu3p6sFoQ6OPGwMDAwMDSFGGEomHPK1SF586dw+tSFryyDAwMK5YtYzi0bwuGS+EG3Hv2Ac5RkhJgcBF7xgATW3DoHk6NWF1Qt+IcIwMDA0OCnRLWAMNqADG2DHMAACnGJ3eBMwxcAAAAAElFTkSuQmCC',
    'textures/item/sniper_palette.png':
        'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAXElEQVR4nGM0sXD4z4AEOJbsR+Yy2JQZovDdHvxA4TMxUAgG3gBGBgYGlDDIK6lDUTCpp4m2Lhh4AxhFRCRQwuDEAhUUBbteZKHwTy2qoa4LBt4AjHRAdxcMvAEAHwIR8U/BIFsAAAAASUVORK5CYII=',
}


def face_element(el):
    name, frm, to, uv = el[:4]
    face = {"uv": uv, "texture": "#0"}
    out = {"name": name, "from": frm, "to": to,
           "faces": {side: dict(face) for side in ("north", "east", "south", "west", "up", "down")}}
    if len(el) > 4:
        out["rotation"] = el[4]
    return out


def write_png(path, width, height, rows):
    """Schreibt ein RGBA-PNG ohne Zusatzpakete. rows = Liste von Zeilen, je Zeile Liste von (r,g,b,a)."""
    raw = b"".join(b"\x00" + bytes(c for px in row for c in px) for row in rows)
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    path.write_bytes(png)


def make_palette():
    grid = [[(0, 0, 0, 255)] * 16 for _ in range(16)]
    for i, (name, rgb) in enumerate(PALETTE_RGB.items()):
        col, row = i % 4, i // 4
        for y in range(row * 4, row * 4 + 4):
            for x in range(col * 4, col * 4 + 4):
                grid[y][x] = rgb + (255,)
    out = ASSETS / "textures" / "item" / "gun_palette.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    write_png(out, 16, 16, grid)


def main():
    for name, elements in MODELS.items():
        data = dict(REST)
        data["elements"] = [face_element(e) for e in elements]
        path = ASSETS / "models" / "item" / (name + ".json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    for rel, b64 in PNGS.items():
        path = ASSETS / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(base64.b64decode(b64))
    make_palette()
    print(f"{len(MODELS)} Modelle und {len(PNGS) + 1} Texturen erzeugt.")


if __name__ == "__main__":
    main()
