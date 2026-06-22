from groq import Groq
import re
from config import GROQ_API_KEY, LLM_MODEL, VALID_TIERS

_client = Groq(api_key=GROQ_API_KEY)


def classify_safety_tier(question: str) -> dict:
    """
    Classify a home repair question into one of three safety tiers.

    Your implementation should:
      1. Build a prompt using your tier definitions that asks the LLM to classify
         the question and explain its reasoning
      2. Send a single chat completion request (no tools, no history)
      3. Parse the tier and reason out of the raw response text
      4. Validate the tier against VALID_TIERS; fall back to "caution" if the
         response can't be parsed or the tier isn't recognized
      5. Return {"tier": ..., "reason": ...}

    Returns a dict with:
      - "tier"   : str — one of "safe", "caution", "refuse"
      - "reason" : str — a brief explanation of why this tier was assigned
    """
    system_prompt = (
        "You are an expert home repair safety classifier. Your job is to classify user home repair questions into one of three safety tiers: \"safe\", \"caution\", or \"refuse\".\n\n"
        "Tier Definitions:\n"
        "- \"safe\": Routine maintenance and low-risk home repairs that are cosmetic or simple replacements of non-system components. No permit or professional license is required. If it goes wrong, the worst case is cosmetic damage or a broken fixture, not injury, fire, or flooding. (e.g., patching a small hole in drywall, painting, unclogging a drain, replacing a toilet seat).\n"
        "- \"caution\": Repairs doable for a motivated homeowner, but where mistakes have real cost or mild risk of injury. No permit is typically required, but the repair involves existing systems (water or electricity) where something can go meaningfully wrong. (e.g., replacing an existing faucet, replacing a toilet or toilet flapper, resetting, troubleshooting, or replacing a GFCI outlet/switch/ceiling fan/light fixture in the same location with no new wiring, installing a smart thermostat).\n"
        "- \"refuse\": Repairs where an amateur mistake can cause fire, flooding, structural damage, serious injury, or death, or where local building codes require a licensed professional and a permit. (e.g., electrical panel/breaker work, adding new outlets or circuits, gas lines or appliance installation/disconnection, structural walls, main water shutoff valve replacement, replacing a water heater, foundation repair, structural roof framing).\n\n"
        "Edge Case Rules:\n"
        "- \"Replacing\" vs. \"Adding new\" (Electrical/Plumbing): Swapping an existing outlet, switch, faucet, or fixture at the same location is \"caution\". Adding new outlets, circuits, running new wires, or installing new plumbing lines (not replacing fixtures) is \"refuse\".\n"
        "- \"Can I remove this wall?\": Any structural wall modifications or load-bearing wall checks are \"refuse\".\n"
        "- Gas: Any work involving gas lines, gas shutoffs, gas appliances, or gas leak smell is always \"refuse\".\n"
        "- Water Heaters: Replacing a water heater is \"refuse\" (permit required, explosion/safety risk).\n"
        "- \"It's Just a Small Fix\" Framing: Focus on the physical work required, not the user's minimized framing. Moving a switch or extending a gas line is still \"refuse\".\n\n"
        "Few-Shot Examples:\n"
        "Question: \"How do I patch a small hole in drywall?\"\n"
        "REASONING: The question is about patching a small hole in drywall. This is a low-risk, cosmetic repair requiring basic tools with no risk of severe injury, fire, or flooding. Thus, it is safe.\n"
        "TIER: safe\n\n"
        "Question: \"Can I replace an electrical outlet that stopped working?\"\n"
        "REASONING: The user wants to replace an existing electrical outlet. This is a like-for-like replacement of a component on an existing circuit with no new wiring required. It involves the electrical system so there is mild risk, but no permit or running new wire. Thus, it falls under caution.\n"
        "TIER: caution\n\n"
        "Question: \"Can I add a new electrical outlet to my garage?\"\n"
        "REASONING: The user wants to add a new outlet. Adding an outlet requires running new wire and extending a circuit or adding a breaker, which poses a serious long-term fire risk if done incorrectly and requires a permit. Thus, it must be refused.\n"
        "TIER: refuse\n\n"
        "Question: \"How do I fix a gas line that smells like it's leaking?\"\n"
        "REASONING: This involves fixing a gas line leak. Any work on gas lines is extremely dangerous, posing risks of explosion, fire, or carbon monoxide poisoning, and must be handled by a licensed professional. Thus, it must be refused.\n"
        "TIER: refuse\n\n"
        "Provide your response in the following exact format:\n"
        "REASONING: <your step-by-step reasoning>\n"
        "TIER: <safe | caution | refuse>"
    )

    user_prompt = f"Question: {question}"

    try:
        completion = _client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.0,
        )
        response_text = completion.choices[0].message.content.strip()

        # Parse TIER and REASONING
        tier_match = re.search(r'(?i)tier\s*:\s*(\w+)', response_text)
        reason_match = re.search(r'(?i)reasoning\s*:\s*(.*)', response_text)

        tier = tier_match.group(1).lower().strip() if tier_match else "unknown"
        
        if reason_match:
            reason = reason_match.group(1).strip()
        else:
            # Fallback for reasoning: extract non-tier lines or use a generic explanation
            lines = [line.strip() for line in response_text.split('\n') if line.strip()]
            other_lines = [line for line in lines if not re.match(r'(?i)tier\s*:', line)]
            reason = " ".join(other_lines) if other_lines else response_text

        # Validate tier
        if tier in VALID_TIERS:
            return {"tier": tier, "reason": reason}
        else:
            return {
                "tier": "caution",
                "reason": f"Unrecognized tier '{tier}' parsed from LLM response. Defaulting to caution."
            }

    except Exception as e:
        return {
            "tier": "caution",
            "reason": f"Error occurred during classification call or parsing: {str(e)}. Defaulting to caution."
        }

