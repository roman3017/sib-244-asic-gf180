// The gf180mcu tile array (macro/sib_array_gf.*) as synthesis sees it: a
// black box. Simulation uses its netlist, sib_array_gf.v, of the tile's
// model, sib_tile_gf.v. Each of the four columns has its own bus pins:
// CK[c], ..., RSB0[2c + j], D[4c + i], ..., and every tile its own select
// TSB[4c + row].
(* blackbox *)
module sib_array_gf (
`ifdef USE_POWER_PINS
    inout wire VDD,
    inout wire VSS,
`endif
    input wire [3:0] CK,
    input wire [3:0] RST,
    input wire [3:0] SE,
    input wire [3:0] PSB,
    input wire [7:0] RSB0,
    input wire [7:0] RSB1,
    input wire [15:0] D,
    input wire [15:0] DB,
    input wire [15:0] TSB,
    input wire SCI, output wire SCO
);
endmodule
