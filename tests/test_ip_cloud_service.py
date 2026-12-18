import asyncio
import json

import httpx

from mikroapi import AsyncMikrotikRESTAPI

REAL_PAYLOAD = {
    'back-to-home-vpn': 'revoked-and-disabled',
    'ddns-enabled': 'yes',
    'ddns-update-interval': 'none',
    'dns-name': 'example.sn.mynetname.net',
    'public-address': '1.2.3.4',
    'public-address-ipv6': '2001:470::1',
    'status': 'updated',
    'update-time': 'true',
}


def _api(handler):
    return AsyncMikrotikRESTAPI(
        host='192.0.2.1', username='u', password='p',
        transport=httpx.MockTransport(handler),
    )


def test_ip_cloud_get():
    def handler(request):
        assert request.method == 'GET'
        assert request.url.path == '/rest/ip/cloud'
        return httpx.Response(200, json=REAL_PAYLOAD)

    async def scenario():
        async with _api(handler) as api:
            return await api.ip.cloud.get()

    cloud = asyncio.run(scenario())
    assert cloud.public_address == '1.2.3.4'
    assert cloud.dns_name == 'example.sn.mynetname.net'


def test_ip_cloud_set_sends_kebab_case_and_string_bools():
    seen = {}

    def handler(request):
        if request.method == 'PATCH':
            seen['path'] = request.url.path
            seen['body'] = json.loads(request.content)
            return httpx.Response(200, json={**REAL_PAYLOAD, 'ddns-enabled': 'yes',
                                            'update-time': 'false'})
        raise AssertionError(f'unexpected {request.method} {request.url}')

    async def scenario():
        async with _api(handler) as api:
            return await api.ip.cloud.set(ddns_enabled='yes', update_time=False)

    cloud = asyncio.run(scenario())
    assert seen == {
        'path': '/rest/ip/cloud',
        'body': {'ddns-enabled': 'yes', 'update-time': 'false'},
    }
    assert cloud.ddns_enabled == 'yes'
    assert cloud.update_time is False


def test_ip_cloud_set_refetches_when_patch_returns_empty_object():
    def handler(request):
        if request.method == 'PATCH':
            return httpx.Response(200, json={})
        if request.method == 'GET':
            return httpx.Response(200, json=REAL_PAYLOAD)
        raise AssertionError(f'unexpected {request.method} {request.url}')

    async def scenario():
        async with _api(handler) as api:
            return await api.ip.cloud.set(ddns_update_interval='1h')

    cloud = asyncio.run(scenario())
    assert cloud.public_address == '1.2.3.4'


def test_ip_cloud_force_update():
    seen = {}

    def handler(request):
        seen['method'] = request.method
        seen['path'] = request.url.path
        return httpx.Response(200, json={})

    async def scenario():
        async with _api(handler) as api:
            return await api.ip.cloud.force_update()

    assert asyncio.run(scenario()) is None
    assert seen == {'method': 'POST', 'path': '/rest/ip/cloud/force-update'}
