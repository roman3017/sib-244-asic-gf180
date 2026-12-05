![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg) ![](../../workflows/test/badge.svg) ![](../../workflows/fpga/badge.svg)

# SiBrain (sib-244-asic-gf180)

- [Read the documentation for project](docs/info.md)

## Checkout

The Verilog in `src/` and the test model in `test/` link into the
submodules `sib-core` and `sib-asic`, so clone with them:

```sh
git clone --recurse-submodules https://github.com/roman3017/sib-244-asic-gf180.git
```

In a clone made without them:

```sh
git submodule update --init
```

## RTL test

It needs Icarus Verilog and the Python modules in `test/requirements.txt`:

```sh
pip install -r test/requirements.txt
cd test
make
python -m cocotb_tools.check_results results.xml
```

Every push runs the RTL test, the GDS build with Tiny Tapeout's precheck
and gate-level test, and the documentation build as GitHub workflows.

## What is Tiny Tapeout?

Tiny Tapeout is an educational project that aims to make it easier and cheaper than ever to get your digital and analog designs manufactured on a real chip.

To learn more and get started, visit https://tinytapeout.com.

## Resources

- [FAQ](https://tinytapeout.com/faq/)
- [Digital design lessons](https://tinytapeout.com/digital_design/)
- [Learn how semiconductors work](https://tinytapeout.com/siliwiz/)
- [Join the community](https://tinytapeout.com/discord)
- [Build your design locally](https://www.tinytapeout.com/guides/local-hardening/)
