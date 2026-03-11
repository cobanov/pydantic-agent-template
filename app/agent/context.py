from dataclasses import dataclass

import httpx
from sqlalchemy.ext.asyncio import AsyncSession


@dataclass
class AgentDeps:
    http_client: httpx.AsyncClient
    db: AsyncSession
