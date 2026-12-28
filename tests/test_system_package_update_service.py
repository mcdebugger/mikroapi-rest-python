import asyncio
import json

import httpx
import pytest

from mikroapi import AsyncMikrotikRESTAPI
from mikroapi.exceptions import MikrotikAPIError

UPDATE_PAYLOAD = {
    'channel': 'stable',
    'installed-version': '7.20.1',
    'status': 'System is already up to date',
    'latest-version': '7.20.1',
}


def _api(handler):
    return AsyncMikrotikRESTAPI(
        host='192.0.2.1', username='u', password='***',
        transport=httpx.MockTransport(handler),
    )


def test_package_update_get():
    def handler(request):
        assert request.method == 'GET'
        assert request.url.path == '/rest/system/package/update'
        return httpx.Response(200, json=UPDATE_PAYLOAD)

    async def scenario():
        async with _api(handler) as api:
            return await api.system.package.update.get()

    update = asyncio.run(scenario())
    assert update.channel == 'stable'
    assert update.status == 'System is already up to date'
    assert update.latest_version == '7.20.1'


def test_package_update_set_posts_the_set_action_with_kebab_keys_and_yes_no():
    seen = {}

    def handler(request):
        if request.method == 'POST':
            seen['method'] = request.method
            seen['path'] = request.url.path
            seen['body'] = json.loads(request.content)
            return httpx.Response(200, json=[])
        assert request.method == 'GET'
        assert request.url.path == '/rest/system/package/update'
        return httpx.Response(200, json={
            **UPDATE_PAYLOAD,
            'channel': 'long-term',
            'check-certificate': 'yes',
        })

    async def scenario():
        async with _api(handler) as api:
            return await api.system.package.update.set(
                channel='long-term', check_certificate=True,
            )

    update = asyncio.run(scenario())
    assert seen == {
        'method': 'POST',
        'path': '/rest/system/package/update/set',
        'body': {'channel': 'long-term', 'check-certificate': 'yes'},
    }
    assert update.channel == 'long-term'


def test_package_update_set_returns_the_refetched_state():
    def handler(request):
        if request.method == 'POST':
            assert request.url.path == '/rest/system/package/update/set'
            return httpx.Response(200, json=[])
        if request.method == 'GET':
            assert request.url.path == '/rest/system/package/update'
            return httpx.Response(200, json={**UPDATE_PAYLOAD, 'channel': 'testing'})
        raise AssertionError(f'unexpected {request.method} {request.url}')

    async def scenario():
        async with _api(handler) as api:
            return await api.system.package.update.set(channel='testing')

    assert asyncio.run(scenario()).channel == 'testing'


def _record_post(path, result_payload):
    """Handler that records the POST path and serves `result_payload` on GET."""
    seen = {}

    def handler(request):
        if request.method == 'POST':
            seen['method'] = 'POST'
            seen['path'] = request.url.path
            seen['body'] = json.loads(request.content)
            return httpx.Response(200, json={})
        if request.method == 'GET':
            assert request.url.path == '/rest/system/package/update'
            return httpx.Response(200, json=result_payload)
        raise AssertionError(f'unexpected {request.method} {request.url}')

    return seen, handler


def test_package_update_check_for_updates():
    seen, handler = _record_post(
        'check-for-updates',
        {**UPDATE_PAYLOAD, 'status': 'New version is available',
         'latest-version': '7.20.2'},
    )

    async def scenario():
        async with _api(handler) as api:
            return await api.system.package.update.check_for_updates()

    update = asyncio.run(scenario())
    assert seen == {
        'method': 'POST',
        'path': '/rest/system/package/update/check-for-updates',
        'body': {},
    }
    assert update.status == 'New version is available'
    assert update.latest_version == '7.20.2'


def test_package_update_download():
    seen, handler = _record_post(
        'download',
        {**UPDATE_PAYLOAD, 'status': 'Downloaded, please reboot router to upgrade it'},
    )

    async def scenario():
        async with _api(handler) as api:
            return await api.system.package.update.download()

    update = asyncio.run(scenario())
    assert seen['path'] == '/rest/system/package/update/download'
    assert update.status == 'Downloaded, please reboot router to upgrade it'


def test_package_update_cancel():
    seen, handler = _record_post('cancel', {**UPDATE_PAYLOAD, 'status': 'canceled'})

    async def scenario():
        async with _api(handler) as api:
            return await api.system.package.update.cancel()

    update = asyncio.run(scenario())
    assert seen['path'] == '/rest/system/package/update/cancel'
    assert update.status == 'canceled'


def test_package_update_check_for_updates_forwards_timeout():
    seen = {}

    def handler(request):
        if request.method == 'POST':
            seen['timeout'] = request.extensions['timeout']
            return httpx.Response(200, json={})
        return httpx.Response(200, json=UPDATE_PAYLOAD)

    async def scenario():
        async with _api(handler) as api:
            return await api.system.package.update.check_for_updates(timeout=65)

    asyncio.run(scenario())
    assert seen['timeout']['read'] == 65.0


def test_package_update_install_survives_disconnect():
    seen = {}

    def handler(request):
        assert request.method == 'POST'
        seen['path'] = request.url.path
        # RouterOS reboots and closes the socket before sending a response.
        raise httpx.RemoteProtocolError(
            'Server disconnected without sending a response.'
        )

    async def scenario():
        async with _api(handler) as api:
            return await api.system.package.update.install()

    assert asyncio.run(scenario()) is None
    assert seen['path'] == '/rest/system/package/update/install'


def test_package_update_install_survives_read_timeout():
    """A slow install hits the 30 s read timeout before the router drops us."""
    seen = {}

    def handler(request):
        seen['path'] = request.url.path
        raise httpx.ReadTimeout('timed out waiting for the response')

    async def scenario():
        async with _api(handler) as api:
            return await api.system.package.update.install()

    assert asyncio.run(scenario()) is None
    assert seen['path'] == '/rest/system/package/update/install'


def test_package_update_install_returns_none_on_ok_response():
    def handler(request):
        assert request.url.path == '/rest/system/package/update/install'
        return httpx.Response(200, json={})

    async def scenario():
        async with _api(handler) as api:
            return await api.system.package.update.install()

    assert asyncio.run(scenario()) is None


def test_package_update_install_raises_on_router_error():
    def handler(request):
        return httpx.Response(400, json={
            'error': 400, 'message': 'Bad Request', 'detail': 'no such command',
        })

    async def scenario():
        async with _api(handler) as api:
            await api.system.package.update.install()

    with pytest.raises(MikrotikAPIError) as exc_info:
        asyncio.run(scenario())
    assert exc_info.value.detail == 'no such command'


def test_system_reboot_survives_disconnect():
    seen = {}

    def handler(request):
        assert request.method == 'POST'
        seen['path'] = request.url.path
        raise httpx.ReadError('connection reset by peer')

    async def scenario():
        async with _api(handler) as api:
            return await api.system.reboot()

    assert asyncio.run(scenario()) is None
    assert seen['path'] == '/rest/system/reboot'


def test_package_update_install_raises_when_router_unreachable():
    def handler(request):
        raise httpx.ConnectError('connection refused')

    async def scenario():
        async with _api(handler) as api:
            await api.system.package.update.install()

    with pytest.raises(httpx.ConnectError):
        asyncio.run(scenario())


def test_system_reboot_raises_when_router_unreachable():
    def handler(request):
        raise httpx.ConnectTimeout('timed out connecting')

    async def scenario():
        async with _api(handler) as api:
            await api.system.reboot()

    with pytest.raises(httpx.ConnectTimeout):
        asyncio.run(scenario())


def test_package_update_install_forwards_timeout():
    seen = {}

    def handler(request):
        seen['timeout'] = request.extensions['timeout']
        raise httpx.ReadTimeout('timed out waiting for the response')

    async def scenario():
        async with _api(handler) as api:
            return await api.system.package.update.install(timeout=65)

    assert asyncio.run(scenario()) is None
    assert seen['timeout']['read'] == 65.0
