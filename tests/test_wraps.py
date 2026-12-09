"""
async_cast
Copyright (c) 2021, Joaquin G. Duo

Code Licensed under MIT License. See LICENSE file.
"""
import inspect

from async_cast import also_async, also_blocking, to_async, to_async_thread, to_blocking


@also_blocking
async def async_func(num):
    """Async docstring."""
    return num


@also_async
def block_func(num):
    """Blocking docstring."""
    return num


async def async_func2(num):
    """Async docstring."""
    return num


def block_func2(num):
    """Blocking docstring."""
    return num


def test_wraps():
    # Run synchronic
    assert str(async_func).startswith('<function async_func ')
    assert str(block_func).startswith('<function block_func ')
    assert str(to_async(block_func2)).startswith('<function block_func2 ')
    assert str(to_blocking(async_func2)).startswith('<function async_func2 ')
    assert str(to_async_thread(async_func2)).startswith('<function async_func2 ')


def test_metadata_preserved():
    for func in (async_func, block_func,
                 to_async(block_func2), to_blocking(async_func2),
                 to_async_thread(async_func2)):
        assert func.__doc__ in ('Async docstring.', 'Blocking docstring.')
        assert func.__wrapped__ is not None

    assert async_func.__name__ == 'async_func'
    assert block_func.__name__ == 'block_func'
    assert to_async(block_func2).__name__ == 'block_func2'
    assert to_blocking(async_func2).__name__ == 'async_func2'
    assert to_async_thread(async_func2).__name__ == 'async_func2'

    # __wrapped__ points to the original undecorated function
    assert inspect.iscoroutinefunction(async_func.__wrapped__)
    assert not inspect.iscoroutinefunction(block_func.__wrapped__)
    assert inspect.iscoroutinefunction(to_blocking(async_func2).__wrapped__)
    assert not inspect.iscoroutinefunction(to_async(block_func2).__wrapped__)


if __name__ == '__main__':
    test_wraps()
    test_metadata_preserved()
