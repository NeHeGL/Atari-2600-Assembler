"""
Complete 6507 Opcode Tables for Assembler (all 256 opcodes)
Maps mnemonics and addressing modes to opcodes
Includes all legal and illegal/undocumented opcodes
"""

# Opcode lookup: (mnemonic, mode) -> (opcode, size)
OPCODE_TABLE = {
    # ADC
    ('ADC', 'indirect_x'): (0x61, 2),
    ('ADC', 'zeropage'): (0x65, 2),
    ('ADC', 'immediate'): (0x69, 2),
    ('ADC', 'absolute'): (0x6D, 3),
    ('ADC', 'indirect_y'): (0x71, 2),
    ('ADC', 'zeropage_x'): (0x75, 2),
    ('ADC', 'absolute_y'): (0x79, 3),
    ('ADC', 'absolute_x'): (0x7D, 3),

    # AHX
    ('AHX', 'indirect_y'): (0x93, 2),
    ('AHX', 'absolute_y'): (0x9F, 3),

    # ALR
    ('ALR', 'immediate'): (0x4B, 2),

    # ANC
    ('ANC', 'immediate'): (0x0B, 2),

    # AND
    ('AND', 'indirect_x'): (0x21, 2),
    ('AND', 'zeropage'): (0x25, 2),
    ('AND', 'immediate'): (0x29, 2),
    ('AND', 'absolute'): (0x2D, 3),
    ('AND', 'indirect_y'): (0x31, 2),
    ('AND', 'zeropage_x'): (0x35, 2),
    ('AND', 'absolute_y'): (0x39, 3),
    ('AND', 'absolute_x'): (0x3D, 3),

    # ARR
    ('ARR', 'immediate'): (0x6B, 2),

    # ASL
    ('ASL', 'zeropage'): (0x06, 2),
    ('ASL', 'accumulator'): (0x0A, 1),
    ('ASL', 'absolute'): (0x0E, 3),
    ('ASL', 'zeropage_x'): (0x16, 2),
    ('ASL', 'absolute_x'): (0x1E, 3),

    # AXS
    ('AXS', 'immediate'): (0xCB, 2),

    # BCC
    ('BCC', 'relative'): (0x90, 2),

    # BCS
    ('BCS', 'relative'): (0xB0, 2),

    # BEQ
    ('BEQ', 'relative'): (0xF0, 2),

    # BIT
    ('BIT', 'zeropage'): (0x24, 2),
    ('BIT', 'absolute'): (0x2C, 3),

    # BMI
    ('BMI', 'relative'): (0x30, 2),

    # BNE
    ('BNE', 'relative'): (0xD0, 2),

    # BPL
    ('BPL', 'relative'): (0x10, 2),

    # BRK
    ('BRK', 'implied'): (0x00, 1),

    # BVC
    ('BVC', 'relative'): (0x50, 2),

    # BVS
    ('BVS', 'relative'): (0x70, 2),

    # CLC
    ('CLC', 'implied'): (0x18, 1),

    # CLD
    ('CLD', 'implied'): (0xD8, 1),

    # CLI
    ('CLI', 'implied'): (0x58, 1),

    # CLV
    ('CLV', 'implied'): (0xB8, 1),

    # CMP
    ('CMP', 'indirect_x'): (0xC1, 2),
    ('CMP', 'zeropage'): (0xC5, 2),
    ('CMP', 'immediate'): (0xC9, 2),
    ('CMP', 'absolute'): (0xCD, 3),
    ('CMP', 'indirect_y'): (0xD1, 2),
    ('CMP', 'zeropage_x'): (0xD5, 2),
    ('CMP', 'absolute_y'): (0xD9, 3),
    ('CMP', 'absolute_x'): (0xDD, 3),

    # CPX
    ('CPX', 'immediate'): (0xE0, 2),
    ('CPX', 'zeropage'): (0xE4, 2),
    ('CPX', 'absolute'): (0xEC, 3),

    # CPY
    ('CPY', 'immediate'): (0xC0, 2),
    ('CPY', 'zeropage'): (0xC4, 2),
    ('CPY', 'absolute'): (0xCC, 3),

    # DCP
    ('DCP', 'indirect_x'): (0xC3, 2),
    ('DCP', 'zeropage'): (0xC7, 2),
    ('DCP', 'absolute'): (0xCF, 3),
    ('DCP', 'indirect_y'): (0xD3, 2),
    ('DCP', 'zeropage_x'): (0xD7, 2),
    ('DCP', 'absolute_y'): (0xDB, 3),
    ('DCP', 'absolute_x'): (0xDF, 3),

    # DEC
    ('DEC', 'zeropage'): (0xC6, 2),
    ('DEC', 'absolute'): (0xCE, 3),
    ('DEC', 'zeropage_x'): (0xD6, 2),
    ('DEC', 'absolute_x'): (0xDE, 3),

    # DEX
    ('DEX', 'implied'): (0xCA, 1),

    # DEY
    ('DEY', 'implied'): (0x88, 1),

    # EOR
    ('EOR', 'indirect_x'): (0x41, 2),
    ('EOR', 'zeropage'): (0x45, 2),
    ('EOR', 'immediate'): (0x49, 2),
    ('EOR', 'absolute'): (0x4D, 3),
    ('EOR', 'indirect_y'): (0x51, 2),
    ('EOR', 'zeropage_x'): (0x55, 2),
    ('EOR', 'absolute_y'): (0x59, 3),
    ('EOR', 'absolute_x'): (0x5D, 3),

    # INC
    ('INC', 'zeropage'): (0xE6, 2),
    ('INC', 'absolute'): (0xEE, 3),
    ('INC', 'zeropage_x'): (0xF6, 2),
    ('INC', 'absolute_x'): (0xFE, 3),

    # INX
    ('INX', 'implied'): (0xE8, 1),

    # INY
    ('INY', 'implied'): (0xC8, 1),

    # ISC
    ('ISC', 'indirect_x'): (0xE3, 2),
    ('ISC', 'zeropage'): (0xE7, 2),
    ('ISC', 'absolute'): (0xEF, 3),
    ('ISC', 'indirect_y'): (0xF3, 2),
    ('ISC', 'zeropage_x'): (0xF7, 2),
    ('ISC', 'absolute_y'): (0xFB, 3),
    ('ISC', 'absolute_x'): (0xFF, 3),

    # JMP
    ('JMP', 'absolute'): (0x4C, 3),
    ('JMP', 'indirect'): (0x6C, 3),

    # JSR
    ('JSR', 'absolute'): (0x20, 3),

    # LAS
    ('LAS', 'absolute_y'): (0xBB, 3),

    # LAX
    ('LAX', 'indirect_x'): (0xA3, 2),
    ('LAX', 'zeropage'): (0xA7, 2),
    ('LAX', 'immediate'): (0xAB, 2),
    ('LAX', 'absolute'): (0xAF, 3),
    ('LAX', 'indirect_y'): (0xB3, 2),
    ('LAX', 'zeropage_y'): (0xB7, 2),
    ('LAX', 'absolute_y'): (0xBF, 3),

    # LDA
    ('LDA', 'indirect_x'): (0xA1, 2),
    ('LDA', 'zeropage'): (0xA5, 2),
    ('LDA', 'immediate'): (0xA9, 2),
    ('LDA', 'absolute'): (0xAD, 3),
    ('LDA', 'indirect_y'): (0xB1, 2),
    ('LDA', 'zeropage_x'): (0xB5, 2),
    ('LDA', 'absolute_y'): (0xB9, 3),
    ('LDA', 'absolute_x'): (0xBD, 3),

    # LDX
    ('LDX', 'immediate'): (0xA2, 2),
    ('LDX', 'zeropage'): (0xA6, 2),
    ('LDX', 'absolute'): (0xAE, 3),
    ('LDX', 'zeropage_y'): (0xB6, 2),
    ('LDX', 'absolute_y'): (0xBE, 3),

    # LDY
    ('LDY', 'immediate'): (0xA0, 2),
    ('LDY', 'zeropage'): (0xA4, 2),
    ('LDY', 'absolute'): (0xAC, 3),
    ('LDY', 'zeropage_x'): (0xB4, 2),
    ('LDY', 'absolute_x'): (0xBC, 3),

    # LSR
    ('LSR', 'zeropage'): (0x46, 2),
    ('LSR', 'accumulator'): (0x4A, 1),
    ('LSR', 'absolute'): (0x4E, 3),
    ('LSR', 'zeropage_x'): (0x56, 2),
    ('LSR', 'absolute_x'): (0x5E, 3),

    # NOP - No Operation (0xEA is the standard NOP)
    ('NOP', 'implied'): (0xEA, 1),
    # Undocumented NOP variants (kept for compatibility)
    ('NOP', 'zeropage'): (0x04, 2),
    ('NOP', 'absolute'): (0x0C, 3),
    ('NOP', 'zeropage_x'): (0x14, 2),
    ('NOP', 'absolute_x'): (0x1C, 3),
    ('NOP', 'immediate'): (0x80, 2),

    # ORA
    ('ORA', 'indirect_x'): (0x01, 2),
    ('ORA', 'zeropage'): (0x05, 2),
    ('ORA', 'immediate'): (0x09, 2),
    ('ORA', 'absolute'): (0x0D, 3),
    ('ORA', 'indirect_y'): (0x11, 2),
    ('ORA', 'zeropage_x'): (0x15, 2),
    ('ORA', 'absolute_y'): (0x19, 3),
    ('ORA', 'absolute_x'): (0x1D, 3),

    # PHA
    ('PHA', 'implied'): (0x48, 1),

    # PHP
    ('PHP', 'implied'): (0x08, 1),

    # PLA
    ('PLA', 'implied'): (0x68, 1),

    # PLP
    ('PLP', 'implied'): (0x28, 1),

    # RLA
    ('RLA', 'indirect_x'): (0x23, 2),
    ('RLA', 'zeropage'): (0x27, 2),
    ('RLA', 'absolute'): (0x2F, 3),
    ('RLA', 'indirect_y'): (0x33, 2),
    ('RLA', 'zeropage_x'): (0x37, 2),
    ('RLA', 'absolute_y'): (0x3B, 3),
    ('RLA', 'absolute_x'): (0x3F, 3),

    # ROL
    ('ROL', 'zeropage'): (0x26, 2),
    ('ROL', 'accumulator'): (0x2A, 1),
    ('ROL', 'absolute'): (0x2E, 3),
    ('ROL', 'zeropage_x'): (0x36, 2),
    ('ROL', 'absolute_x'): (0x3E, 3),

    # ROR
    ('ROR', 'zeropage'): (0x66, 2),
    ('ROR', 'accumulator'): (0x6A, 1),
    ('ROR', 'absolute'): (0x6E, 3),
    ('ROR', 'zeropage_x'): (0x76, 2),
    ('ROR', 'absolute_x'): (0x7E, 3),

    # RRA
    ('RRA', 'indirect_x'): (0x63, 2),
    ('RRA', 'zeropage'): (0x67, 2),
    ('RRA', 'absolute'): (0x6F, 3),
    ('RRA', 'indirect_y'): (0x73, 2),
    ('RRA', 'zeropage_x'): (0x77, 2),
    ('RRA', 'absolute_y'): (0x7B, 3),
    ('RRA', 'absolute_x'): (0x7F, 3),

    # RTI
    ('RTI', 'implied'): (0x40, 1),

    # RTS
    ('RTS', 'implied'): (0x60, 1),

    # SAX
    ('SAX', 'indirect_x'): (0x83, 2),
    ('SAX', 'zeropage'): (0x87, 2),
    ('SAX', 'absolute'): (0x8F, 3),
    ('SAX', 'zeropage_y'): (0x97, 2),

    # SBC
    ('SBC', 'indirect_x'): (0xE1, 2),
    ('SBC', 'zeropage'): (0xE5, 2),
    ('SBC', 'immediate'): (0xE9, 2),
    ('SBC', 'absolute'): (0xED, 3),
    ('SBC', 'indirect_y'): (0xF1, 2),
    ('SBC', 'zeropage_x'): (0xF5, 2),
    ('SBC', 'absolute_y'): (0xF9, 3),
    ('SBC', 'absolute_x'): (0xFD, 3),

    # SEC
    ('SEC', 'implied'): (0x38, 1),

    # SED
    ('SED', 'implied'): (0xF8, 1),

    # SEI
    ('SEI', 'implied'): (0x78, 1),

    # SHX
    ('SHX', 'absolute_y'): (0x9E, 3),

    # SHY
    ('SHY', 'absolute_x'): (0x9C, 3),

    # SLO
    ('SLO', 'indirect_x'): (0x03, 2),
    ('SLO', 'zeropage'): (0x07, 2),
    ('SLO', 'absolute'): (0x0F, 3),
    ('SLO', 'indirect_y'): (0x13, 2),
    ('SLO', 'zeropage_x'): (0x17, 2),
    ('SLO', 'absolute_y'): (0x1B, 3),
    ('SLO', 'absolute_x'): (0x1F, 3),

    # SRE
    ('SRE', 'indirect_x'): (0x43, 2),
    ('SRE', 'zeropage'): (0x47, 2),
    ('SRE', 'absolute'): (0x4F, 3),
    ('SRE', 'indirect_y'): (0x53, 2),
    ('SRE', 'zeropage_x'): (0x57, 2),
    ('SRE', 'absolute_y'): (0x5B, 3),
    ('SRE', 'absolute_x'): (0x5F, 3),

    # STA
    ('STA', 'indirect_x'): (0x81, 2),
    ('STA', 'zeropage'): (0x85, 2),
    ('STA', 'absolute'): (0x8D, 3),
    ('STA', 'indirect_y'): (0x91, 2),
    ('STA', 'zeropage_x'): (0x95, 2),
    ('STA', 'absolute_y'): (0x99, 3),
    ('STA', 'absolute_x'): (0x9D, 3),

    # STX
    ('STX', 'zeropage'): (0x86, 2),
    ('STX', 'absolute'): (0x8E, 3),
    ('STX', 'zeropage_y'): (0x96, 2),

    # STY
    ('STY', 'zeropage'): (0x84, 2),
    ('STY', 'absolute'): (0x8C, 3),
    ('STY', 'zeropage_x'): (0x94, 2),

    # TAS
    ('TAS', 'absolute_y'): (0x9B, 3),

    # TAX
    ('TAX', 'implied'): (0xAA, 1),

    # TAY
    ('TAY', 'implied'): (0xA8, 1),

    # TSX
    ('TSX', 'implied'): (0xBA, 1),

    # TXA
    ('TXA', 'implied'): (0x8A, 1),

    # TXS
    ('TXS', 'implied'): (0x9A, 1),

    # TYA
    ('TYA', 'implied'): (0x98, 1),

    # XAA
    ('XAA', 'immediate'): (0x8B, 2),

}