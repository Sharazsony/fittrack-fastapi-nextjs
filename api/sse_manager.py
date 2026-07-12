import asyncio
import json
from typing import Dict, List

PUBLIC_CHALLENGES_CHANNEL = "public_challenges"


class SSEManager:
    def __init__(self) -> None:
        self._subscribers: Dict[str, List[asyncio.Queue]] = {}

    def subscribe(self, channel: str) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue()
        self._subscribers.setdefault(channel, []).append(queue)
        return queue

    def subscribe_many(self, channels: list[str]) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue()
        for channel in channels:
            self._subscribers.setdefault(channel, []).append(queue)
        return queue

    def unsubscribe(self, channel: str, queue: asyncio.Queue) -> None:
        subscribers = self._subscribers.get(channel, [])
        if queue in subscribers:
            subscribers.remove(queue)
        if not subscribers:
            self._subscribers.pop(channel, None)

    def unsubscribe_many(self, channels: list[str], queue: asyncio.Queue) -> None:
        for channel in channels:
            self.unsubscribe(channel, queue)

    async def publish(self, channel: str, event: str, data: object) -> None:
        payload = data if isinstance(data, str) else json.dumps(data)
        for queue in list(self._subscribers.get(channel, [])):
            await queue.put({"event": event, "data": payload})


sse_manager = SSEManager()
