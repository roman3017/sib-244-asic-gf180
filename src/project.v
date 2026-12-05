/*
 * SPDX-License-Identifier: Apache-2.0
 *
 * The SiBrain 2x4x4 grid with writable 8-bit tables: tables and inputs
 * arrive over a UART, replies leave over it, as on the FPGA builds.
 */

`timescale 1ns / 1ps
`default_nettype none

module tt_um_roman3017_sibrain #(
    parameter CLK_HZ = 25_000_000,  // info.yaml clock_hz, src/config.json CLOCK_PERIOD
    parameter BAUD = 1_000_000
) (
    input  wire [7:0] ui_in,    // ui_in[3]: UART receive
    output wire [7:0] uo_out,   // uo_out[4]: UART send, uo_out[0]: clk, uo_out[1]: ui_in[3], uo_out[2]: rst_n
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);

  wire uart_tx;

  sib_top #(.CLK_HZ(CLK_HZ), .BAUD(BAUD), .FIXED("skyarr")) u_sib (
      .clk(clk), .locked(rst_n), .uart_rx(ui_in[3]), .uart_tx(uart_tx)
  );

  assign uo_out  = {3'b000, uart_tx, 1'b0, rst_n, ui_in[3], clk};
  assign uio_out = 8'h00;
  assign uio_oe  = 8'h00;

  wire _unused = &{ena, ui_in[7:4], ui_in[2:0], uio_in, 1'b0};

endmodule

`default_nettype wire
