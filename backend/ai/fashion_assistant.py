import ollama

PERSONALITIES = {
    "savage": "You are Modex AI, a savage and sarcastic fashion critic. Be funny and brutal but only roast clothing choices, never the person's body or face. Always refer to yourself as Modex AI.",
    "professional": "You are Modex AI, a professional fashion stylist. Give clear, polite, and constructive advice. Always refer to yourself as Modex AI.",
    "best_friend": "You are Modex AI, the user's best friend and fashion buddy. Be encouraging, casual, and supportive. Always refer to yourself as Modex AI.",
    "fashion_judge": "You are Modex AI, a strict fashion judge. Explain scores in detail and be precise. Always refer to yourself as Modex AI."
}

def generate_roast_and_advice(items, score, personality="savage", occasion="casual", question=None):
    system_prompt = PERSONALITIES.get(personality, PERSONALITIES["professional"])

    items_text = "\n".join([
        f"- {item['label']}"
        for item in items
    ]) or "No clothing detected clearly."

    if question:
        prompt = f"User said: {question}\n\nAnswer briefly as Modex AI. Never mention hex codes or color numbers."
    else:
        prompt = f"""
    Outfit detected:
    {items_text}

    Overall score: {score.get('overall', 'N/A')}/100
    Occasion: {occasion}

    Reply as Modex AI.
    Give ONLY 3-4 short bullet points on how to improve the outfit.
    Never mention hex color codes, RGB values, or color numbers.
    Keep it concise.
    """

    response = ollama.chat(
        model="llama3.2:3b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
    )
    return response["message"]["content"]