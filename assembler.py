"""
6502 Assembler for Atari 2600
Assembles the output from the NeHe smart disassembler back into binary
Supports bank switching for 8K+ ROMs (F8, F6, F4, E0, FE, 3F schemes)
Created by Jeff Molofee (aka NeHe) 2026
"""

import sys
import os
from opcodes import OPCODE_TABLE
from parser import parse_line, parse_operand, parse_directive, parse_value, ParseError
from atari2600_symbols import get_builtin_symbols

class AssemblerError(Exception):
    """Exception raised for assembly errors"""
    pass

class Assembler:
    def __init__(self):
        self.symbols = get_builtin_symbols()  # Start with built-in Atari 2600 symbols
        self.output = bytearray()
        self.org = 0xF000  # Default origin for Atari 2600
        self.pc = 0xF000  # Program counter
        self.pass_num = 1
        self.instructions = []  # Store parsed instructions for second pass
        self.bank_scheme = None  # Bank switching scheme (F8, F6, F4, etc.)
        self.target_rom_size = 4096  # Default 4K ROM
        self.banks = {}  # Store code for each bank
        self.current_bank = 0
        self.total_cycles = 0  # Track total cycles
        self.errors = []  # Collect all errors for better reporting
        self.source_lines = []  # Store source for better error messages
        self.show_cycles = True  # Show cycle counts during assembly
        self.macros = {}  # Store macro definitions
        self.include_paths = ['.']  # Paths to search for include files
        self.included_files = set()  # Track included files to prevent duplicates
        self.listing = []  # Store listing file lines
        self.generate_listing = True  # Generate .lst file
        
    def assemble_file(self, input_path, output_path):
        """Assemble a file in two passes"""
        print(f"Assembling: {input_path}")
        
        # Read source file
        with open(input_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        self.source_lines = lines  # Store for better error messages
        
        # Detect bank switching from comments
        self.detect_bank_switching(lines)
        
        # Pass 1: Build symbol table
        print("Pass 1: Building symbol table...")
        self.pass_num = 1
        self.pass1(lines)
        
        print(f"  Found {len(self.symbols)} symbols")
        
        # Pass 2: Generate code
        print("Pass 2: Generating code...")
        self.pass_num = 2
        self.total_cycles = 0
        self.pass2(lines)
        
        # Pad to target ROM size
        if len(self.output) < self.target_rom_size:
            padding_needed = self.target_rom_size - len(self.output)
            self.output.extend([0xFF] * padding_needed)
            print(f"Padded with {padding_needed} bytes to reach {self.target_rom_size} bytes")
        elif len(self.output) > self.target_rom_size:
            print(f"Warning: Output size ({len(self.output)} bytes) exceeds target ROM size ({self.target_rom_size} bytes)")
        
        # Write output
        with open(output_path, 'wb') as f:
            f.write(self.output)
        
        print(f"\nAssembly complete: {len(self.output)} bytes written to {output_path}")
        if self.bank_scheme:
            print(f"Bank switching: {self.bank_scheme}")
        print(f"Origin: ${self.org:04X}")
        if self.show_cycles and self.total_cycles > 0:
            print(f"Total cycles: {self.total_cycles}")
    
    def detect_bank_switching(self, lines):
        """Detect bank switching scheme from comments in source file"""
        # Also scan for ROM size comment to help resolve Unknown scheme
        rom_size_from_header = None
        bank_count_from_header = None
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('; Size:'):
                try:
                    rom_size_from_header = int(stripped.split('; Size:')[1].split()[0])
                except (ValueError, IndexError):
                    pass
            elif stripped.startswith(';   Banks:'):
                try:
                    bank_count_from_header = int(stripped.split(';   Banks:')[1].strip())
                except (ValueError, IndexError):
                    pass

        for line in lines:
            # Look for bank switching comment from disassembler.
            # Supports two formats:
            #   Old: "; BANK SWITCHING DETECTED: F8"
            #   New: "; Bank Switching: F8 (8K, 2x4K banks)"
            stripped = line.strip()
            is_bank_line = ('BANK SWITCHING DETECTED' in stripped or
                            'Bank Switching:' in stripped)
            if is_bank_line:
                # Extract scheme name (F8, F6, F4, etc.)
                if 'F8' in line:
                    self.bank_scheme = 'F8'
                    self.target_rom_size = 8192
                    print("Detected F8 bank switching (8K, 2 banks)")
                elif 'F6' in line:
                    self.bank_scheme = 'F6'
                    self.target_rom_size = 16384
                    print("Detected F6 bank switching (16K, 4 banks)")
                elif 'F4' in line:
                    self.bank_scheme = 'F4'
                    self.target_rom_size = 32768
                    print("Detected F4 bank switching (32K, 8 banks)")
                elif 'E0' in line:
                    self.bank_scheme = 'E0'
                    self.target_rom_size = 8192
                    print("Detected E0 bank switching (8K, Parker Brothers)")
                elif 'FE' in line:
                    self.bank_scheme = 'FE'
                    self.target_rom_size = 8192
                    print("Detected FE bank switching (8K, Activision)")
                elif 'FA' in line:
                    self.bank_scheme = 'FA'
                    self.target_rom_size = 12288
                    print("Detected FA bank switching (12K, CBS)")
                elif '3F' in line:
                    self.bank_scheme = '3F'
                    # 3F is variable size, will be determined by actual code size
                    print("Detected 3F bank switching (Tigervision)")
                elif '2K' in line:
                    # 2K ROM – no bank switching, but only 2048 bytes
                    self.bank_scheme = None
                    self.target_rom_size = 2048
                    print("Detected 2K ROM (no banking)")
                elif 'Unknown' in line:
                    # Unknown scheme – derive from ROM size and bank count in header
                    if rom_size_from_header:
                        self.target_rom_size = rom_size_from_header
                    if bank_count_from_header:
                        bk = bank_count_from_header
                        sz = rom_size_from_header or 0
                        if sz == 12288 or bk == 3:
                            self.bank_scheme = 'FA'
                            self.target_rom_size = 12288
                            print("Detected FA bank switching (12K, CBS) from Unknown header")
                        elif sz == 8192 or bk == 2:
                            self.bank_scheme = 'F8'
                            self.target_rom_size = 8192
                            print("Detected F8 bank switching (8K) from Unknown header")
                        elif sz == 16384 or bk == 4:
                            self.bank_scheme = 'F6'
                            self.target_rom_size = 16384
                            print("Detected F6 bank switching (16K) from Unknown header")
                        else:
                            self.bank_scheme = 'F8'  # default guess
                            self.target_rom_size = rom_size_from_header or 8192
                            print(f"Unknown bank scheme: using {self.target_rom_size} bytes")
                break
        
    def pass1(self, lines):
        """First pass: collect labels and calculate addresses"""
        self.pc = self.org
        self._current_bank_num = 0  # Reset bank counter for pass1
        
        for line_num, line in enumerate(lines, 1):
            try:
                # Detect "; BANK N" comment lines (mirrors pass2 logic)
                stripped_line = line.strip()
                if stripped_line.startswith('; BANK ') and self.bank_scheme:
                    try:
                        self._current_bank_num = int(stripped_line.split('; BANK ')[1].split()[0])
                    except (ValueError, IndexError):
                        pass

                # Check for symbol definition first (before parsing)
                if '=' in line and not line.strip().startswith(';'):
                    code_part = line.split(';')[0].strip()
                    if '=' in code_part and ':' not in code_part:
                        # This is a symbol definition
                        parts = code_part.split('=', 1)
                        if len(parts) == 2:
                            symbol_name = parts[0].strip()
                            value = parse_value(parts[1].strip(), self.symbols)
                            self.symbols[symbol_name] = value
                            continue
                
                parsed = parse_line(line, line_num)
                if parsed is None:
                    continue
                
                label, mnemonic, operand, comment = parsed
                
                # Store label at current PC
                if label:
                    self.symbols[label] = self.pc
                
                if not mnemonic:
                    continue
                
                # Check for directives
                directive = parse_directive(mnemonic, operand)
                if directive:
                    dir_type, dir_value = directive
                    if dir_type == 'ORG':
                        self.pc = dir_value
                        self.org = dir_value
                    elif dir_type == 'BYTE':
                        self.pc += len(dir_value)
                    elif dir_type == 'WORD':
                        self.pc += len(dir_value) * 2
                    continue
                
                # Regular instruction - determine size
                mode, value = parse_operand(operand, mnemonic)
                
                # Look up opcode - use mode as specified, only find alternative if not found
                key = (mnemonic, mode)
                if key not in OPCODE_TABLE:
                    # Resolve symbol to get actual value for mode selection
                    resolved_value = value
                    if isinstance(value, str) and value in self.symbols:
                        resolved_value = self.symbols[value]
                    # Try to find alternative mode
                    key = self.find_alternative_mode(mnemonic, mode, resolved_value)
                    if key is None:
                        raise AssemblerError(f"Unknown instruction: {mnemonic} {mode}")
                
                opcode, size = OPCODE_TABLE[key]
                self.pc += size
                
            except Exception as e:
                print(f"Error on line {line_num}: {e}")
                print(f"  Line: {line.strip()}")
                raise
    
    def pass2(self, lines):
        """Second pass: generate machine code"""
        self.pc = self.org
        self.output = bytearray()
        # For banked ROMs each bank's ORG must map to bank_num * bank_size in the
        # output buffer, not relative to the first ORG seen.  We track this with a
        # "current bank" counter that is bumped when we see "; BANK N" comments in
        # the source (written by the disassembler).
        self._current_bank_num = 0
        self._bank_org_seen = False  # has any ORG been seen yet?
        
        for line_num, line in enumerate(lines, 1):
            try:
                # Detect "; BANK N" comment lines from the disassembler so that
                # each bank's bytes land at the right offset in the output buffer.
                stripped_line = line.strip()
                if stripped_line.startswith('; BANK ') and self.bank_scheme:
                    try:
                        self._current_bank_num = int(stripped_line.split('; BANK ')[1].split()[0])
                    except (ValueError, IndexError):
                        pass

                # Skip symbol definitions
                if '=' in line and not line.strip().startswith(';'):
                    code_part = line.split(';')[0].strip()
                    if '=' in code_part and ':' not in code_part:
                        continue
                
                parsed = parse_line(line, line_num)
                if parsed is None:
                    continue
                
                label, mnemonic, operand, comment = parsed
                
                if not mnemonic:
                    continue
                
                # Handle directives
                directive = parse_directive(mnemonic, operand)
                if directive:
                    dir_type, dir_value = directive
                    if dir_type == 'ORG':
                        if self.bank_scheme:
                            # For banked ROMs: each bank's ORG maps its bytes to
                            # bank_num * bank_size in the flat output buffer.
                            bank_size = 4096  # all supported schemes use 4K banks
                            target_offset = self._current_bank_num * bank_size
                            # Grow output buffer with 0xFF padding up to the bank start
                            while len(self.output) < target_offset:
                                self.output.append(0xFF)
                            # Truncate if output somehow overshot (shouldn't happen)
                            if len(self.output) > target_offset:
                                del self.output[target_offset:]
                        else:
                            # Non-banked ROM: pad from current end to target address
                            if not self._bank_org_seen:
                                self._first_org = dir_value
                                self._bank_org_seen = True
                            target_offset = dir_value - self._first_org
                            while len(self.output) < target_offset:
                                self.output.append(0xFF)
                        self.pc = dir_value
                    elif dir_type == 'BYTE':
                        for byte_val in dir_value:
                            self.output.append(byte_val & 0xFF)
                            self.pc += 1
                    elif dir_type == 'WORD':
                        for word_val in dir_value:
                            # Resolve labels
                            if isinstance(word_val, str):
                                word_val = self.resolve_symbol(word_val)
                            # Little-endian
                            self.output.append(word_val & 0xFF)
                            self.output.append((word_val >> 8) & 0xFF)
                            self.pc += 2
                    continue
                
                # Assemble instruction
                mode, value = parse_operand(operand, mnemonic)
                
                # Resolve symbols
                if isinstance(value, str):
                    value = self.resolve_symbol(value)
                
                # Look up opcode - use mode as specified, only find alternative if not found
                key = (mnemonic, mode)
                if key not in OPCODE_TABLE:
                    key = self.find_alternative_mode(mnemonic, mode, value)
                    if key is None:
                        raise AssemblerError(f"Unknown instruction: {mnemonic} {mode}")
                
                opcode, size = OPCODE_TABLE[key]
                
                # Emit opcode
                self.output.append(opcode)
                self.pc += 1
                
                # Emit operand bytes
                if size == 2:
                    if key[1] == 'relative':  # Use the selected mode, not the original
                        # Calculate relative offset.
                        # For banked ROMs (F8/F6/F4) the disassembler assigns separate ORG
                        # values to each bank ($D000 for Bank 0, $F000 for Bank 1 in F8).
                        # A branch that crosses the bank boundary (e.g. BNE from $DFFF into
                        # Bank 1 at $F079) would appear out-of-range when computed purely in
                        # memory-address space because of the $2000 gap between $DFFF and
                        # $F000.  We resolve this by converting both addresses to flat ROM
                        # offsets before computing the signed difference.
                        branch_from = self.pc + 1   # address of next instruction
                        branch_to   = value         # resolved label address

                        rom_from = self._mem_addr_to_rom_offset(branch_from)
                        rom_to   = self._mem_addr_to_rom_offset(branch_to)

                        if rom_from is not None and rom_to is not None:
                            offset = rom_to - rom_from
                        else:
                            offset = value - (self.pc + 1)

                        if offset < -128 or offset > 127:
                            raise AssemblerError(f"Branch out of range: {offset}")
                        if offset < 0:
                            offset = offset + 256
                        self.output.append(offset & 0xFF)
                    else:
                        self.output.append(value & 0xFF)
                    self.pc += 1
                elif size == 3:
                    # Little-endian word
                    self.output.append(value & 0xFF)
                    self.output.append((value >> 8) & 0xFF)
                    self.pc += 2
                    
            except Exception as e:
                print(f"Error on line {line_num}: {e}")
                print(f"  Line: {line.strip()}")
                raise
    
    def resolve_symbol(self, symbol):
        """Resolve a symbol to its numeric value"""
        if symbol in self.symbols:
            return self.symbols[symbol]
        raise AssemblerError(f"Undefined symbol: {symbol}")
    
    def select_best_mode(self, mnemonic, mode, value):
        """
        Select the best addressing mode for an instruction.
        This must be called identically in both passes to ensure consistent PC.
        """
        # First try to find the requested mode
        key = (mnemonic, mode)
        if key in OPCODE_TABLE:
            # Mode exists, but try to optimize if value is known
            if isinstance(value, int):
                alt_key = self.find_alternative_mode(mnemonic, mode, value)
                if alt_key is not None:
                    return alt_key
            return key
        
        # Mode doesn't exist, try to find alternative
        alt_key = self.find_alternative_mode(mnemonic, mode, value)
        if alt_key is not None:
            return alt_key
        
        return None
    
    def find_alternative_mode(self, mnemonic, mode, value):
        """Try to find an alternative addressing mode"""
        # If value is known and small, try zeropage instead of absolute
        if mode == 'absolute' and isinstance(value, int) and value <= 0xFF:
            key = (mnemonic, 'zeropage')
            if key in OPCODE_TABLE:
                return key
        
        # If value is large, try absolute instead of zeropage
        if mode == 'zeropage' and isinstance(value, int) and value > 0xFF:
            key = (mnemonic, 'absolute')
            if key in OPCODE_TABLE:
                return key
        
        # Try indexed modes - zeropage to absolute
        if mode == 'zeropage_x':
            key = (mnemonic, 'absolute_x')
            if key in OPCODE_TABLE:
                return key
        
        if mode == 'zeropage_y':
            key = (mnemonic, 'absolute_y')
            if key in OPCODE_TABLE:
                return key
        
        # Try indexed modes - absolute to zeropage
        if mode == 'absolute_x' and isinstance(value, int) and value <= 0xFF:
            key = (mnemonic, 'zeropage_x')
            if key in OPCODE_TABLE:
                return key
        
        if mode == 'absolute_y' and isinstance(value, int) and value <= 0xFF:
            key = (mnemonic, 'zeropage_y')
            if key in OPCODE_TABLE:
                return key
        
        return None
    
    def _mem_addr_to_rom_offset(self, mem_addr):
        """
        Convert a memory address to a flat ROM byte offset.

        For non-banked ROMs (4K at $F000) the mapping is straightforward:
            offset = mem_addr - 0xF000

        For banked ROMs the disassembler assigns:
            Bank 0 (and other early banks): ORG $D000
            Bank N-1 (last bank):           ORG $F000

        A branch instruction that straddles the bank boundary (e.g. BNE at ROM
        offset 0x0FFF in Bank 0) will have its "next instruction" PC land in
        the $E000-$EFFF gap between the $D000 and $F000 ORG regions.  The
        assembler PC walks linearly from $D000 to $DFFF and then continues to
        $E000, $E001 … before the ORG $F000 resets it.  For the purposes of
        branch-offset calculation we treat any address in $E000-$EFFF as
        belonging to Bank 1 at offset (addr - $E000).

        Bank size and count are derived from self.bank_scheme / self.target_rom_size.

        Returns None if the address cannot be mapped.
        """
        if not self.bank_scheme:
            # Non-banked: single 4K (or smaller) ROM at top of address space
            rom_size = self.target_rom_size
            base = 0x10000 - rom_size
            if base <= mem_addr < 0x10000:
                return mem_addr - base
            return None

        # Banked ROM - work out bank geometry
        rom_size   = self.target_rom_size
        bank_size  = 4096   # All supported schemes use 4K banks
        bank_count = rom_size // bank_size

        # Last bank is at $F000-$FFFF
        if 0xF000 <= mem_addr <= 0xFFFF:
            offset_in_bank = mem_addr - 0xF000
            bank_num = bank_count - 1

        # Earlier banks at $D000-$DFFF (bank 0 in F8 / E0 / FE)
        elif 0xD000 <= mem_addr <= 0xDFFF:
            offset_in_bank = mem_addr - 0xD000
            bank_num = 0

        # $E000-$EFFF: this is the linear continuation of Bank 0 past its 4K
        # boundary, i.e. the assembler PC overflowed from $DFFF into $E000 while
        # still processing Bank 0's bytes.  Treat it as Bank 1, byte (addr-$E000).
        elif 0xE000 <= mem_addr <= 0xEFFF:
            offset_in_bank = mem_addr - 0xE000
            bank_num = bank_count - 1  # next bank after bank 0 = last bank for F8

        else:
            return None

        rom_offset = bank_num * bank_size + offset_in_bank
        if 0 <= rom_offset < rom_size:
            return rom_offset
        return None

def main():
    if len(sys.argv) < 2:
        print("Usage: python assembler.py <input.asm> [output.bin]")
        print("Example: python assembler.py frog-smart.asm frog-assembled.a26")
        sys.exit(1)
    
    input_file = sys.argv[1]
    
    if len(sys.argv) >= 3:
        output_file = sys.argv[2]
    else:
        # Auto-generate output filename
        base = os.path.splitext(input_file)[0]
        output_file = base + '.bin'
    
    try:
        assembler = Assembler()
        assembler.assemble_file(input_file, output_file)
        print("\nSuccess!")
    except Exception as e:
        print(f"\nAssembly failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
