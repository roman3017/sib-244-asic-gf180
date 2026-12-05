## How it works

SiBrain is a neural network of neurons, each implemented as a single LUT,
organized as a multi-sheet torus. One of the sheets is the input and one of
the sheets produces the output. This ASIC implements 2 sheets of a 4x4
torus, 32 neurons (LUTs), each LUT with 3 inputs and 8 configurable bits.
The LUTs are configurable, and we have trained weights for a small language
model and for parity MNIST (84.1% correct).

The grid is a hardened macro of 16 identical custom tiles on a 4 x 4 array
(gf180mcu, 310.50 x 85.68 um): a tile is one position of the torus with
both sheets' LUTs (in one bit array), its input and its state flop, 274
transistors. The tiles are placed by projecting the torus onto the plane,
so every wire between tiles is a pre-designed straight segment on a fixed
track. The UART, the table and input writes and the run control are
standard cells in the band above the array and the strip to its right.
The output is read out over the tiles' scan chain.

The UART runs at 1 Mbaud with the 25 MHz clock (8N1, receive on ui[3], send
on uo[4]):

1. A break (the receive line low for at least 20 bit times), then the line
   high for at least 20 bit times, starts a table load: the 32 tables, one
   byte per LUT.
2. Each input is 6 bytes: 3 bits for each of the 16 input-sheet neurons,
   neuron 0 in the most significant bits of the first byte. The grid runs
   7 time steps from reset with it and replies with the output sheet: 2
   bytes, neuron 0 in the most significant bit.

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
its TX to ui[3], its RX to uo[4]. Load the tables (a break, then the 32
table bytes), then send 6-byte inputs and read the 2-byte replies.

The cocotb test in `test/` loads random tables over the UART, sends random
inputs and checks every reply against a Python model of the grid, on the
RTL and on the gate-level netlist.

## External hardware

A USB-UART adapter that runs at 1 Mbaud.
