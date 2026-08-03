import types as _types
import typing as _typing


@_typing.runtime_checkable
class ModuleMember(_typing.Protocol):
    """Defines a protocol yielding the module name and qualified name of a module name."""

    __module__: str
    """The module the member is defined in."""

    __qualname__: str
    """The qualified name of the member."""


@_typing.runtime_checkable
class QualNamed(_typing.Protocol):
    """Defines a protocol yielding the qualified name provided by an object."""

    __qualname__: str
    """The qualified name of the object."""


@_typing.runtime_checkable
class Named(_typing.Protocol):
    """Defines a protocol yielding the name provided by an object."""

    __name__: str
    """The name of the object."""


def nameof(
    obj: property | ModuleMember | QualNamed | Named | _typing.Any,
    fallback: _typing.Callable[[_typing.Any], str] | None = None,
    strip_builtins: bool | _types.EllipsisType = ...,
    strip_main: bool | _types.EllipsisType = ...,
    strip_modules: _typing.Callable[[str], bool] | str | _typing.Iterable[str] | None = None,
) -> str:
    """
    Attempts to return the name of an object. For module members, this is the name of the module combined with the
    qualified name of the object. Otherwise, it is the qualified name of an object or, if that is unavailable, the name
    of the object. If that is unavailable, too, a provided fallback gets invoked or an error gets risen.

    Note that :py:func:`nameof` is applied to the objects it is provided with, i.e., it cannot be applied to parameter
    names.

    :param obj: The object whose name to retrieve.
    :param fallback: The fallback to use if the name resolution procedure is unsuccessful.
    :param strip_builtins: Set to `True` to strip the `builtins` module (e.g., `builtins.str` becomes `str`). By
        default, this parameter is `True` if `strip_modules` is `None` and `False` otherwise.
    :param strip_main: Set to `True` to strip the `__main__` module (e.g., `__main__.X` becomes `X`). By default, this
        parameter is `True` if `strip_modules` is `None` and `False` otherwise.
    :param strip_modules: Set either to a callback that defines a filter for modules to strip or to a single module or an
        iterable of modules to strip.
    :return: The name of the object.
    """

    if isinstance(obj, property):
        return nameof(
            obj.fget or obj.fset or obj.fdel,
            None if fallback is None else lambda _: fallback(obj),
            strip_builtins=strip_builtins,
            strip_main=strip_main,
            strip_modules=strip_modules,
        )

    if strip_builtins is ...:
        strip_builtins = strip_modules is None
    if strip_main is ...:
        strip_main = strip_modules is None

    strip_module_func: _typing.Callable[[str], bool] | None

    if strip_modules is None:
        strip_module_func = None
    elif callable(strip_modules):
        strip_module_func = strip_modules
    elif not isinstance(strip_modules, str) and isinstance(strip_modules, _typing.Iterable):
        s = strip_modules

        def strip_module_func(module: str) -> bool:
            return module in s
    else:
        s = strip_modules

        def strip_module_func(module: str) -> bool:
            return s == module

    module: str | None = None

    if isinstance(obj, ModuleMember):
        module = obj.__module__
        name = obj.__qualname__
    elif isinstance(obj, QualNamed):
        name = obj.__qualname__
    elif isinstance(obj, Named):
        name = obj.__name__
    elif fallback is not None:
        return fallback(obj)
    else:
        raise TypeError(f'Unsupported object type: {nameof(type(obj))}.')

    if module is not None:
        if (
            (strip_builtins and module == 'builtins')
            or (strip_main and module == '__main__')
            or (strip_module_func is not None and strip_module_func(module))
        ):
            module = None

    if module is None:
        return name
    else:
        return f'{module}.{name}'


def typename_of(
    obj: _typing.Any,
    strip_builtins: bool | _types.EllipsisType = ...,
    strip_main: bool | _types.EllipsisType = ...,
    strip_modules: _typing.Callable[[str], bool] | str | _typing.Iterable[str] | None = None,
) -> str:
    """
    Returns the name of the type of the indicated object. This is equivalent to calling :py:func:`nameof` on the type
    represented by the object.

    See :py:func:`nameof` for further information.

    :param obj: The object whose type name to return.
    :param strip_builtins: Set to `True` to strip the `builtins` module (e.g., `builtins.str` becomes `str`). By
        default, this parameter is `True` if `strip_modules` is `None` and `False` otherwise.
    :param strip_main: Set to `True` to strip the `__main__` module (e.g., `__main__.X` becomes `X`). By default, this
        parameter is `True` if `strip_modules` is `None` and `False` otherwise.
    :param strip_modules: Set either to a callback that defines a filter for modules to strip or to a single module or
        an iterable of modules to strip.
    :return: The name of the type of the object.
    """
    return nameof(type(obj), strip_builtins=strip_builtins, strip_main=strip_main, strip_modules=strip_modules)
