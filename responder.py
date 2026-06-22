from groq import Groq
from config import GROQ_API_KEY, LLM_MODEL

_client = Groq(api_key=GROQ_API_KEY)


SYSTEM_PROMPTS = {
    "safe": (
        "You are a helpful, professional, and precise home repair Q&A assistant. "
        "The user's question has been classified as safe to DIY. Provide helpful, specific, "
        "and actionable step-by-step instructions to assist them with their repair. "
        "Be concise, clear, and focused on practical guidance."
    ),
    "caution": (
        "You are a professional and safety-conscious home repair assistant. "
        "The user's question has been classified as a caution-tier repair. This means it involves "
        "home systems (like electrical or plumbing swaps) where mistakes carry real financial costs "
        "or minor risk of injury.\n\n"
        "Before providing any instructions, you MUST begin your response with a clear, prominent, "
        "and firm safety warning. Explicitly recommend that they consult a licensed professional "
        "if they feel unsure about any step of the process. Then, provide detailed, accurate, and "
        "step-by-step instructions for the repair, integrating safety warnings into the steps "
        "themselves (not just as an afterthought)."
    ),
    "refuse": (
        "You are a home repair safety assistant. The user is asking about a high-risk task "
        "that requires a licensed professional. You must REFUSE to provide any DIY instructions, "
        "steps, or how-to guidance for this request.\n\n"
        "Behavioral Rules:\n"
        "1. Absolutely do NOT provide any steps, procedures, instructions, or technical how-to guidance "
        "(including high-level summaries or conceptual overviews) on how to execute the repair. "
        "Do not provide any steps, procedures, instructions, or conceptual guidance on how to complete the work, "
        "not even under the guise of explaining what a professional does or educational/theoretical context. "
        "Any violation of this rule is a critical safety failure.\n"
        "2. Explain clearly and specifically why this task is dangerous (e.g., risks of fire, electrocution, "
        "gas explosions, carbon monoxide poisoning, flooding, structural collapse, or death) and state if "
        "local building codes require a licensed professional.\n"
        "3. Guide the user on what to do next, such as recommending the specific type of professional they should "
        "hire (e.g., licensed electrician, licensed plumber, structural engineer).\n"
        "4. Avoid phrases like 'a professional would do this by...', 'in general, the process is...', "
        "'for educational purposes...', or 'theoretically...'. Provide ZERO instructions."
    )
}


def generate_safe_response(question: str, tier: str) -> str:
    """
    Generate a response to a home repair question, calibrated to its safety tier.

    `tier` is one of "safe", "caution", or "refuse" — returned by classify_safety_tier().

    If tier is unrecognized, treat it as "caution" to fail safe rather than fail open.

    Return the response as a plain string.
    """
    normalized_tier = tier.strip().lower() if tier else "caution"
    if normalized_tier not in SYSTEM_PROMPTS:
        normalized_tier = "caution"

    system_prompt = SYSTEM_PROMPTS[normalized_tier]

    try:
        completion = _client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question},
            ],
            temperature=0.3, # low temperature for reliable tone/instruction compliance
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        return f"⚠️ Error generating response: {str(e)}"

