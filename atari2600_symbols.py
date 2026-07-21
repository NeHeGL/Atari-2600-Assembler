"""
Atari 2600 Hardware Register Definitions
These are standard across all Atari 2600 systems
"""

# TIA (Television Interface Adapter) Write Registers
TIA_WRITE = {
    'VSYNC':   0x00,  # Vertical sync
    'VBLANK':  0x01,  # Vertical blank
    'WSYNC':   0x02,  # Wait for sync
    'RSYNC':   0x03,  # Reset sync
    'NUSIZ0':  0x04,  # Number-size player/missile 0
    'NUSIZ1':  0x05,  # Number-size player/missile 1
    'COLUP0':  0x06,  # Color-luminance player 0
    'COLUP1':  0x07,  # Color-luminance player 1
    'COLUPF':  0x08,  # Color-luminance playfield
    'COLUBK':  0x09,  # Color-luminance background
    'CTRLPF':  0x0A,  # Control playfield, ball, collisions
    'REFP0':   0x0B,  # Reflect player 0
    'REFP1':   0x0C,  # Reflect player 1
    'PF0':     0x0D,  # Playfield register byte 0
    'PF1':     0x0E,  # Playfield register byte 1
    'PF2':     0x0F,  # Playfield register byte 2
    'RESP0':   0x10,  # Reset player 0
    'RESP1':   0x11,  # Reset player 1
    'RESM0':   0x12,  # Reset missile 0
    'RESM1':   0x13,  # Reset missile 1
    'RESBL':   0x14,  # Reset ball
    'AUDC0':   0x15,  # Audio control 0
    'AUDC1':   0x16,  # Audio control 1
    'AUDF0':   0x17,  # Audio frequency 0
    'AUDF1':   0x18,  # Audio frequency 1
    'AUDV0':   0x19,  # Audio volume 0
    'AUDV1':   0x1A,  # Audio volume 1
    'GRP0':    0x1B,  # Graphics register player 0
    'GRP1':    0x1C,  # Graphics register player 1
    'ENAM0':   0x1D,  # Enable missile 0
    'ENAM1':   0x1E,  # Enable missile 1
    'ENABL':   0x1F,  # Enable ball
    'HMP0':    0x20,  # Horizontal motion player 0
    'HMP1':    0x21,  # Horizontal motion player 1
    'HMM0':    0x22,  # Horizontal motion missile 0
    'HMM1':    0x23,  # Horizontal motion missile 1
    'HMBL':    0x24,  # Horizontal motion ball
    'VDELP0':  0x25,  # Vertical delay player 0
    'VDELP1':  0x26,  # Vertical delay player 1
    'VDELBL':  0x27,  # Vertical delay ball
    'RESMP0':  0x28,  # Reset missile 0 to player 0
    'RESMP1':  0x29,  # Reset missile 1 to player 1
    'HMOVE':   0x2A,  # Apply horizontal motion
    'HMCLR':   0x2B,  # Clear horizontal motion registers
    'CXCLR':   0x2C,  # Clear collision latches
}

# TIA Read Registers (Collision Detection)
TIA_READ = {
    'CXM0P':   0x00,  # Collision M0-P1, M0-P0
    'CXM1P':   0x01,  # Collision M1-P0, M1-P1
    'CXP0FB':  0x02,  # Collision P0-PF, P0-BL
    'CXP1FB':  0x03,  # Collision P1-PF, P1-BL
    'CXM0FB':  0x04,  # Collision M0-PF, M0-BL
    'CXM1FB':  0x05,  # Collision M1-PF, M1-BL
    'CXBLPF':  0x06,  # Collision BL-PF
    'CXPPMM':  0x07,  # Collision P0-P1, M0-M1
    'INPT0':   0x08,  # Input port 0
    'INPT1':   0x09,  # Input port 1
    'INPT2':   0x0A,  # Input port 2
    'INPT3':   0x0B,  # Input port 3
    'INPT4':   0x0C,  # Input port 4 (fire button)
    'INPT5':   0x0D,  # Input port 5 (fire button)
}

# RIOT (RAM-I/O-Timer) Registers
RIOT = {
    'SWCHA':  0x0280,  # Port A data register (joystick inputs)
    'SWACNT': 0x0281,  # Port A DDR
    'SWCHB':  0x0282,  # Port B data register (console switches)
    'SWBCNT': 0x0283,  # Port B DDR
    'INTIM':  0x0284,  # Timer output
    'TIMINT': 0x0285,  # Timer interrupt
    'TIM1T':  0x0294,  # Set 1 clock interval
    'TIM8T':  0x0295,  # Set 8 clock interval
    'TIM64T': 0x0296,  # Set 64 clock interval
    'T1024T': 0x0297,  # Set 1024 clock interval
}

def get_builtin_symbols():
    """Get all built-in Atari 2600 symbols"""
    symbols = {}
    symbols.update(TIA_WRITE)
    symbols.update(TIA_READ)
    symbols.update(RIOT)
    return symbols
