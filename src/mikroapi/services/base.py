from collections.abc import Iterable
from typing import Any, TypeVar, Generic
from ..client import AsyncMikrotikRESTAPIClient
from ..models.base import MikrotikBaseModel

M = TypeVar('M', bound='MikrotikBaseModel')

class BaseService:
    def __init__(self, api: AsyncMikrotikRESTAPIClient):
        self.api = api

class CollectionService(BaseService, Generic[M]):
    def __init__(self, api: AsyncMikrotikRESTAPIClient, endpoint: str, model: type[M]):
        super().__init__(api)
        self.endpoint = endpoint
        self.model = model
    
    async def add(self, **kwargs) -> M:
        data = await self.api.add(self.endpoint, kwargs)
        return self.model(**data)
    
    async def all(self) -> list[M]:
        data = await self.api.get_list(self.endpoint)
        return [self.model(**item) for item in data]
    
    async def filter(self, **kwargs) -> list[M]:
        data = await self.api.get_list(self.endpoint, filters=kwargs)
        return [self.model(**item) for item in data]
    
    async def get(self, id: str) -> M:
        data = await self.api.get_item(f'{self.endpoint}/{id}')
        return self.model(**data)

    @staticmethod
    def _resolve_id(item) -> str:
        return item if isinstance(item, str) else item.id

    async def remove(self, item) -> None:
        await self.api.remove(self.endpoint, self._resolve_id(item))

    async def remove_many(self, items: Iterable[str | M]) -> None:
        """Delete several records in one request. All-or-nothing: if any id
        is invalid the router rejects the whole request (MikrotikAPIError
        400) and nothing is removed."""
        await self.api.remove_many(
            self.endpoint, [self._resolve_id(item) for item in items]
        )

class SingleItemService(BaseService, Generic[M]):
    def __init__(self, api: AsyncMikrotikRESTAPIClient, endpoint: str, model: type[M]):
        super().__init__(api)
        self.endpoint = endpoint
        self.model = model
        
    async def get(self) -> M:
        data = await self.api.get_item(self.endpoint)
        return self.model(**data)


def build_payload(
    changes: dict[str, Any],
    *,
    true: str = 'true',
    false: str = 'false',
) -> dict[str, Any]:
    """Turn python keyword arguments into a RouterOS JSON body.

    Underscores become dashes (`ddns_enabled` -> `ddns-enabled`) and booleans
    become RouterOS words (`true`/`false` for most menus, `yes`/`no` for others).
    """
    payload: dict[str, Any] = {}
    for key, value in changes.items():
        if isinstance(value, bool):
            value = true if value else false
        payload[key.replace('_', '-')] = value
    return payload
