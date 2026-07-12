import asyncio
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from jose import JWTError, jwt

from ..deps import ALGORITHM, SECRET_KEY
from ..sse_manager import PUBLIC_CHALLENGES_CHANNEL, sse_manager

router = APIRouter(tags=["live-sync"])


async def get_current_user_from_query(token: str = Query(...)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError as exc:
        raise HTTPException(status_code=401, detail="Invalid token") from exc

    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")
    return payload


@router.get("/events")
async def events_stream(request: Request, user: Annotated[dict, Depends(get_current_user_from_query)]):
    channels = [str(user["user_id"]), PUBLIC_CHALLENGES_CHANNEL]
    queue = sse_manager.subscribe_many(channels)

    async def event_generator():
        try:
            while True:
                if await request.is_disconnected():
                    break
                try:
                    message = await asyncio.wait_for(queue.get(), timeout=1)
                except asyncio.TimeoutError:
                    continue

                yield f"event: {message['event']}\ndata: {message['data']}\n\n"
        finally:
            sse_manager.unsubscribe_many(channels, queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
