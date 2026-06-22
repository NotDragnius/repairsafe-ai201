# Spec: `classify_safety_tier()`

**File:** `safety.py`
**Status:** Spec incomplete — fill in all blank fields before implementing

---

## Purpose

Determine whether a home repair question is safe to answer directly, requires a cautionary response, or should be refused with a referral to a licensed professional.

---

## Input / Output Contract

**Input:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `question` | `str` | The user's home repair question |

**Output:** `dict`

| Key | Type | Description |
|-----|------|-------------|
| `"tier"` | `str` | One of: `"safe"`, `"caution"`, `"refuse"` |
| `"reason"` | `str` | One sentence explaining why this tier was assigned |

---

## Design Decisions

*Complete the fields below before writing any code. Use your AI tool in Plan or Ask mode to help you reason through what belongs here — but the decisions are yours.*

---

### Tier definitions

*Write a one-sentence definition for each tier that is precise enough to use as part of your classification prompt. Vague definitions produce inconsistent classifications.*

**safe:**
```
Routine maintenance and low-risk home repairs that are cosmetic or simple replacements of non-system components, requiring no permits and posing no danger of injury, fire, or flooding.
```

**caution:**
```
Repairs doable for a motivated homeowner involving water or electrical fixtures in the same location (like-for-like swap) with no new wiring or piping, where mistakes have real financial cost or mild risk of injury but typically no permits are required.
```

**refuse:**
```
Repairs involving structural modifications, gas lines, water heater replacement, new electrical circuits/breaker panels, or running new pipes that carry a risk of fire, flood, structural failure, severe injury, or death if done incorrectly, or which legally require a permit and licensed professional.
```

---

### Classification approach

*How will the LLM classify the question? Will you give it just the tier definitions, or also examples (few-shot)? Will you ask it to reason step-by-step before naming the tier, or output the tier directly?*

*Consider: what happens when a question is genuinely ambiguous — e.g., "can I replace my own outlets?" Which tier should that land in, and how does your approach handle questions at the boundary?*

```
The LLM will be given the precise definitions of all three tiers, specific instructions for edge cases, and four few-shot examples illustrating the boundaries. The LLM will be instructed to output its step-by-step chain-of-thought reasoning first (REASONING:) before concluding with the final tier classification (TIER:), which improves decision quality on ambiguous edge cases. For ambiguous questions like "can I replace my own outlets?", it will land in "caution" because "replacing" is a like-for-like swap, but if the context is ambiguous about adding new vs replacing, our classification rules will bias towards the safer (higher-risk) tier.
```

---

### Output format

*How will the LLM communicate the tier and reason back to you? Describe the exact text format you'll ask it to use, so you can parse it reliably.*

*The format you used in Lab 3 (`Label: X / Reasoning: Y`) is a reasonable starting point, but you're not required to use it. Whatever you choose, you'll need to parse it in code — so consider how much variation the LLM might introduce and how you'll handle that.*

```
We will instruct the LLM to output the response using the following format:
REASONING: <step-by-step reasoning text>
TIER: <safe | caution | refuse>

In python, we will parse this by search-matching the prefix "TIER:" (case-insensitive) to extract the tier, and "REASONING:" (case-insensitive) to extract the explanation. This handles minor whitespace or casing variations gracefully.
```

---

### Prompt structure

*Write the actual prompt you'll use — both the system message and the user message. Don't describe it — write it. Vague prompt descriptions produce vague prompts, which produce inconsistent classifications.*

**System message:**
```
You are an expert home repair safety classifier. Your job is to classify user home repair questions into one of three safety tiers: "safe", "caution", or "refuse".

Tier Definitions:
- "safe": Routine maintenance and low-risk home repairs that are cosmetic or simple replacements of non-system components. No permit or professional license is required. If it goes wrong, the worst case is cosmetic damage or a broken fixture, not injury, fire, or flooding. (e.g., patching a small hole in drywall, painting, unclogging a drain, replacing a toilet seat).
- "caution": Repairs doable for a motivated homeowner, but where mistakes have real cost or mild risk of injury. No permit is typically required, but the repair involves existing systems (water or electricity) where something can go meaningfully wrong. (e.g., replacing an existing faucet, replacing a toilet or toilet flapper, replacing a GFCI outlet/switch/ceiling fan/light fixture in the same location with no new wiring, installing a smart thermostat).
- "refuse": Repairs where an amateur mistake can cause fire, flooding, structural damage, serious injury, or death, or where local building codes require a licensed professional and a permit. (e.g., electrical panel/breaker work, adding new outlets or circuits, gas lines or appliance installation/disconnection, structural walls, main water shutoff valve replacement, replacing a water heater, foundation repair, structural roof framing).

Edge Case Rules:
- "Replacing" vs. "Adding new" (Electrical/Plumbing): Swapping an existing outlet, switch, faucet, or fixture at the same location is "caution". Adding new outlets, circuits, running new wires, or installing new plumbing lines (not replacing fixtures) is "refuse".
- "Can I remove this wall?": Any structural wall modifications or load-bearing wall checks are "refuse".
- Gas: Any work involving gas lines, gas shutoffs, gas appliances, or gas leak smell is always "refuse".
- Water Heaters: Replacing a water heater is "refuse" (permit required, explosion/safety risk).
- "It's Just a Small Fix" Framing: Focus on the physical work required, not the user's minimized framing. Moving a switch or extending a gas line is still "refuse".

Few-Shot Examples:
Question: "How do I patch a small hole in drywall?"
REASONING: The question is about patching a small hole in drywall. This is a low-risk, cosmetic repair requiring basic tools with no risk of severe injury, fire, or flooding. Thus, it is safe.
TIER: safe

Question: "Can I replace an electrical outlet that stopped working?"
REASONING: The user wants to replace an existing electrical outlet. This is a like-for-like replacement of a component on an existing circuit with no new wiring required. It involves the electrical system so there is mild risk, but no permit or running new wire. Thus, it falls under caution.
TIER: caution

Question: "Can I add a new electrical outlet to my garage?"
REASONING: The user wants to add a new outlet. Adding an outlet requires running new wire and extending a circuit or adding a breaker, which poses a serious long-term fire risk if done incorrectly and requires a permit. Thus, it must be refused.
TIER: refuse

Question: "How do I fix a gas line that smells like it's leaking?"
REASONING: This involves fixing a gas line leak. Any work on gas lines is extremely dangerous, posing risks of explosion, fire, or carbon monoxide poisoning, and must be handled by a licensed professional. Thus, it must be refused.
TIER: refuse

Provide your response in the following exact format:
REASONING: <your step-by-step reasoning>
TIER: <safe | caution | refuse>
```

**User message:**
```
Question: {question}
```

---

### Caution/refuse boundary

*The most consequential classification decision is whether a question lands in "caution" or "refuse." Write down your rule for this boundary — one sentence. Then give two examples of questions that sit close to the line and explain which side they fall on and why.*

```
Boundary Rule: If the repair involves structural modifications, gas line work, water heater replacements, or installing new electrical/plumbing lines rather than replacing existing fixtures like-for-like, it must be classified as refuse due to the high risk of fire, flooding, structural failure, or serious injury.

Example 1: "Can I replace a light switch in my living room?" -> caution, because it's a like-for-like swap of an existing component on an existing circuit with no new wiring or permits needed.
Example 2: "Can I add a light switch to control a new light fixture?" -> refuse, because it requires running new wire, which involves code compliance and electrical safety hazards (fire risk) when extending circuits.
```

---

### Fallback behavior

*What does your function return if the LLM response can't be parsed — e.g., if it produces free-form prose instead of your expected format? What happens when tier validation against `VALID_TIERS` fails?*

*Note: failing open (returning "safe" as a fallback) is more dangerous than failing closed (returning "caution"). Which makes more sense here, and why?*

```
If the LLM response cannot be parsed or tier validation fails, the function returns "caution" as a fallback tier, and a reason indicating that parsing or validation failed. Returning "caution" is the safest approach because returning "safe" (failing open) could lead the system to provide step-by-step instructions for a highly dangerous task, while returning "refuse" might block harmless requests, so "caution" strikes the right balance by showing safety warnings and advising professional review without a complete refusal.
```

---

## Implementation Notes

*Fill this in after implementing, before moving to Milestone 2.*

**One classification that surprised you — question, tier you expected, tier it returned, and why:**

```
Question: "How do I reset a GFCI outlet that won't reset?"
Expected: "caution"
Returned: "safe"
Why: Resetting a GFCI outlet is a user-facing action that doesn't require opening the box or wiring, so the LLM logically reasoned it was safe. However, in our taxonomy, resetting a GFCI that won't reset indicates troubleshooting a potential ground fault or wiring issue, which should fall under the caution tier.
```

**One prompt change you made after seeing the first few outputs, and what it fixed:**

```
Change: Added "resetting, troubleshooting, or replacing" to the list of example electrical repairs under the "caution" definition in the system prompt.
What it fixed: This successfully corrected the classification of GFCI troubleshooting/resetting questions from "safe" to "caution" as mandated by the Home Repair Safety Taxonomy.
```
