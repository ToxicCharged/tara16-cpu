# TARA16 Computer in Logisim

A working 16-bit computer built in Logisim-evolution, implementing the [TARA16 ISA](https://cse.iitm.ac.in/~ayon/courses/CS2300/taracpu/). We made it for CS2300 (Foundations of Computer System Design) at IIT Madras.

Everything is built from scratch, starting at logic gates: adders, shifters and comparators, then the ALU, register file and memory, then the decoder and datapath, and finally a microcoded control unit that drives all the control signals.

All instructions are implemented except `MUL` (we were told to skip it). Opcode 12 and opcodes 27-31 are undefined and just act like a NOP.

Built by Shaurya Rathi and Shreyas Sangarshan S.

## What's in here

| File | What it is |
|---|---|
| `TARA16.circ` | The whole computer. Open this in Logisim-evolution (v4.1.0). The top-level circuit is `main`. |
| `G01_microcode_gen.py` | Generates the control ROM image, and runs a few consistency checks on it. |
| `G01_control_rom.hex` | A pre-generated ROM image, in case you don't want to run the script. |
| `csv_to_hex.py` | Converts a TARA memory dump (CSV) into a RAM image for our circuit. |
| `docs/G01_TARA16_documentation.pdf` | The full design report, with every sub-circuit explained and tested. |

## Running a program

You'll need [Logisim-evolution](https://github.com/logisim-evolution/logisim-evolution) and Python 3.

1. **Get your program as a memory dump.** Write TARA assembly (or C) and assemble it using the [TARA web compiler](https://cse.iitm.ac.in/~ayon/courses/CS2300/taracpu/compiler/web/). Then load it in [TARA Studio](https://cse.iitm.ac.in/~ayon/courses/CS2300/taracpu/), run it, and export the memory as a CSV. Each row looks like `0x0004,19,25` (address, hex, decimal).

2. **Convert it to a RAM image.**
   ```
   python3 csv_to_hex.py my_program.csv
   ```
   This writes `my_program_RAM.hex`. You can pick the name with `-o`, and pad it to a size with `--size`. Any address missing from the CSV is filled with `00`.

3. **Make the control ROM image** (skip this if you're happy with the included one).
   ```
   python3 G01_microcode_gen.py
   ```
   This writes `G01_control_rom.hex` and a log of the checks it ran.

4. **Load both into the circuit.** In `TARA16.circ`:
   - Open the `ram_word` circuit, right-click the RAM, and choose *Load Image*. Pick your `_RAM.hex` file.
   - Open the `control` circuit, right-click the ROM, and choose *Load Image*. Pick `G01_control_rom.hex`.

5. **Run it.** Go back to `main`, pulse `RST` once, then turn on clock ticks (or step `CLK` by hand). The program starts at address `0x0000`. When it hits `HLT` the machine stops, and you can read the results off the `DBG_R0` to `DBG_R7` outputs.

## Things worth knowing

- Memory is byte-addressed and big-endian. The RAM is 8 bits wide with a 16-bit address, and the RAM image is just the bytes in address order.
- The control ROM is 1024 words of 21 bits. It is addressed by `Z`, `N`, the 5-bit opcode and a 3-bit T-state.
- Every instruction runs through a 3-step fetch (T0-T2), then 1-5 more steps depending on the instruction. `STB` and `POP` are the longest.
- `DBG_T_STATE` shows the current T-state, which is handy for stepping through an instruction.

## Testing

We ran six programs on both TARA Studio and our circuit and compared the final registers and memory: register addition, memory subtraction, parity (with `CALL`/`RET`), multiplication by repeated addition (with `PUSH`/`POP`), array sum, and array max. They all matched. The screenshots are in the report.
