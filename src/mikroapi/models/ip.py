from typing import Literal

from .base import MikrotikBaseModel
from pydantic import Field

class IPFirewallAddressListEntry(MikrotikBaseModel):
    id: str = Field(alias='.id')
    address: str
    list: str
    comment: str | None = None
    disabled: bool
    dynamic: bool
    creation_time: str

class IPFirewallRule(MikrotikBaseModel):
    id: str = Field(alias='.id')
    action: str | None = None
    chain: str
    disabled: bool | None = None
    dynamic: bool
    invalid: bool | None = None
    bytes: int
    comment: str | None = None
    protocol: str | None = None
    dst_address: str | None = None
    dst_address_list: str | None = None
    dst_address_type: str | None = None
    src_address: str | None = None
    src_address_list: str | None = None
    src_address_type: str | None = None
    dst_port: str | None = None
    src_port: str | None = None
    connection_state: str | None = None
    connection_nat_state: str | None = None
    in_interface: str | None = None
    in_interface_list: str | None = None
    out_interface: str | None = None
    out_interface_list: str | None = None
    routing_mark: str | None = None

class IPCloud(MikrotikBaseModel):
    ddns_enabled: Literal['auto', 'yes'] = 'auto'
    ddns_update_interval: str = 'none'
    update_time: bool = True
    back_to_home_vpn: str = 'revoked-and-disabled'
    public_address: str | None = None
    public_address_ipv6: str | None = None
    dns_name: str | None = None
    status: str | None = None
    warning: str | None = None
