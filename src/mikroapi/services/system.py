import logging
from typing import Any

import httpx

from .base import BaseService, CollectionService, SingleItemService, build_payload
from ..client import AsyncMikrotikRESTAPIClient
from ..models.system import SystemIdentity, SystemPackage, SystemPackageUpdate
from ..models.system import SystemResource, SystemRouterBoard
from ..models.system import SystemScript

logger = logging.getLogger(__name__)


_DISCONNECT_ERRORS = (
    httpx.ReadTimeout,
    httpx.ReadError,
    httpx.WriteError,
    httpx.RemoteProtocolError,
)


async def _command_ignoring_disconnect(
    api: AsyncMikrotikRESTAPIClient,
    endpoint: str,
    timeout: float | None = None,
) -> None:
    """POST a command whose response may never arrive (the router reboots).

    Only errors that happen after the connection to the router was established
    count as success: RouterOS drops the TCP connection mid-request when it
    reboots. Failures to reach the router at all (`ConnectError`,
    `ConnectTimeout`, `PoolTimeout`) still raise.
    """
    try:
        await api.command(endpoint, {}, timeout=timeout)
    except _DISCONNECT_ERRORS:
        logger.debug('Connection dropped during %s (router is rebooting)', endpoint)


class SystemPackageUpdateService(SingleItemService[SystemPackageUpdate]):
    """`/system/package/update` — update settings and the upgrade commands."""

    def __init__(self, api: AsyncMikrotikRESTAPIClient):
        super().__init__(api, 'system/package/update', SystemPackageUpdate)

    async def set(self, **changes: Any) -> SystemPackageUpdate:
        """Change the update settings through RouterOS's `set` command.

        `/system/package/update` does not take a PATCH: RouterOS answers
        `400 missing or invalid resource identifier`. The menu only exposes its
        `set` action, so the change is POSTed to `.../set` and the state re-read.
        """
        await self.api.command(
            f'{self.endpoint}/set', build_payload(changes, true='yes', false='no')
        )
        return await self.get()

    async def _run_and_refresh(
        self, action: str, timeout: float | None = None
    ) -> SystemPackageUpdate:
        await self.api.command(f'{self.endpoint}/{action}', {}, timeout=timeout)
        return await self.get()

    async def check_for_updates(self, timeout: float | None = None) -> SystemPackageUpdate:
        """`check-for-updates`; returns the state reported by the router.

        The router caps a REST command at ~60 s; pass `timeout=65` to wait for
        its own answer instead of the 30 s client default.
        """
        return await self._run_and_refresh('check-for-updates', timeout)

    async def download(self, timeout: float | None = None) -> SystemPackageUpdate:
        """Download packages without installing; reboot manually afterwards."""
        return await self._run_and_refresh('download', timeout)

    async def cancel(self, timeout: float | None = None) -> SystemPackageUpdate:
        """Cancel an ongoing check/download."""
        return await self._run_and_refresh('cancel', timeout)

    async def install(self, timeout: float | None = None) -> None:
        """Download and install packages; the router reboots by itself.

        Returns when the router acknowledges the command, drops the connection,
        or the client read timeout expires (all treated as success). There is
        no state to read back afterwards. With the default timeout the call
        returns after ~30 s even if the router is still downloading; pass
        `timeout=65` to wait for the router's own answer.
        """
        await _command_ignoring_disconnect(
            self.api, f'{self.endpoint}/install', timeout
        )

class SystemPackageService(CollectionService[SystemPackage]):
    def __init__(self, api: AsyncMikrotikRESTAPIClient):
        super().__init__(api, 'system/package', SystemPackage)
    
    @property
    def update(self) -> SystemPackageUpdateService:
        return SystemPackageUpdateService(self.api)

class SystemScriptService(CollectionService[SystemScript]):
    def __init__(self, api: AsyncMikrotikRESTAPIClient):
        super().__init__(api, 'system/script', SystemScript)
    
    async def run(self, id: str | None = None, name: str | None = None) -> str:
        if id is None and name is None:
            raise ValueError('Either id or name must be provided')
        params = {'.id': id} if id is not None else {'name': name} if name is not None else {}
        
        response = await self.api.client.post(
            f'{self.api.base_url}/system/script/run',
            json=params
        )
        return self.api._handle_response(response)

class SystemRouterBoardService(SingleItemService[SystemRouterBoard]):
    def __init__(self, api: AsyncMikrotikRESTAPIClient):
        super().__init__(api, 'system/routerboard', SystemRouterBoard)

    async def upgrade(self) -> None:
        """Stage the RouterBOOT upgrade; it is applied on the next reboot."""
        await self.api.command(f'{self.endpoint}/upgrade', {})


class SystemService(BaseService):
    @property
    def identity(self) -> SingleItemService[SystemIdentity]:
        return SingleItemService(self.api, 'system/identity', SystemIdentity)

    @property
    def package(self) -> SystemPackageService:
        return SystemPackageService(self.api)
    
    @property
    def resource(self) -> SingleItemService[SystemResource]:
        return SingleItemService(self.api, 'system/resource', SystemResource)

    @property
    def routerboard(self) -> SystemRouterBoardService:
        return SystemRouterBoardService(self.api)

    @property
    def script(self) -> SystemScriptService:
        return SystemScriptService(self.api)

    async def reboot(self, timeout: float | None = None) -> None:
        """Reboot the router; returns even though the connection is dropped."""
        await _command_ignoring_disconnect(self.api, 'system/reboot', timeout)
