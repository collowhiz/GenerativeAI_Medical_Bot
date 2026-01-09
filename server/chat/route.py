from fastapi import APIRouter, HTTPException, Depends, Body
from ..config.db import chat_collection
from ..auth.route import authenticate
from ..diagnosis.query import llm 
import time
import asyncio

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/respond")
async def chat_respond(message: str = Body(...), user=Depends(authenticate)):
    # Call LLM in a thread
    bot = await asyncio.to_thread(llm.invoke, message)

    # Persist chat
    chat_collection.insert_one({
        "username": user["username"],
        "user_message": message,
        "bot_response": bot.content,
        "timestamp": time.time()
    })

    return {"reply": bot.content}
