import logging
from typing import Any

import httpx

from .base import BaseService, CollectionService, SingleItemService, build_payload
from ..client import AsyncMikrotikRESTAPIClient
from ..models.system import SystemIdentity, SystemPackage, SystemPackageUpdate
from ..models.system import SystemResource, SystemRouterBoard
from ..models.system import SystemScript

logger = logging.getLogger(__name__)

class SystemPackageUpdateService(SingleItemService[SystemPackageUpdate]):
    """`/system/package/update` — update settings and the upgrade commands."""

    def __init__(self, api: AsyncMikrotikRESTAPIClient):
        super().__init__(api, 'system/package/update', SystemPackageUpdate)

    async def set(self, **changes: Any) -> SystemPackageUpdate:
        data = await self.api.set(
            self.endpoint, build_payload(changes, true='yes', false='no')
        )
        if isinstance(data, dict) and data:
            return self.model(**data)
        return await self.get()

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
    def routerboard(self) -> SingleItemService[SystemRouterBoard]:
        return SingleItemService(self.api, 'system/routerboard', SystemRouterBoard)

    @property
    def script(self) -> SystemScriptService:
        return SystemScriptService(self.api)
