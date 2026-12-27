from pydantic import AliasChoices, Field
from .base import MikrotikBaseModel

class SystemIdentity(MikrotikBaseModel):
    name: str

class SystemPackage(MikrotikBaseModel):
    id: str = Field(alias='.id')
    available: bool
    build_time: str
    disabled: bool
    name: str
    scheduled: str
    size: int
    version: str

class SystemPackageUpdate(MikrotikBaseModel):
    channel: str
    installed_version: str
    status: str | None = None
    latest_version: str | None = None

class SystemResource(MikrotikBaseModel):
    architecture_name: str
    board_name: str
    build_time: str
    cpu: str
    cpu_count: int
    cpu_frequency: int
    cpu_load: int
    free_hdd_space: int
    free_memory: int
    minimum_version: str | None = Field(
        default=None,
        validation_alias=AliasChoices('minimum-version', 'factory-software', 'factory_software'),
        serialization_alias='minimum-version',
    )
    platform: str
    total_hdd_space: int
    total_memory: int
    uptime: str
    version: str
    write_sect_since_reboot: int
    write_sect_total: int

    @property
    def factory_software(self) -> str | None:
        """Deprecated: pre-7.24 name of `minimum_version`."""
        return self.minimum_version

class SystemRouterBoard(MikrotikBaseModel):
    board_name: str | None = None
    current_firmware: str
    minimum_firmware: str = Field(
        validation_alias=AliasChoices('minimum-firmware', 'factory-firmware', 'factory_firmware'),
        serialization_alias='minimum-firmware',
    )
    firmware_type: str
    minimum_version: str | None = Field(
        default=None,
        validation_alias=AliasChoices('minimum-version', 'factory-software'),
        serialization_alias='minimum-version',
    )
    model: str
    routerboard: bool
    serial_number: str
    upgrade_firmware: str

    @property
    def factory_firmware(self) -> str:
        """Deprecated: pre-7.24 name of `minimum_firmware`."""
        return self.minimum_firmware

class SystemScript(MikrotikBaseModel):
    id: str = Field(alias='.id')
    name: str
    owner: str
    policy: str
    dont_require_permissions: bool
    invalid: bool
    run_count: int
    last_started: str
