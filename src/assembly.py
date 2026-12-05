import sys

OPCODES = {
    "LOAD_CONST": 5,
    "READ_MEM": 3,
    "WRITE_MEM": 9,
    "BSWAP": 7,
}
MIN_ARGS_COUNT = 3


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


def main():
    """Читает аргументы из sys.argv и запускает трансляцию."""
    if len(sys.argv) < MIN_ARGS_COUNT:
        print("Использование: python3 src/assembler.py <src> <out> [--test]")
        sys.exit(1)

    src_path = sys.argv[1]
    is_test = "--test" in sys.argv[MIN_ARGS_COUNT:]

    with open(src_path, encoding="utf-8") as file:
        ir_program = assemble(file.read())

    if is_test:
        for cmd in ir_program:
            print(f"(A={cmd['A']}, B={cmd['B']}, C={cmd['C']})")


if __name__ == "__main__":
    main()