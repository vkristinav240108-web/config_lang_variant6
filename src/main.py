"""CLI-интерфейс транслятора учебного конфигурационного языка.

Принимает путь к входному файлу (-i/--input), выводит XML в stdout.
"""

import argparse
import sys

from translator import TranslationError, translate_file


def build_arg_parser() -> argparse.ArgumentParser:
    """Собрать парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного конфигурационного языка (Вариант №6)"
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Путь к входному файлу с конфигурацией",
    )
    return parser


def main() -> int:
    """Точка входа: разобрать аргументы и выполнить трансляцию."""
    args = build_arg_parser().parse_args()
    try:
        xml_text = translate_file(args.input)
    except FileNotFoundError:
        print(
            f"Ошибка: файл не найден: {args.input}",
            file=sys.stderr,
        )
        return 1
    except TranslationError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 2
    print(xml_text)
    return 0


if __name__ == "__main__":
    sys.exit(main())