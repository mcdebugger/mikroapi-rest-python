import asyncio
import json

import httpx
import pytest

from mikroapi.client import AsyncMikrotikRESTAPIClient
from mikroapi.exceptions import MikrotikAPIError


def test_client_set_sends_patch():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen['method'] = request.method
        seen['path'] = request.url.path
        seen['body'] = json.loads(request.content)
        return httpx.Response(200, json={'ddns-enabled': 'yes'})

    async def scenario():
        client = AsyncMikrotikRESTAPIClient(
            host='192.0.2.1', username='u', password='p',
            transport=httpx.MockTransport(handler),
        )
        async with client:
            return await client.set('ip/cloud', {'ddns-enabled': 'yes'})

    result = asyncio.run(scenario())

    assert result == {'ddns-enabled': 'yes'}
    assert seen == {
        'method': 'PATCH',
        'path': '/rest/ip/cloud',
        'body': {'ddns-enabled': 'yes'},
    }


def test_client_set_raises_on_router_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(400, json={'error': 400, 'message': 'Bad Request',
                                         'detail': 'no such command'})

    async def scenario():
        client = AsyncMikrotikRESTAPIClient(
            host='192.0.2.1', username='u', password='p',
            transport=httpx.MockTransport(handler),
        )
        async with client:
            await client.set('ip/cloud', {'ddns-enabled': 'yes'})

    with pytest.raises(MikrotikAPIError) as exc_info:
        asyncio.run(scenario())
    assert exc_info.value.error == 400
    assert exc_info.value.detail == 'no such command'


def test_client_command_posts_json():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen['method'] = request.method
        seen['path'] = request.url.path
        return httpx.Response(200, json={})

    async def scenario():
        client = AsyncMikrotikRESTAPIClient(
            host='192.0.2.1', username='u', password='p',
            transport=httpx.MockTransport(handler),
        )
        async with client:
            return await client.command('ip/cloud/force-update', {})

    assert asyncio.run(scenario()) == {}
    assert seen == {'method': 'POST', 'path': '/rest/ip/cloud/force-update'}


def test_client_command_uses_client_default_timeout():
    seen = {}

    def handler(request):
        seen['timeout'] = request.extensions['timeout']
        return httpx.Response(200, json={})

    async def scenario():
        client = AsyncMikrotikRESTAPIClient(
            host='192.0.2.1', username='u', password='***',
            timeout=30,
            transport=httpx.MockTransport(handler),
        )
        async with client:
            return await client.command('system/package/update/check-for-updates', {})

    asyncio.run(scenario())
    assert seen['timeout']['read'] == 30.0


def test_client_command_passes_per_call_timeout():
    seen = {}

    def handler(request):
        seen['timeout'] = request.extensions['timeout']
        return httpx.Response(200, json={})

    async def scenario():
        client = AsyncMikrotikRESTAPIClient(
            host='192.0.2.1', username='u', password='***',
            transport=httpx.MockTransport(handler),
        )
        async with client:
            return await client.command(
                'system/package/update/download', {}, timeout=65,
            )

    asyncio.run(scenario())
    assert seen['timeout']['read'] == 65.0
