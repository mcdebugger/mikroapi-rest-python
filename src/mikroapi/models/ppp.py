from pydantic import Field

from .base import MikrotikBaseModel


class PPPActiveSession(MikrotikBaseModel):
    """One row of `/ppp/active` — a currently connected PPP session."""

    # `.id` is not guaranteed in observed /ppp/active records, so keep it optional
    id: str | None = Field(default=None, alias='.id')
    name: str
    service: str
    uptime: str
    caller_id: str | None = None
    address: str | None = None
    encoding: str | None = None
    session_id: str | None = None
