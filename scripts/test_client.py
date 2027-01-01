#!/usr/bin/env ptpython -i
import asyncio
import os
from dotenv import load_dotenv
from ptpython.repl import embed
from mikroapi import AsyncMikrotikRESTAPI

load_dotenv()

# Get Mikrotik connection details from environment variables
host = os.getenv('MIKROTIK_HOST')
port = os.getenv('MIKROTIK_PORT')
user = os.getenv('MIKROTIK_USER')
password = os.getenv('MIKROTIK_PASSWORD')

# Create an API client instance
client = AsyncMikrotikRESTAPI(
    host=host,
    port=port,
    username=user,
    password=password
)

async def main():
    async with client as api:
        # Await for interactive Python shell input
        print('To test the client type "await api." and press Tab key for auto-complete')
        await embed(globals(), locals(), return_asyncio_coroutine=True, patch_stdout=True)

if __name__ == '__main__':
    asyncio.run(main())
