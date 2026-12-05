# SPDX-License-Identifier: Apache-2.0
"""The grid over its UART, against sib_model: a table load, then inputs
and their replies. The same tests run on the RTL and on the gate-level netlist."""

import os
import random
import re
import sys
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, RisingEdge

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sib_model

CLK_HZ = 25_000_000          # project.v's defaults
BAUD = 1_000_000
BIT = CLK_HZ // BAUD
PARAMS = Path(__file__).resolve().parent / "../src/sib_params.vh"
IMAGES = int(os.getenv("IMAGES", "2"))
CONFIGS = Path(__file__).resolve().parent / "../sib-train/configs"


def applications():
    params = PARAMS.read_text()
    found = []
    for d in sorted(CONFIGS.iterdir()) if CONFIGS.is_dir() else []:
        p = d / "sib_params.vh"
        if (d / "sib.mem").is_file() and any(d.glob("*_test.mem")) and p.is_file() and p.read_text() == params:
            found.append(d.name)
    return ["random"] + [cocotb.Param(name, name) for name in found]


async def start(dut):
    cocotb.start_soon(Clock(dut.clk, 1e9 / CLK_HZ, unit="ns").start())
    dut.ena.value = 1
    dut.ui_in.value = 0b1000         # ui_in[3]: the receive line idles high
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 10)


def tx(dut):
    return int(dut.uo_out.value) >> 4 & 1


async def level(dut, v, bits):
    dut.ui_in.value = v << 3
    await ClockCycles(dut.clk, bits * BIT)


async def send_byte(dut, b):
    for v in [0] + [b >> i & 1 for i in range(8)] + [1]:
        await level(dut, v, 1)


async def recv_byte(dut):
    while tx(dut):
        await RisingEdge(dut.clk)
    await ClockCycles(dut.clk, BIT + BIT // 2)
    b = 0
    for i in range(8):
        b |= tx(dut) << i
        await ClockCycles(dut.clk, BIT)
    return b


@cocotb.test()
async def test_idle(dut):
    """After reset the UART send line idles high."""
    await start(dut)
    for _ in range(50):
        await ClockCycles(dut.clk, BIT)
        assert tx(dut) == 1


@cocotb.test()
@cocotb.parametrize(app=applications())
async def test_tables_and_inputs(dut, app):
    """Load tables over the UART, send inputs, and compare every reply with
    sib_model."""
    p = sib_model.read_params(PARAMS)
    k = p["NBR"] * p["M"]
    n_lut = p["N0"] * p["N1"] * p["N2"] * p["NUV"] * p["M"]
    cells = p["N1"] * p["N2"] * p["NUV"]
    rng = random.Random(1)
    if app == "random":
        tables = [rng.getrandbits(1 << k) for _ in range(n_lut)]
        inputs = [rng.getrandbits(cells * p["PIXEL_BITS"]) for _ in range(IMAGES)]
    else:
        tables = [int(w, 16) for w in (CONFIGS / app / "sib.mem").read_text().split()]
        assert len(tables) == n_lut, f"{app}: {len(tables)} tables, the grid has {n_lut}"
        test_mem, = (CONFIGS / app).glob("*_test.mem")
        inputs = [int(w, 16) for w in test_mem.read_text().split()][:IMAGES]

    await start(dut)
    # A break, then idle, starts a load; an "asic" table is 2^K bits deep.
    await level(dut, 0, 30)
    await level(dut, 1, 30)
    # the load format of project.v's grid: byte rows ("gf16"), or shifted
    # in ("asic")
    fixed = re.search(r'FIXED\("(\w+)"\)', open(os.path.join(os.path.dirname(__file__), "../src/project.v")).read())
    if fixed and fixed.group(1) in ("gf16", "gfarr", "skyarr"):
        stream = sib_model.row_stream(tables, 1 << k)
    else:
        stream = sib_model.weight_stream(tables, 1 << k)
    dut._log.info(f"Loading {n_lut} tables of {1 << k} bits: {len(stream)} bytes")
    for b in stream:
        await send_byte(dut, b)
    await level(dut, 1, 2)

    for n, img in enumerate(inputs):
        for b in img.to_bytes(cells * p["PIXEL_BITS"] // 8, "big"):
            await send_byte(dut, b)
        reply = bytearray()
        for _ in range(cells * p["M"] // 8):
            reply.append(await recv_byte(dut))
        expected = sib_model.run(p, tables, img, p["TIME_STEPS"])
        assert int.from_bytes(reply, "big") == expected, f"input {n}: reply differs from sib_model"
        dut._log.info(f"input {n}: reply matches sib_model")
