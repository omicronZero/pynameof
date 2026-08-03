from typing import Any

import pytest

from pynameof import nameof, typename_of


class X:
    @property
    def prop(self) -> None:
        return None


class MockNamed:
    def __init__(self, name: str) -> None:
        self.__name__ = name


class MockQualNamed:
    def __init__(self, qualname: str) -> None:
        self.__qualname__ = qualname


class MockModuleMember:
    def __init__(self, module: str, qualname: str) -> None:
        self.__module__ = module
        self.__qualname__ = qualname


def test_nameof_method() -> None:
    assert nameof(test_nameof_method) == 'test_nameof.test_nameof_method'


def test_nameof_property() -> None:
    assert nameof(X.prop) == 'test_nameof.X.prop'


def test_nameof_class() -> None:
    assert nameof(X) == 'test_nameof.X'


def test_nameof_local_class() -> None:
    class Y:
        pass

    assert nameof(Y) == 'test_nameof.test_nameof_local_class.<locals>.Y'


def test_nameof_local_method() -> None:
    def y() -> None:
        pass

    assert nameof(y) == 'test_nameof.test_nameof_local_method.<locals>.y'


@pytest.mark.parametrize('strip_main', [True, False])
def test_nameof_strip_builtins(strip_main: bool) -> None:
    assert nameof(str, strip_main=strip_main) == 'str'
    assert nameof(str, strip_builtins=False, strip_main=strip_main) == 'builtins.str'
    assert nameof(len, strip_main=strip_main) == 'len'
    assert nameof(len, strip_builtins=False, strip_main=strip_main) == 'builtins.len'


@pytest.mark.parametrize('strip_builtins', [True, False])
def test_nameof_strip_main(strip_builtins: bool) -> None:
    obj = MockModuleMember('__main__', 'Z')

    assert nameof(obj, strip_builtins=strip_builtins) == 'Z'
    assert nameof(obj, strip_main=False, strip_builtins=strip_builtins) == '__main__.Z'


@pytest.mark.parametrize('strip_main', [True, False])
@pytest.mark.parametrize('strip_builtins', [True, False])
def test_nameof_fallback(strip_builtins: bool, strip_main: bool) -> None:
    assert nameof(1, str, strip_builtins=strip_builtins, strip_main=strip_main) == '1'
    assert nameof('__main__.X', str, strip_builtins=strip_builtins, strip_main=strip_main) == '__main__.X'
    assert nameof('builtins.X', str, strip_builtins=strip_builtins, strip_main=strip_main) == 'builtins.X'


def test_nameof_strip_modules() -> None:
    def strip(module: str) -> bool:
        return module == X.__module__

    assert nameof(str, strip_modules=strip) == 'builtins.str'
    assert nameof(str, strip_builtins=True, strip_modules=strip) == 'str'
    assert nameof(X, strip_modules=strip) == 'X'
    assert nameof(MockModuleMember('__main__', 'Y'), strip_modules=strip) == '__main__.Y'


@pytest.mark.parametrize('obj', [1, 's', X()])
@pytest.mark.parametrize('strip_main', [True, False])
@pytest.mark.parametrize('strip_builtins', [True, False])
def test_typename_of(obj: Any, strip_builtins: bool, strip_main: bool) -> None:
    assert typename_of(obj, strip_builtins=strip_builtins, strip_main=strip_main) == nameof(
        type(obj), strip_builtins=strip_builtins, strip_main=strip_main
    )


def test_typename_of_strip_modules() -> None:
    def strip(module: str) -> bool:
        return module == X.__module__

    assert typename_of(X(), strip_modules=strip) == 'X'
    assert typename_of(1, strip_modules=strip) == 'builtins.int'
