# Test

A [cocotb](https://docs.cocotb.org/en/stable/) test of `tt_um_roman3017_sibrain`
(`test.py`): it checks that the UART send line idles high after reset, then
loads random tables over the UART, sends random inputs and compares every
reply with the Python model of the grid, `sib_model.py` (from the `sib-asic`
submodule).

## How to run

The RTL simulation (Icarus Verilog):

```sh
make -B
```

The gate-level simulation needs the hardened netlist in
`gate_level_netlist.v`, which the GDS workflow copies in, and `PDK_ROOT` set
to the folder that holds `gf180mcuD`:

```sh
make -B GATES=yes
```

## How to view the waveform file

Using GTKWave

```sh
gtkwave tb.fst tb.gtkw
```

Using Surfer

```sh
surfer tb.fst
```
