## How it works

The project is a SiBrain grid: 2 layers of 4 x 4 cells, 32 LUT8 neurons,
each the bit its 8-bit table holds at a 3-bit address. In the input layer
the address is the cell's 3-bit input pixel; in the output layer it is the
state of the input-layer cell at the same place and of its two +1
neighbours, the grid wrapping around in each direction.

The grid is a hardened macro of 16 identical custom tiles on a 4 x 4 array
(gf180mcu, 310.50 x 85.68 um, `macro/`): a tile is one position (x1, x2) with
both layers' tables (two LUT8s in one bit array), its pixel and its state
flop, 274 transistors. The tiles are placed by projecting the torus onto
the plane, so every wire between tiles is a pre-designed straight segment
on a fixed track. The UART, the table and pixel writes and the run control
are standard cells in the band above the array. The output is read out
over the tiles' scan chain.

The UART runs at 1 Mbaud with the 25 MHz clock (8N1, receive on ui[3], send
on uo[4]):

1. A break (the receive line low for at least 20 bit times), then the line
   high for at least 20 bit times, starts a table load: 32 bytes, the 32
   tables in order (`sib_host.py --rows`).
2. Each input is 6 bytes: 16 cells of 3 bits, cell 0 in the most
   significant bits of the first byte. The grid runs 7 time steps from reset
   with it and replies with the output layer: 2 bytes, cell 0 in the most
   significant bit.

## Pins

| Pin | Direction | Signal | Use |
|---|---|---|---|
| clk | in | clock, 25 MHz | required |
| rst_n | in | reset, active low | required |
| ui[3] | in | UART receive (1 Mbaud, 8N1) | required |
| uo[4] | out | UART send (1 Mbaud, 8N1) | required |
| uo[0] | out | the clock, straight from clk | optional, debug |
| uo[1] | out | the UART receive line, straight from ui[3] | optional, debug |
| uo[2] | out | the reset, straight from rst_n | optional, debug |

The three debug outputs have no logic behind them: they show that the
clock, the reset and the UART line reach the design and that its outputs
work. Leave them unconnected if not needed. All other pins (ena,
ui[0]–ui[2], ui[4]–ui[7], uo[3], uo[5]–uo[7], uio[0]–uio[7]) are unused, and the
uio pins are always inputs.

## How to test

With a 25 MHz clock, hold rst_n low, then high. Connect a UART at 1 Mbaud:
its TX to ui[3], its RX to uo[4]. In the project folder, make the tables and
test inputs of the trained grid (from the stored weights, without training)
and run the host:

    make
    python3 sib-core/sib_hw.py sib-train/configs/244-mnist2 mem --out .
    (cd sib-train && SIB_OUT=$PWD/.. python3 sib_export.py configs/244-mnist2)
    python3 sib-fpga/sib_host.py --port /dev/ttyUSB0 --baud 1000000 --params src/sib_params.vh \
        --config sib-train/configs/244-mnist2 --load sib.mem --rows

The cocotb test in `test/` loads tables over the UART, sends inputs and
checks every reply against a Python model of the grid, on the RTL and on
the gate-level netlist: random tables and inputs, then the tables and test
inputs of each trained configuration of this grid in `sib-train/configs`.

## External hardware

A USB-UART adapter that runs at 1 Mbaud.
