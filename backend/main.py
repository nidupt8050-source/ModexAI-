from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware

import uvicorn
import io
from PIL import Image
import asyncio

from vision.clothing_detection import detect_clothing
from vision.color_detection import extract_dominant_colors
from fashion.outfit_scoring import calculate_outfit_score
from ai.fashion_assistant import generate_roast_and_advice
from voice.text_to_speech import text_to_speech
from voice.speech_to_text import transcribe_audio  # we'll create this


app = FastAPI(title="Modex API")

# Add this CORS block
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # allows all origins (including React)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/analyze")
async def analyze_outfit(
    image: UploadFile = File(...),
    personality: str = Form("savage"),
    occasion: str = Form("casual")
):
    contents = await image.read()
    img = Image.open(io.BytesIO(contents)).convert("RGB")

    # 1. Detect clothing
    detections = detect_clothing(img)

    # 2. Extract colors for each detected item
    items_with_colors = []
    for det in detections:
        colors = extract_dominant_colors(img, det["box"])
        items_with_colors.append({
            "label": det["label"],
            "score": det["score"],
            "colors": colors
        })

    # 3. Calculate score
    score_data = calculate_outfit_score(items_with_colors, occasion)

    # 4. Generate AI response
    ai_response = generate_roast_and_advice(
        items=items_with_colors,
        score=score_data,
        personality=personality,
        occasion=occasion
    )

    return {
        "detections": items_with_colors,
        "score": score_data,
        "ai_response": ai_response
    }

@app.post("/speak")
async def speak(text: str = Form(...), voice: str = Form("en-US-AriaNeural")):
    filename = await text_to_speech(text, voice)
    return FileResponse(filename, media_type="audio/mpeg", filename="response.mp3")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

@app.post("/ask")
async def ask_question(audio: UploadFile = File(...), personality: str = Form("savage")):
    # Save audio temporarily
    audio_path = f"temp_{audio.filename}"
    with open(audio_path, "wb") as f:
        f.write(await audio.read())
    
    # Transcribe
    text = transcribe_audio(audio_path)
    
    # Generate response (reuse existing function)
    response_text = generate_roast_and_advice(
        items=[],  # or pass last analysis if you want context
        score={"overall": 0},
        personality=personality,
        occasion="casual",
        question=text
    )
    
    return {"question": text, "response": response_text}

    

@app.post("/ask")
async def ask_question(audio: UploadFile = File(...), personality: str = Form("savage")):
    audio_path = f"temp_audio.webm"
    with open(audio_path, "wb") as f:
        f.write(await audio.read())

    text = transcribe_audio(audio_path)

    # Trigger word check
    if "modex" not in text.lower():
        return {"question": text, "response": "Please say Modex to talk to me."}

    clean_question = text.lower().replace("modex", "").strip()

    response_text = generate_roast_and_advice(
        items=[],
        score={"overall": 0},
        personality=personality,
        occasion="casual",
        question=clean_question
    )

    return {"question": text, "response": response_text}