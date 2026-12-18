from typing import Any

from ..client import AsyncMikrotikRESTAPIClient
from ..models.ip import IPCloud, IPFirewallAddressListEntry, IPFirewallRule
from .base import BaseService, CollectionService, SingleItemService

class IPFirewallService(BaseService):
    @property
    def address_list(self):
        return CollectionService(self.api, 'ip/firewall/address-list', IPFirewallAddressListEntry)
    
    @property
    def filter(self):
        return CollectionService(self.api, 'ip/firewall/filter', IPFirewallRule)
    
    @property
    def mangle(self):
        return CollectionService(self.api, 'ip/firewall/mangle', IPFirewallRule)
    
    @property
    def nat(self):
        return CollectionService(self.api, 'ip/firewall/nat', IPFirewallRule)
    
    @property
    def raw(self):
        return CollectionService(self.api, 'ip/firewall/raw', IPFirewallRule)
    
class IPCloudService(SingleItemService[IPCloud]):
    def __init__(self, api: AsyncMikrotikRESTAPIClient):
        super().__init__(api, 'ip/cloud', IPCloud)

    async def set(self, **changes: Any) -> IPCloud:
        payload: dict[str, Any] = {}
        for key, value in changes.items():
            if isinstance(value, bool):
                value = 'true' if value else 'false'
            payload[key.replace('_', '-')] = value
        data = await self.api.set(self.endpoint, payload)
        if isinstance(data, dict) and data:
            return self.model(**data)
        return await self.get()

    async def force_update(self) -> None:
        await self.api.command(f'{self.endpoint}/force-update', {})


class IPService(BaseService):
    @property
    def firewall(self) -> IPFirewallService:
        return IPFirewallService(self.api)

    @property
    def cloud(self) -> IPCloudService:
        return IPCloudService(self.api)
