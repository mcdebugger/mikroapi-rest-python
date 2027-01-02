from logging import getLogger
from typing import Any

import httpx

from .exceptions import MikrotikAPIError

logger = getLogger(__name__)

class AsyncMikrotikRESTAPIClient:
    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        port: int | None = None,
        use_https: bool = True,
        verify_ssl: bool = False,
        timeout: int = 30,
        transport: httpx.AsyncBaseTransport | None = None,
    ):
        self.base_url = f"{'https' if use_https else 'http'}://" \
                        f"{host}" \
                        f"{'' if port is None else f':{port}'}" \
                        "/rest"
        logger.debug(f'Base URL: {self.base_url}')
        self.auth = httpx.BasicAuth(username, password)
        self.verify_ssl = verify_ssl
        self.timeout = timeout
        self.transport = transport
    
    async def __aenter__(self):
        self.client = httpx.AsyncClient(
            auth=self.auth,
            verify=self.verify_ssl,
            timeout=self.timeout,
            transport=self.transport
        )
        return self
    
    async def __aexit__(self, exc_type, exc_value, traceback):
        await self.client.aclose()

    async def add(
        self,
        endpoint: str,
        data: dict[str, Any],
    ) -> dict[str, Any]:
        response = await self.client.put(
            f'{self.base_url}/{endpoint}',
            json=data,
            headers={'Content-Type': 'application/json'}
        )
        return self._handle_response(
            response
    )

    async def set(
        self,
        endpoint: str,
        data: dict[str, Any],
    ) -> dict[str, Any]:
        """Update a settings endpoint with HTTP PATCH (RouterOS `set`)."""
        response = await self.client.patch(
            f'{self.base_url}/{endpoint}',
            json=data,
            headers={'Content-Type': 'application/json'}
        )
        return self._handle_response(response)

    async def get_list(
        self,
        endpoint: str,
        proplist: list | None = None,
        filters: dict[str, str] | None = None,
    ) -> list[dict[str, Any]]:
        params = {}
        if proplist:
            params['.proplist'] = ','.join(proplist)
        if filters:
            params.update(filters)
        
        response = await self.client.get(
            f'{self.base_url}/{endpoint}',
            auth=self.auth,
            params=params
        )
        return self._handle_response(response)
    
    async def get_item(self, endpoint: str) -> dict[str, Any]:
        """
        Retrieves an item from the given endpoint.
        
        Used for endpoints that return a single item like:
        - /system/resource
        - /system/routerboard
        - /system/identity
        - /system/license

        Args:
            endpoint (str): The endpoint to query.

        Returns:
            dict[str, Any]: The item retrieved from the endpoint.

        Raises:
            MikrotikAPIError: If the item is not found or if the response data type is unexpected.
        """
        response = await self.client.get(f'{self.base_url}/{endpoint}')
        data = self._handle_response(response)
        
        if isinstance(data, list):
            if len(data) == 0:
                raise MikrotikAPIError(404, 'Item not found')
            if len(data) == 1:
                return data[0]
            else:
                return data[0]
        elif isinstance(data, dict):
            return data
        else:
            raise ValueError(f'Unexpected response data type: {type(data)}')
    
    async def command(
        self,
        endpoint: str,
        data: dict[str, Any],
        timeout: float | None = None,
    ) -> Any:
        """POST a console command.

        `timeout` overrides the client default for this request only. It is
        forwarded to httpx only when set, because httpx reads an explicit
        ``timeout=None`` as "no timeout at all".
        """
        kwargs: dict[str, Any] = {}
        if timeout is not None:
            kwargs['timeout'] = timeout
        response = await self.client.post(
            f'{self.base_url}/{endpoint}',
            json=data,
            headers={'Content-Type': 'application/json'},
            **kwargs,
        )
        return self._handle_response(response)

    async def remove(self, endpoint: str, id: str) -> None:
        """Delete one record with HTTP DELETE (RouterOS `remove`)."""
        response = await self.client.delete(f'{self.base_url}/{endpoint}/{id}')
        return self._handle_response(response)

    async def remove_many(self, endpoint: str, ids: list[str]) -> None:
        """Delete several records in one request: POST `<endpoint>/remove`
        with a comma-separated `.id` (the RouterOS multi-record form).

        All-or-nothing: if any id is invalid the router rejects the whole
        request with 400 (MikrotikAPIError, detail "invalid internal item
        number") and none of the records are removed.
        """
        if not ids:
            return None
        await self.command(f'{endpoint}/remove', {'.id': ','.join(ids)})
    
    def _handle_response(self, response: httpx.Response) -> Any:
        if response.status_code >= 400:
            error_data = response.json()
            raise MikrotikAPIError(**error_data)
        
        if response.status_code == 204:
            return None
        
        return response.json()
