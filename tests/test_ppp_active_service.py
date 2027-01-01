import asyncio

import httpx

from mikroapi import AsyncMikrotikRESTAPI
from mikroapi.models.ppp import PPPActiveSession
from mikroapi.services import PPPService
from mikroapi.services.base import CollectionService

ACTIVE_PAYLOAD = [
    {
        '.id': '*1',
        'name': 'maksim',
        'service': 'pppoe',
        'caller-id': 'AA:BB:CC:DD:EE:FF',
        'address': '10.10.0.5',
        'uptime': '2h15m30s',
        'encoding': 'MPPE 128',
    },
    {
        '.id': '*2',
        'name': 'vpnuser',
        'service': 'l2tp',
        'caller-id': '203.0.113.7',
        'address': '10.20.0.2',
        'uptime': '5m',
    },
]


def _api(handler):
    return AsyncMikrotikRESTAPI(
        host='192.0.2.1', username='u', password='***',
        transport=httpx.MockTransport(handler),
    )


def test_ppp_active_all_returns_typed_sessions():
    seen = {}

    def handler(request):
        seen['method'] = request.method
        seen['path'] = request.url.path
        return httpx.Response(200, json=ACTIVE_PAYLOAD)

    async def scenario():
        async with _api(handler) as api:
            return await api.ppp.active.all()

    sessions = asyncio.run(scenario())

    assert seen == {'method': 'GET', 'path': '/rest/ppp/active'}
    assert all(isinstance(s, PPPActiveSession) for s in sessions)
    assert [s.name for s in sessions] == ['maksim', 'vpnuser']
    assert sessions[0].caller_id == 'AA:BB:CC:DD:EE:FF'
    assert sessions[1].caller_id == '203.0.113.7'


def test_ppp_active_filter_sends_query_params():
    seen = {}

    def handler(request):
        seen['method'] = request.method
        seen['path'] = request.url.path
        seen['query'] = dict(request.url.params)
        return httpx.Response(200, json=[ACTIVE_PAYLOAD[0]])

    async def scenario():
        async with _api(handler) as api:
            return await api.ppp.active.filter(name='maksim')

    sessions = asyncio.run(scenario())

    assert seen == {'method': 'GET', 'path': '/rest/ppp/active', 'query': {'name': 'maksim'}}
    assert len(sessions) == 1
    assert sessions[0].name == 'maksim'


def test_ppp_service_active_is_a_collection_service():
    service = PPPService(api=None)

    collection = service.active

    assert isinstance(collection, CollectionService)
    assert collection.endpoint == 'ppp/active'
    assert collection.model is PPPActiveSession


def test_ppp_active_all_empty_list():
    async def scenario():
        async with _api(lambda request: httpx.Response(200, json=[])) as api:
            return await api.ppp.active.all()

    assert asyncio.run(scenario()) == []
