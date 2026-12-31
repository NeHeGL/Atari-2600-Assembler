# NeHe Atari 2600 Assembler

**Runs on Windows, Linux and macOS.** The release download is for Windows; on Linux and macOS, build from source with `build_linux.sh` or `build_mac.sh`. macOS is untested.

## Easy setup (from the source code)

Download the source (**Code**, then **Download ZIP**) and unzip it. Then:

- **Windows:** double-click `setup.bat`.
- **Linux and macOS:** run `sh setup.sh`.

A small window offers **Open in a terminal**, **Build single program**, **Add shortcuts** and **Install / repair**. It installs what is needed, and asks before installing Python or other tools.

My attempt at a complete 6502 assembler for Atari 2600 ROMs. Designed to reassemble output from the NeHe Atari 2600 Smart Disassembler, but fully capable of assembling any standard 6502/6507 source file.

Created by Jeff Molofee (aka NeHe) 2026

---

<p align="center"><img src="app_image.jpg" width="500" alt="Example assembler output"></p>

---

## What's New

### v2.0.0

- **Added:** build scripts for Linux (`build_linux.sh`) and macOS (`build_mac.sh`). Windows is tested most; macOS is untested. The download is for Windows.
- The Windows build script is now `build_windows.bat` (was `build.bat`).
- No changes to the program itself on Windows.

## A Personal Note

This was a fun side project — something I'd always wanted to try building from scratch. Writing your own assembler is a great way to really appreciate how much thought went into the tools we take for granted every day.

If you need a production-ready 6502 assembler, you'll be much better served by one of the established tools — [DASM](https://dasm-assembler.github.io/) is the industry standard for Atari 2600 development, [ca65](https://cc65.github.io/doc/ca65.html) (part of the cc65 suite) is incredibly powerful, and [64tass](https://tass64.sourceforge.net/) is another excellent option. All of them are far more capable than this.

The real motivation was simple: I built the [NeHe Atari 2600 Smart Disassembler](https://github.com/nehe) to crack open classic ROMs, and I needed a matching assembler to put them back together. The whole point was the round-trip — disassemble, study, tweak, reassemble — just for the fun of it. *Frogs and Flies* was my main test target.

It does exactly what I needed for that, and maybe it'll be useful to someone else in a similar situation.

## Features

- **Full 6502/6507 instruction set** - All official opcodes plus undocumented/illegal opcodes
- **Multiple addressing modes** - Immediate, zeropage, absolute, indexed, indirect, relative
- **Two-pass assembly** - First pass builds symbol table, second pass generates code
- **Label support** - Automatic label resolution for jumps, branches, and data references
- **Symbol definitions** - Support for hardware register definitions (e.g., `VSYNC = $0000`)
- **Assembler directives** - `ORG`, `.byte`, `.word`
- **Smart mode detection** - Automatically chooses zeropage vs absolute addressing
- **Bank switching support** - Handles F8 (8K), F6 (16K), F4 (32K), FA (12K), FE, and 3F schemes
- **Error reporting** - Clear error messages with line numbers

## Quick Start

### Standalone Executable

The easiest way to use the assembler is the prebuilt Windows executable (no Python required):

```
NeHe-Atari2600-Assembler.exe input.asm output.bin
```

Download the latest release from the [Releases](../../releases) page.

### Using Python

```bash
python assembler.py input.asm output.bin
```

### Example

```bash
# Assemble a source file
NeHe-Atari2600-Assembler.exe my_game.asm output.bin

# Or with Python
python assembler.py my_game.asm output.bin
```

If no output file is specified, the assembler generates one with a `.bin` extension.

## Command-Line Usage

```
assembler.py <input.asm> [output.bin]
```

| Argument | Description |
|----------|-------------|
| `input.asm` | Path to the assembly source file (required) |
| `output.bin` | Path to the output binary file (optional, defaults to `<input>.bin`) |

## Supported Syntax

### Instructions

Standard 6502 assembly syntax:

```asm
LDA #$00        ; Load accumulator with immediate value
STA $80         ; Store to zeropage address
JMP $F000       ; Jump to absolute address
BNE MainLoop    ; Branch to label
```

### Labels

Labels are defined with a colon suffix:

```asm
MainLoop:
    LDA $80
    BNE MainLoop
```

### Symbol Definitions

Constants and hardware register aliases:

```asm
VSYNC  = $0000
VBLANK = $0001
SCORE  = $80
```

### Directives

| Directive | Description | Example |
|-----------|-------------|---------|
| `ORG` | Set the origin address | `ORG $F000` |
| `.byte` | Emit one or more bytes | `.byte $FF,$00,$AA` |
| `.word` | Emit one or more 16-bit words (little-endian) | `.word $F000,$F100` |

### Comments

```asm
LDA #$00    ; inline comment
; full-line comment
```

## Addressing Modes

| Mode | Syntax | Example |
|------|--------|---------|
| Implied | (none) | `RTS` |
| Accumulator | (none) | `ASL` |
| Immediate | `#$XX` | `LDA #$00` |
| Zeropage | `$XX` or `<symbol` | `STA $80` |
| Zeropage,X | `$XX,X` | `LDA $80,X` |
| Zeropage,Y | `$XX,Y` | `LDX $80,Y` |
| Absolute | `$XXXX` | `JMP $F000` |
| Absolute,X | `$XXXX,X` | `STA $F000,X` |
| Absolute,Y | `$XXXX,Y` | `LDA $F000,Y` |
| Indirect | `($XXXX)` | `JMP ($FFFC)` |
| Indirect,X | `($XX,X)` | `LDA ($80,X)` |
| Indirect,Y | `($XX),Y` | `STA ($80),Y` |
| Relative | `Label` | `BNE Loop` |

> **Tip:** Prefix an operand with `<` to force zeropage mode (e.g., `<WSYNC`). The assembler automatically selects zeropage vs absolute based on the operand value, but the `<` prefix overrides this.

## Bank Switching

The assembler automatically detects the bank switching scheme from comments written by the NeHe Disassembler in the source file header:

| Scheme | ROM Size | Banks |
|--------|----------|-------|
| F8 | 8K | 2 × 4K |
| F6 | 16K | 4 × 4K |
| F4 | 32K | 8 × 4K |
| FA | 12K | 3 × 4K (CBS) |
| FE | 8K | 2 × 4K (Activision) |
| 3F | Variable | Tigervision |

No configuration is needed — the correct ROM size is determined automatically.

## Project Structure

```
NeHe - Atari 2600 Assembler/
├── assembler.py              # Main assembler - two-pass assembly engine
├── parser.py                 # Line parser, operand parser, expression evaluator
├── opcodes.py                # Complete 6502/6507 opcode table
├── atari2600_symbols.py      # Atari 2600 hardware register symbols (TIA, RIOT)
├── README.md                 # This file
└── assembly code/            # Place your .asm source files here
```

## How It Works

### Pass 1 — Symbol Collection

- Scans through source code top to bottom
- Records all label addresses as the program counter advances
- Processes `ORG` directives to set the program counter
- Calculates instruction sizes so the PC is accurate for every label

### Pass 2 — Code Generation

- Walks through the source again with the complete symbol table
- Resolves all label and symbol references to numeric values
- Calculates branch offsets (cross-bank branches handled automatically)
- Writes the binary output, padding to the correct ROM size

### Error Handling

```
Error on line 42: Undefined symbol: UnknownLabel
  Line: BNE UnknownLabel
```

Common errors detected:
- Undefined symbols / labels
- Invalid hexadecimal values
- Unknown instructions or addressing modes
- Branch offsets out of range (±127 bytes)

## Compatibility

This assembler is designed to round-trip with the **NeHe Atari 2600 Smart Disassembler**:

- Understands the `< prefix` zeropage notation the disassembler emits
- Reads `ORG` and bank switching comments from the disassembler header
- Handles all hardware register names (`VSYNC`, `WSYNC`, `SWCHA`, etc.)
- Supports the auto-generated label formats (`Branch_XXXX`, `Subroutine_XXXX`, `Jump_XXXX`)

## Building from source

Run **`build_windows.bat`** (double-click it, or run it from a command prompt in this folder). It needs Python 3.11 or newer on the PATH; it sets up a local `.venv`, installs the requirements and PyInstaller, and builds `dist\NeHe-Atari2600-Assembler.exe`.

Releases are made the same way: the GitHub **Release** workflow (`.github/workflows/release.yml`, run from the Actions tab with a version such as `v1.2.3`) runs `build_windows.bat`, then publishes `NeHe-Atari2600-Assembler-vX.Y.Z-windows-x64.zip` holding the program, `README.md`, `LICENSE` and `app_image.jpg`.

## Requirements

- Python 3.8 or higher
- No external dependencies

## Building on Linux and macOS

```bash
sh build_linux.sh   # Linux
sh build_mac.sh     # macOS
```

On Ubuntu, Debian and Mint the Linux scripts install the system packages they need (`sudo` asks for your password).

Needs Python 3.11+ with venv (Debian/Ubuntu: `sudo apt install python3-venv`). The program is written to `dist/`. Windows, Linux and macOS build files are included, but only Windows has been tested thoroughly. The release download is for Windows. On a Mac, get Python from Homebrew (`brew install python@3.12`).

## License

Licensed under the **GNU General Public License v3.0** (GPL-3.0). Free to use and change; if you share a modified version, you must share its source under the same license. See [LICENSE](LICENSE).

© 2026 Jeff Molofee

## Support

If you find this project useful, you can support my work on [Ko-fi](https://ko-fi.com/nehegl).

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/nehegl)
