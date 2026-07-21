"""
Assembly Language Parser
Parses assembly source lines into tokens
"""

import re

class ParseError(Exception):
    """Exception raised for parsing errors"""
    pass

def parse_line(line, line_num):
    """
    Parse a single line of assembly code.
    Returns: (label, mnemonic, operand, comment) or None if empty/comment-only
    """
    # Remove leading/trailing whitespace
    line = line.strip()
    
    # Empty line
    if not line:
        return None
    
    # Comment-only line
    if line.startswith(';'):
        return None
    
    # Split off comment
    if ';' in line:
        code_part, comment = line.split(';', 1)
        code_part = code_part.strip()
    else:
        code_part = line
        comment = ''
    
    if not code_part:
        return None
    
    # Check for address prefix from disassembler (e.g., "$F000:")
    # This comes before any label
    if ':' in code_part:
        first_part = code_part.split(':', 1)[0].strip()
        # Check if it's an address (starts with $)
        if first_part.startswith('$'):
            try:
                # Try to parse as hex address
                int(first_part[1:], 16)
                # It's an address, skip it
                code_part = code_part.split(':', 1)[1].strip()
            except ValueError:
                # Not an address, might be a label
                pass
    
    # Check for label (ends with :)
    label = None
    if ':' in code_part:
        parts = code_part.split(':', 1)
        label = parts[0].strip()
        code_part = parts[1].strip() if len(parts) > 1 else ''
    
    # If no code after label, return just the label
    if not code_part:
        return (label, None, None, comment)
    
    # Skip hex bytes if present (from disassembler --hex option)
    # Format: "84 85    STY    $85" - skip hex bytes before mnemonic
    # Hex bytes are 2-digit hex numbers separated by spaces before the mnemonic
    parts = code_part.split()
    start_idx = 0
    # Skip leading hex byte values (they're all 2-char hex strings)
    while start_idx < len(parts) and len(parts[start_idx]) == 2:
        try:
            int(parts[start_idx], 16)
            start_idx += 1
        except ValueError:
            break
    
    # If we skipped all parts, something's wrong
    if start_idx >= len(parts):
        return (label, None, None, comment)
    
    # Parse mnemonic and operand
    mnemonic = parts[start_idx].upper()
    operand = ' '.join(parts[start_idx+1:]) if start_idx + 1 < len(parts) else ''
    
    return (label, mnemonic, operand, comment)

def parse_operand(operand, mnemonic):
    """
    Parse operand and determine addressing mode.
    Returns: (mode, value)
    """
    if not operand:
        # Implied or accumulator mode
        if mnemonic in ['ASL', 'LSR', 'ROL', 'ROR']:
            return ('accumulator', None)
        return ('implied', None)
    
    operand = operand.strip()
    
    # Immediate: #$XX or #value
    if operand.startswith('#'):
        value_str = operand[1:].strip()
        return ('immediate', parse_value(value_str))
    
    # Indirect X: ($XX,X) - check before general indirect
    if operand.startswith('(') and ',X)' in operand.upper():
        inner = operand[1:operand.upper().index(',X)')].strip()
        return ('indirect_x', parse_value(inner))
    
    # Indirect Y: ($XX),Y - check before general indirect
    if operand.startswith('(') and '),Y' in operand.upper():
        inner = operand[1:operand.index(')')].strip()
        return ('indirect_y', parse_value(inner))
    
    # Indirect: ($XXXX) - check after indexed indirect modes
    if operand.startswith('(') and operand.endswith(')'):
        inner = operand[1:-1].strip()
        return ('indirect', parse_value(inner))
    
    # Check for zeropage force prefix (<)
    force_zeropage = False
    if operand.startswith('<'):
        force_zeropage = True
        operand = operand[1:].strip()

    # Check if operand is explicitly written with 4 hex digits ($XXXX) - forces absolute mode.
    # The disassembler uses $XXXX for absolute mode and < or $XX for zeropage mode.
    import re as _re
    force_absolute = bool(_re.match(r'^\$[0-9A-Fa-f]{4}$', operand.split(',')[0].strip()))

    # Indexed modes: $XX,X or $XX,Y or $XXXX,X or $XXXX,Y
    if ',' in operand:
        addr_part, index_part = operand.split(',', 1)
        addr_part = addr_part.strip()
        index_part = index_part.strip().upper()

        value = parse_value(addr_part)

        # For indexed modes, use zeropage only if forced with < or value is small AND
        # operand was NOT written with 4 explicit hex digits
        if index_part == 'X':
            if force_absolute or (not force_zeropage and isinstance(value, int) and value > 0xFF):
                return ('absolute_x', value)
            elif force_zeropage or (isinstance(value, int) and value <= 0xFF):
                return ('zeropage_x', value)
            else:
                return ('absolute_x', value)
        elif index_part == 'Y':
            if force_absolute or (not force_zeropage and isinstance(value, int) and value > 0xFF):
                return ('absolute_y', value)
            elif force_zeropage or (isinstance(value, int) and value <= 0xFF):
                return ('zeropage_y', value)
            else:
                return ('absolute_y', value)

    # Absolute or zeropage: $XX or $XXXX or label
    value = parse_value(operand)

    # For branch instructions, always use relative mode
    if mnemonic in ['BCC', 'BCS', 'BEQ', 'BMI', 'BNE', 'BPL', 'BVC', 'BVS']:
        return ('relative', value)

    # For JMP and JSR, always use absolute mode (they don't support zeropage)
    if mnemonic in ['JMP', 'JSR']:
        return ('absolute', value)

    # If zeropage was forced with < prefix, use zeropage mode
    if force_zeropage:
        return ('zeropage', value)

    # If operand was written with 4 explicit hex digits ($XXXX), force absolute mode
    # even if the value fits in one byte (e.g., $00BE must be LDA $00BE not LDA $BE)
    if force_absolute:
        return ('absolute', value)

    # For labels/symbols, we can't determine the mode yet
    # Use absolute as default, assembler will optimize to zeropage if possible
    if isinstance(value, str):
        return ('absolute', value)

    # Determine zeropage vs absolute based on value
    if isinstance(value, int) and value <= 0xFF:
        return ('zeropage', value)
    else:
        return ('absolute', value)

def parse_value(value_str, symbols=None):
    """
    Parse a numeric value or expression.
    Supports: 
    - $XX (hex), 0xXX (hex), decimal
    - Arithmetic: +, -, *, /, %
    - Bitwise: &, |, ^, ~
    - High/low byte: >, <
    - Parentheses for grouping
    - Label names
    Returns: int value or string (expression with labels)
    """
    value_str = value_str.strip()
    
    if not value_str:
        return None
    
    # Try to evaluate as expression
    try:
        result = evaluate_expression(value_str, symbols or {})
        return result
    except:
        # If evaluation fails, return as string (might be a label)
        return value_str

def evaluate_expression(expr, symbols):
    """
    Evaluate an expression with support for:
    - Arithmetic operators: +, -, *, /, %
    - Bitwise operators: &, |, ^
    - High byte: >value or (value>>8)
    - Low byte: <value or (value&0xFF)
    - Parentheses for grouping
    """
    expr = expr.strip()
    
    if not expr:
        return None
    
    # Handle high byte operator (>)
    if expr.startswith('>') and not expr.startswith('>>'):
        inner = expr[1:].strip()
        val = evaluate_expression(inner, symbols)
        if isinstance(val, int):
            return (val >> 8) & 0xFF
        return f"(({val})>>8)&0xFF"
    
    # Handle low byte operator (<)
    if expr.startswith('<'):
        inner = expr[1:].strip()
        val = evaluate_expression(inner, symbols)
        if isinstance(val, int):
            return val & 0xFF
        return f"({val})&0xFF"
    
    # Handle parentheses
    if expr.startswith('(') and expr.endswith(')'):
        inner = expr[1:-1].strip()
        return evaluate_expression(inner, symbols)
    
    # Try simple value first
    simple_val = try_parse_simple_value(expr, symbols)
    if simple_val is not None:
        return simple_val
    
    # Try to evaluate as arithmetic/bitwise expression
    # Split by operators (lowest precedence first)
    for op in ['|', '^', '&', '+', '-', '*', '/', '%', '<<', '>>']:
        parts = split_by_operator(expr, op)
        if len(parts) > 1:
            # Evaluate left and right sides
            left = evaluate_expression(parts[0], symbols)
            right = evaluate_expression(parts[1], symbols)
            
            # If both are integers, compute result
            if isinstance(left, int) and isinstance(right, int):
                if op == '+':
                    return left + right
                elif op == '-':
                    return left - right
                elif op == '*':
                    return left * right
                elif op == '/':
                    return left // right
                elif op == '%':
                    return left % right
                elif op == '&':
                    return left & right
                elif op == '|':
                    return left | right
                elif op == '^':
                    return left ^ right
                elif op == '<<':
                    return left << right
                elif op == '>>':
                    return left >> right
            else:
                # Return as string expression
                return f"({left}{op}{right})"
    
    # If we get here, return as-is (might be a label)
    return expr

def try_parse_simple_value(value_str, symbols):
    """Try to parse a simple value (number or symbol)"""
    value_str = value_str.strip()
    
    # Hexadecimal with $
    if value_str.startswith('$'):
        try:
            return int(value_str[1:], 16)
        except ValueError:
            return None
    
    # Hexadecimal with 0x
    if value_str.startswith('0x') or value_str.startswith('0X'):
        try:
            return int(value_str, 16)
        except ValueError:
            return None
    
    # Binary with %
    if value_str.startswith('%'):
        try:
            return int(value_str[1:], 2)
        except ValueError:
            return None
    
    # Decimal number
    if value_str.isdigit():
        return int(value_str)
    
    # Check if it's a symbol
    if value_str in symbols:
        return symbols[value_str]
    
    # Otherwise, return None (not a simple value)
    return None

def split_by_operator(expr, op):
    """Split expression by operator, respecting parentheses"""
    depth = 0
    for i in range(len(expr) - len(op) + 1):
        if expr[i] == '(':
            depth += 1
        elif expr[i] == ')':
            depth -= 1
        elif depth == 0 and expr[i:i+len(op)] == op:
            return [expr[:i].strip(), expr[i+len(op):].strip()]
    return [expr]

def parse_directive(mnemonic, operand):
    """
    Parse assembler directives like ORG, .byte, INCLUDE, MACRO, etc.
    Returns: (directive_type, value)
    """
    mnemonic = mnemonic.upper()
    
    if mnemonic == 'ORG':
        return ('ORG', parse_value(operand))
    
    if mnemonic == '.BYTE' or mnemonic == 'BYTE':
        # Parse comma-separated byte values
        values = []
        for val in operand.split(','):
            val = val.strip()
            parsed = parse_value(val)
            if isinstance(parsed, str):
                raise ParseError(f"Cannot use label in .byte directive: {val}")
            values.append(parsed)
        return ('BYTE', values)
    
    if mnemonic == '.WORD' or mnemonic == 'WORD':
        # Parse comma-separated word values
        values = []
        for val in operand.split(','):
            val = val.strip()
            parsed = parse_value(val)
            values.append(parsed)
        return ('WORD', values)
    
    if mnemonic == 'INCLUDE' or mnemonic == '.INCLUDE':
        # Remove quotes from filename
        filename = operand.strip().strip('"').strip("'")
        return ('INCLUDE', filename)
    
    if mnemonic == 'MACRO':
        # Macro definition start
        return ('MACRO', operand.strip())
    
    if mnemonic == 'ENDM' or mnemonic == 'ENDMACRO':
        # Macro definition end
        return ('ENDM', None)
    
    # PROCESSOR directive (e.g. "processor 6507") - silently ignore
    if mnemonic == 'PROCESSOR':
        return ('PROCESSOR', operand.strip())
    
    return None
