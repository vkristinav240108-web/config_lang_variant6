"""Тесты транслятора учебного конфигурационного языка (Вариант №6)."""

import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from translator import parse_config, to_xml, TranslationError


def test_numbers_and_comments():
    """Проверить числа и однострочные комментарии."""
    text = "% комментарий\n0x1A\n0XFF"
    xml = to_xml(parse_config(text))
    root = ET.fromstring(xml)
    values = [int(e.text) for e in root.findall("number")]
    assert values == [26, 255], values


def test_arrays_and_nesting():
    """Проверить массивы и вложенность."""
    text = "({0x1, 0x2, ({0x3, 0x4})})"
    xml = to_xml(parse_config(text))
    root = ET.fromstring(xml)
    outer = root.find("array")
    assert outer is not None
    nums = [int(e.text) for e in outer.findall("number")]
    assert nums == [1, 2]
    inner = outer.find("array")
    assert inner is not None
    inner_nums = [int(e.text) for e in inner.findall("number")]
    assert inner_nums == [3, 4]


def test_constants_and_expressions():
    """Проверить константы и все операции выражений."""
    text = (
        "var A 0x10;\n"
        "var B 0x4;\n"
        "var C 0x9;\n"
        "\\$[+ A B]\n"
        "\\$[sqrt C]\n"
        "\\$[max A B]"
    )
    xml = to_xml(parse_config(text))
    root = ET.fromstring(xml)
    consts = {
        e.attrib["name"]: int(e.find("number").text)
        for e in root.findall("constant")
    }
    assert consts == {"A": 16, "B": 4, "C": 9}, consts

    nums = [float(e.text) for e in root.findall("number")]
    assert nums[0] == 20.0
    assert math.isclose(nums[1], 3.0)
    assert nums[2] == 16.0


def test_unknown_constant_error():
    """Проверить ошибку при использовании неизвестной константы."""
    text = "\\$[+ UNKNOWN 0x1]"
    try:
        parse_config(text)
        assert False, "Ожидалась ошибка TranslationError"
    except TranslationError:
        pass


def test_syntax_error():
    """Проверить выдачу синтаксической ошибки."""
    text = "var A = 0x1;"
    try:
        parse_config(text)
        assert False, "Ожидалась синтаксическая ошибка"
    except TranslationError:
        pass


def main():
    """Запустить все тесты."""
    test_numbers_and_comments()
    test_arrays_and_nesting()
    test_constants_and_expressions()
    test_unknown_constant_error()
    test_syntax_error()
    print("OK: все тесты транслятора прошли успешно.")


if __name__ == "__main__":
    main()