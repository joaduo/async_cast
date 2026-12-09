"""
async_cast
Copyright (c) 2021, Joaquin G. Duo

Code Licensed under MIT License. See LICENSE file.
"""
import asyncio

import pytest

from async_cast import _DecoratorBase, also_async, also_blocking, async_thread, thread_pool, to_async, to_async_thread, to_blocking


@also_blocking
async def async_raising(num):
    raise ValueError(f'async error {num}')


@also_async
def block_raising(num):
    raise ValueError(f'blocking error {num}')


@async_thread
async def async_thread_raising(num):
    raise ValueError(f'async_thread error {num}')


@async_thread
def block_thread_raising(num):
    raise ValueError(f'block_thread error {num}')


def test_blocking_propagates_exception():
    with pytest.raises(ValueError, match='async error 1'):
        async_raising.blocking(1)


def test_async_propagates_exception():
    async def main():
        with pytest.raises(ValueError, match='blocking error 2'):
            await block_raising.async_(2)
    asyncio.run(main())


def test_async_thread_propagates_exception():
    async def main():
        with thread_pool(2):
            with pytest.raises(ValueError, match='async_thread error 3'):
                await async_thread_raising.async_thread(3)
            with pytest.raises(ValueError, match='block_thread error 4'):
                await block_thread_raising.async_thread(4)
    asyncio.run(main())


def test_async_thread_outside_pool():
    async def main():
        with pytest.raises(AssertionError, match='pool context'):
            block_thread_raising.async_thread(5)
    asyncio.run(main())


def test_nested_thread_pools():
    with thread_pool(2) as outer:
        assert _DecoratorBase._pools_stack[-1] is outer
        with thread_pool(3) as inner:
            assert _DecoratorBase._pools_stack[-1] is inner
        assert _DecoratorBase._pools_stack[-1] is outer
    assert _DecoratorBase._pools_stack == []


def test_also_async_rejects_coroutine():
    async def coro():
        pass
    with pytest.raises(AssertionError, match='blocking function'):
        also_async(coro)


def test_also_blocking_rejects_sync_function():
    def func():
        pass
    with pytest.raises(AssertionError, match='coroutine'):
        also_blocking(func)


def test_to_async_rejects_coroutine():
    async def coro():
        pass
    with pytest.raises(AssertionError, match='blocking function'):
        to_async(coro)


def test_to_blocking_rejects_sync_function():
    def func():
        pass
    with pytest.raises(AssertionError, match='coroutine'):
        to_blocking(func)


def test_to_async_thread_rejects_non_callable():
    with pytest.raises(AssertionError, match='function'):
        to_async_thread(42)


@pytest.mark.filterwarnings('ignore:coroutine.*was never awaited:RuntimeWarning')
def test_blocking_inside_running_loop_fails():
    # Known limitation: asyncio.run() cannot run inside a running event loop
    @also_blocking
    async def async_func(num):
        return num

    async def main():
        with pytest.raises(RuntimeError, match='running event loop'):
            async_func.blocking(1)
    asyncio.run(main())


if __name__ == '__main__':
    test_blocking_propagates_exception()
    test_async_propagates_exception()
    test_async_thread_propagates_exception()
    test_async_thread_outside_pool()
    test_nested_thread_pools()
    test_also_async_rejects_coroutine()
    test_also_blocking_rejects_sync_function()
    test_to_async_rejects_coroutine()
    test_to_blocking_rejects_sync_function()
    test_to_async_thread_rejects_non_callable()
    test_blocking_inside_running_loop_fails()
