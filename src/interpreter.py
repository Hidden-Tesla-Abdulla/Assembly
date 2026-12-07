"""Интерпретатор для УВМ (Вариант №9, Этап 3)."""

import sys
import xml.etree.ElementTree as ET

CMD_SIZE_BYTES = 5
REGISTERS_COUNT = 64
DATA_MEMORY_SIZE = 2048
MIN_CLI_ARGS = 4

OP_LOAD_CONST = 5
OP_READ_MEM = 3
OP_WRITE_MEM = 9

MASK_A = 0xF
MASK_6_BIT = 0x3F
MASK_17_BIT = 0x1FFFF
MASK_22_BIT = 0x3FFFFF

SHIFT_B = 4
SHIFT_C_LOAD = 26
SHIFT_C_READ = 21
SHIFT_C_MEM_OP = 10


def decode_instruction(chunk):
    """Декодирует 5 байт команды в промежуточное представление."""
    val = int.from_bytes(chunk, byteorder="little")
    opcode = val & MASK_A
    if opcode == OP_LOAD_CONST:
        arg_b = (val >> SHIFT_B) & MASK_22_BIT
        arg_c = (val >> SHIFT_C_LOAD) & MASK_6_BIT
    elif opcode == OP_READ_MEM:
        arg_b = (val >> SHIFT_B) & MASK_17_BIT
        arg_c = (val >> SHIFT_C_READ) & MASK_6_BIT
    else:
        arg_b = (val >> SHIFT_B) & MASK_6_BIT
        arg_c = (val >> SHIFT_C_MEM_OP) & MASK_17_BIT
    return {"A": opcode, "B": arg_b, "C": arg_c}


def execute_program(code_mem):
    """Выполняет программу из памяти команд и возвращает память данных."""
    registers = [0] * REGISTERS_COUNT
    data_mem = [0] * DATA_MEMORY_SIZE
    pc = 0

    while pc + CMD_SIZE_BYTES <= len(code_mem):
        cmd = decode_instruction(code_mem[pc : pc + CMD_SIZE_BYTES])
        opcode, arg_b, arg_c = cmd["A"], cmd["B"], cmd["C"]

        if opcode == OP_LOAD_CONST:
            registers[arg_c] = arg_b
        elif opcode == OP_READ_MEM:
            registers[arg_c] = data_mem[arg_b]
        elif opcode == OP_WRITE_MEM:
            data_mem[registers[arg_c]] = registers[arg_b]
        pc += CMD_SIZE_BYTES

    return data_mem


def save_xml_dump(
    data_mem, start_addr, end_addr, out_path):
    """Сохраняет выбранный диапазон памяти данных в XML-файл."""
    root = ET.Element("memory")
    for addr in range(start_addr, end_addr + 1):
        cell = ET.SubElement(root, "cell", address=str(addr))
        cell.text = str(data_mem[addr])

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(out_path, encoding="utf-8", xml_declaration=True)


def parse_range(raw_range):
    """Разбирает строку диапазона адресов вида 'start-end' или 'start:end'."""
    sep = "-" if "-" in raw_range else ":"
    parts = raw_range.split(sep)
    return int(parts[0]), int(parts[1])


def main():
    """Точка входа CLI-приложения интерпретатора."""
    if len(sys.argv) < MIN_CLI_ARGS:
        print("Использование: python3 src/interpreter.py <bin> <xml> <start-end>")
        sys.exit(1)

    bin_path, dump_path, raw_range = sys.argv[1], sys.argv[2], sys.argv[3]
    start_addr, end_addr = parse_range(raw_range)

    with open(bin_path, "rb") as bin_file:
        code_mem = bin_file.read()

    data_mem = execute_program(code_mem)
    save_xml_dump(data_mem, start_addr, end_addr, dump_path)


if __name__ == "__main__":
    main()
