import edge_tts
import asyncio
import uuid

async def text_to_speech(text: str, voice: str = "en-US-AriaNeural") -> str:
    filename = f"tts_{uuid.uuid4().hex[:8]}.mp3"
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(filename)
    return filename




    