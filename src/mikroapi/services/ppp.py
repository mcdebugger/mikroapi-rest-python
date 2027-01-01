from ..client import AsyncMikrotikRESTAPIClient
from ..models.ppp import PPPActiveSession
from .base import BaseService, CollectionService


class PPPService(BaseService):
    @property
    def active(self) -> CollectionService[PPPActiveSession]:
        return CollectionService(self.api, 'ppp/active', PPPActiveSession)
