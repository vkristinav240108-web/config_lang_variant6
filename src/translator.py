"""Транслятор учебного конфигурационного языка (Вариант №6).

Разбирает входной текст с помощью lark, вычисляет константы
и константные выражения, формирует XML.
"""

import math
import xml.etree.ElementTree as ET
from pathlib import Path

from lark import Lark, Transformer
from lark.exceptions import LarkError, VisitError


GRAMMAR_PATH = Path(__file__).parent / "grammar.lark"


class TranslationError(Exception):
    """Ошибка семантики или синтаксиса конфигурации."""


class ConfigTransformer(Transformer):
    """Преобразователь дерева разбора в значения и XML."""

    def __init__(self):
        super().__init__()
        self.constants = {}
        self.statements = []

    def number(self, items):
        """Преобразовать шестнадцатеричное число в int."""
        return int(str(items[0]), 16)

    def expr_arg(self, items):
        """Вернуть аргумент выражения (имя или число)."""
        return items[0]

    def expr_op(self, items):
        """Вычислить операцию выражения."""
        op = str(items[0])
        if op == "+":
            return self._resolve(items[1]) + self._resolve(items[2])
        if op == "sqrt":
            return math.sqrt(self._resolve(items[1]))
        if op == "max":
            return max(self._resolve(items[1]), self._resolve(items[2]))
        raise TranslationError(f"Неизвестная операция: {op}")

    def expression(self, items):
        """Вернуть результат выражения."""
        return items[0]

    def array(self, items):
        """Вернуть список значений."""
        return list(items)

    def value(self, items):
        """Вернуть значение."""
        return items[0]

    def var_decl(self, items):
        """Сохранить объявление константы и добавить в XML."""
        name = str(items[0])
        value = items[1]
        if name in self.constants:
            raise TranslationError(
                f"Повторное объявление константы: {name}"
            )
        self.constants[name] = value
        self.statements.append(("constant", name, value))
        return None

    def statement(self, items):
        """Добавить оператор в список."""
        item = items[0]
        if item is not None and not (
            isinstance(item, tuple) and item[0] == "constant"
        ):
            self.statements.append(item)
        return item

    def start(self, items):
        """Вернуть список операторов."""
        return [i for i in items if i is not None]

    def _resolve(self, value):
        """Разрешить имя в значение константы."""
        if isinstance(value, str):
            if value not in self.constants:
                raise TranslationError(
                    f"Неизвестная константа: {value}"
                )
            return self.constants[value]
        return value


def parse_config(text: str):
    """Разобрать текст конфигурации и вернуть список операторов."""
    grammar = GRAMMAR_PATH.read_text(encoding="utf-8")
    parser = Lark(grammar, parser="lalr", start="start")
    try:
        tree = parser.parse(text)
        transformer = ConfigTransformer()
        transformer.transform(tree)
    except VisitError as error:
        raise TranslationError(str(error.orig_exc)) from error
    except LarkError as error:
        raise TranslationError(
            f"Синтаксическая ошибка: {error}"
        ) from error
    return transformer.statements


def value_to_xml(parent, value):
    """Добавить значение в XML-элемент."""
    if isinstance(value, list):
        array_elem = ET.SubElement(parent, "array")
        for item in value:
            value_to_xml(array_elem, item)
    else:
        number_elem = ET.SubElement(parent, "number")
        number_elem.text = str(value)


def to_xml(statements) -> str:
    """Сформировать XML-строку из списка операторов."""
    root = ET.Element("config")
    for stmt in statements:
        if isinstance(stmt, tuple) and stmt[0] == "constant":
            const_elem = ET.SubElement(root, "constant", name=stmt[1])
            value_to_xml(const_elem, stmt[2])
        else:
            value_to_xml(root, stmt)
    return ET.tostring(root, encoding="unicode")


def translate_file(input_path: str) -> str:
    """Прочитать файл и вернуть XML-строку."""
    text = Path(input_path).read_text(encoding="utf-8")
    statements = parse_config(text)
    return to_xml(statements)