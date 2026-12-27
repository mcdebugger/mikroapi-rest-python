import asyncio

import httpx

from mikroapi import AsyncMikrotikRESTAPI

BOARD_PAYLOAD = {
    'board-name': 'RB4011iGS+',
    'current-firmware': '7.24.1',
    'minimum-firmware': '7.24',
    'firmware-type': 'ipq4000L',
    'minimum-version': '7.24',
    'model': 'RB4011iGS+',
    'routerboard': True,
    'serial-number': 'HEX123456',
    'upgrade-firmware': '7.25',
}


def _api(handler):
    return AsyncMikrotikRESTAPI(
        host='192.0.2.1', username='u', password='***',
        transport=httpx.MockTransport(handler),
    )


def test_routerboard_get():
    def handler(request):
        assert request.method == 'GET'
        assert request.url.path == '/rest/system/routerboard'
        return httpx.Response(200, json=BOARD_PAYLOAD)

    async def scenario():
        async with _api(handler) as api:
            return await api.system.routerboard.get()

    board = asyncio.run(scenario())
    assert board.current_firmware == '7.24.1'
    assert board.upgrade_firmware == '7.25'


def test_routerboard_upgrade_posts_command():
    seen = {}

    def handler(request):
        seen['method'] = request.method
        seen['path'] = request.url.path
        return httpx.Response(200, json={})

    async def scenario():
        async with _api(handler) as api:
            return await api.system.routerboard.upgrade()

    assert asyncio.run(scenario()) is None
    assert seen == {'method': 'POST', 'path': '/rest/system/routerboard/upgrade'}
