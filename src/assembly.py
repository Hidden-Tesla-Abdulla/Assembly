import sys

OPCODES = {
    "LOAD_CONST": 5,
    "READ_MEM": 3,
    "WRITE_MEM": 9,
    "BSWAP": 7,
}
MIN_ARGS_COUNT = 3
CMD_SIZE_BYTES = 5

SHIFT_B = 4
SHIFT_C_LOAD = 26
SHIFT_C_READ = 21
SHIFT_C_MEM_OP = 10


def parse_line(line):
    """Разбирает одну строку программы в словарь полей."""
    text = line.split(";")[0].strip()
    if not text:
        return {}

    mnemonic, raw_args = text.split(maxsplit=1)
    arg_b, arg_c = [int(x.strip()) for x in raw_args.split(",")]
    return {
        "A": OPCODES[mnemonic.upper()],
        "B": arg_b,
        "C": arg_c,
    }


def assemble(source_text):
    """Преобразует весь исходный текст в список инструкций."""
    program = []
    for line in source_text.splitlines():
        instruction = parse_line(line)
        if instruction:
            program.append(instruction)
    return program


def encode_instruction(cmd):
    """Кодирует одну инструкцию из промежуточного представления в 5 байт."""
    opcode, arg_b, arg_c = cmd["A"], cmd["B"], cmd["C"]
    if opcode == OPCODES["LOAD_CONST"]:
        value = (arg_c << SHIFT_C_LOAD) | (arg_b << SHIFT_B) | opcode
    elif opcode == OPCODES["READ_MEM"]:
        value = (arg_c << SHIFT_C_READ) | (arg_b << SHIFT_B) | opcode
    else:
        value = (arg_c << SHIFT_C_MEM_OP) | (arg_b << SHIFT_B) | opcode
    return value.to_bytes(CMD_SIZE_BYTES, byteorder="little")


def encode_program(ir_program):
    """Преобразует всю программу в машинный код."""
    return b"".join(encode_instruction(cmd) for cmd in ir_program)


def print_bytes(machine_code):
    """Выводит машинный код в байтовом формате, как в спецификации."""
    for idx in range(0, len(machine_code), CMD_SIZE_BYTES):
        chunk = machine_code[idx : idx + CMD_SIZE_BYTES]
        print(", ".join(f"0x{byte:02X}" for byte in chunk))


def main():
    """Читает аргументы из sys.argv, собирает и сохраняет бинарный файл."""
    if len(sys.argv) < MIN_ARGS_COUNT:
        print("Использование: python3 src/assembler.py <src> <out> [--test]")
        sys.exit(1)

    src_path, out_path = sys.argv[1], sys.argv[2]
    is_test = "--test" in sys.argv[MIN_ARGS_COUNT:]

    with open(src_path, encoding="utf-8") as file:
        ir_program = assemble(file.read())

    machine_code = encode_program(ir_program)
    with open(out_path, "wb") as out_file:
        out_file.write(machine_code)

    print(f"Размер выходного файла: {len(machine_code)} байт")
    if is_test:
        print_bytes(machine_code)


if __name__ == "__main__":
    main()
