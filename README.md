# mikroapi-rest

This is simple library to provide REST API client to access Mikrotik RouterOS devices

### IP cloud (public IP, DDNS name)

```python
from mikroapi import AsyncMikrotikRESTAPI

async with AsyncMikrotikRESTAPI(host="192.0.2.1", username="api", password="***") as api:
    cloud = await api.ip.cloud.get()
    print(cloud.public_address, cloud.dns_name)

    await api.ip.cloud.set(ddns_enabled="yes")
    await api.ip.cloud.force_update()
```