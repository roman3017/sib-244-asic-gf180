"""The tile array (sib_array_gf, sib-asic/lut/layout/gf180_244/array.py)
in src/config.json (LibreLane's MACROS), on one tile (1x1, 346.64 x 160.72
um). Tiny Tapeout's Metal4 power straps come in VPWR / VGND pairs every
38.87 um from x = 19.68 um (VGND 3.3 um right of VPWR); the array's column
pitch is two strap pitches and every tile expects a pair 4.0 um from its
left edge, so the array sits at x = 15.68 um, low on the die: the standard
cells take the band above it (where Tiny Tapeout's pins are) and the strip
right of it. The array's abstract leaves Metal4 free so that the PDN draws
its straps across it; for the routing, Metal4 over the array is blocked but
for the pin strips along its top and bottom edges.

    python3 macro/place.py      rewrites src/config.json's macro entries
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
PDN_X0 = 19.68
TILE_STRAP = 4.0                  # the first VPWR strap over a tile, from its left edge (tile.py STRAPS)
lef = open(os.path.join(HERE, "sib_array_gf.lef")).read()
w, h = (float(v) for v in re.search(r"SIZE ([\d.]+) BY ([\d.]+)", lef).groups())
X = round(PDN_X0 - TILE_STRAP, 2)
Y = 3.92                          # one row clear of the die's bottom edge
VHALO = 2.5                       # above the array: a channel for its top-edge pins
inst = {"u_sib.u_grid.sarr.u.u_arr": {"location": [X, Y], "orientation": "N"}}
cfg_path = os.path.join(HERE, "../src/config.json")
text = open(cfg_path).read()
text = re.sub(r',\n\n  "//": "SiBrain macros.*', "\n}", text, flags=re.S)   # this script's previous block
# its timing model at each corner, once it is in macro/ (sib-asic/lut/layout/
# gf180_244: build.sh's lib stage); without it the array is a black box to STA
corners = ("tt_025C_3v30", "ss_125C_3v00", "ff_n40C_3v60")
libs = {f"*_{c}": [f"dir::../macro/sib_array_gf__{c}.lib"] for c in corners
        if os.path.exists(os.path.join(HERE, f"sib_array_gf__{c}.lib"))}
macro = {"gds": ["dir::../macro/sib_array_gf.gds"], "lef": ["dir::../macro/sib_array_gf.lef"], "instances": inst}
if libs:
    macro["lib"] = libs
block = {"MACROS": {"sib_array_gf": macro},
         "PDN_MACRO_CONNECTIONS": ["u_sib\\.u_grid\\.sarr\\.u\\.u_arr VPWR VGND VDD VSS"],
         # above the array, a cell-free channel for its top edge's pins
         "FP_MACRO_HORIZONTAL_HALO": 1.5, "FP_MACRO_VERTICAL_HALO": VHALO,
         "PDN_HORIZONTAL_HALO": 1.5, "PDN_VERTICAL_HALO": 1.5,   # the grid's vias down to the array's pads
         "PDN_CFG": "dir::pdn_cfg.tcl",
         # and Metal2-Metal3 over all of it: its abstract leaves Metal3 gaps
         # for the PDN's vias, which the router would thread through
         "ROUTING_OBSTRUCTIONS": [["Metal4", X, round(Y + 0.56, 2), round(X + w, 2), round(Y + h - 0.56, 2)]]
                                 + [[m, X, Y, round(X + w, 2), round(Y + h, 2)] for m in ("Metal2", "Metal3")],
         # the strip left of the array: no rows (narrower than a flop, and
         # their rails would reach no strap, so the PDN would add a stripe pair)
         # and the strip right of it: rows only in its lower half, as all its
         # nets leave through its top (rows are cut across the whole strip:
         # rows cut short would reach no strap and get a stripe pair of their own)
         "FP_OBSTRUCTIONS": [[0, 0, X, round(Y + h + VHALO, 2)],
                             [round(X + w, 2), round(Y + h / 2, 2), 346.64, round(Y + h + VHALO + 4, 2)]],
         "PL_TARGET_DENSITY_PCT": 80}          # the control logic at 80%
body = json.dumps(block, indent=2)[1:-1].rstrip()
i = text.rstrip().rindex("}")
text = text[:i].rstrip() + ',\n\n  "//": "SiBrain macros: the tile array (macro/place.py writes this block)",' + body + "\n}\n"
open(cfg_path, "w").write(text)
json.loads(text)
print(f"sib_array_gf {w:.2f} x {h:.2f} um at ({X}, {Y}): right of it {346.64 - X - w:.2f} um, above it "
      f"{160.72 - Y - h:.2f} um; timing model: {'yes' if libs else 'none (black box)'}")
