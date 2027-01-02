import asyncio

import httpx

from mikroapi import AsyncMikrotikRESTAPI
from mikroapi.models.ip import IPFirewallAddressListEntry


def _api(handler):
    return AsyncMikrotikRESTAPI(
        host='192.0.2.1', username='u', password='***',
        transport=httpx.MockTransport(handler),
    )


def test_collection_remove_sends_delete():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen['method'] = request.method
        seen['path'] = request.url.path
        return httpx.Response(204)

    async def scenario():
        async with _api(handler) as api:
            return await api.ip.firewall.address_list.remove('*18')

    assert asyncio.run(scenario()) is None
    assert seen == {'method': 'DELETE', 'path': '/rest/ip/firewall/address-list/*18'}


def test_collection_remove_accepts_model_instance():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen['method'] = request.method
        seen['path'] = request.url.path
        return httpx.Response(204)

    async def scenario():
        async with _api(handler) as api:
            entry = IPFirewallAddressListEntry(
                id='*1A', address='10.0.0.5', list='blocked',
                disabled=False, dynamic=False, creation_time='1d',
            )
            return await api.ip.firewall.address_list.remove(entry)

    assert asyncio.run(scenario()) is None
    assert seen == {'method': 'DELETE', 'path': '/rest/ip/firewall/address-list/*1A'}
