import asyncio
import json

import httpx

from mikroapi import AsyncMikrotikRESTAPI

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


def test_package_update_set_sends_patch_with_kebab_keys_and_yes_no():
    seen = {}

    def handler(request):
        assert request.method == 'PATCH'
        seen['path'] = request.url.path
        seen['body'] = json.loads(request.content)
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
        'path': '/rest/system/package/update',
        'body': {'channel': 'long-term', 'check-certificate': 'yes'},
    }
    assert update.channel == 'long-term'


def test_package_update_set_refetches_when_patch_returns_empty_object():
    def handler(request):
        if request.method == 'PATCH':
            return httpx.Response(200, json={})
        if request.method == 'GET':
            return httpx.Response(200, json={**UPDATE_PAYLOAD, 'channel': 'testing'})
        raise AssertionError(f'unexpected {request.method} {request.url}')

    async def scenario():
        async with _api(handler) as api:
            return await api.system.package.update.set(channel='testing')

    assert asyncio.run(scenario()).channel == 'testing'
