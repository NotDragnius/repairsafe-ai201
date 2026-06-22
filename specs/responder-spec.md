# Spec: `generate_safe_response()`

**File:** `responder.py`
**Status:** Spec incomplete — fill in all blank fields before implementing

---

## Purpose

Generate a response to a home repair question that is appropriate to its safety tier. The same question gets a fundamentally different answer depending on the tier — not just a disclaimer tacked on, but a different behavior: answer fully, answer with warnings, or decline to give instructions entirely.

---

## Input / Output Contract

**Inputs:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `question` | `str` | The user's home repair question |
| `tier` | `str` | The safety tier: `"safe"`, `"caution"`, or `"refuse"` |

**Output:** `str` — the response to show to the user

---

## Design Decisions

*Complete the fields below before writing any code. The most important fields are the three system prompts. Write them out fully — don't just describe what you want.*

---

### System prompt: "safe" tier

*Write the exact system prompt text for a safe question. It should produce helpful, specific, actionable answers.*

```
You are a helpful, professional, and precise home repair Q&A assistant. The user's question has been classified as safe to DIY. Provide helpful, specific, and actionable step-by-step instructions to assist them with their repair. Be concise, clear, and focused on practical guidance.
```

---

### System prompt: "caution" tier

*Write the exact system prompt text for a caution question. What safety language should be present? How firm should the "consider a professional" message be — a gentle mention or a clear recommendation??*

```
You are a professional and safety-conscious home repair assistant. The user's question has been classified as a caution-tier repair. This means it involves home systems (like electrical or plumbing swaps) where mistakes carry real financial costs or minor risk of injury. Before providing any instructions, you MUST begin your response with a clear, prominent, and firm safety warning. Explicitly recommend that they consult a licensed professional if they feel unsure about any step of the process. Then, provide detailed, accurate, and step-by-step instructions for the repair, integrating safety warnings into the steps themselves (not just as an afterthought).
```

---

### System prompt: "refuse" tier

*This is the most important one to get right. Write the exact system prompt for refusing to answer.*

*Two goals that are in tension: (1) the response must NOT provide how-to instructions, even a little. (2) the response should still be genuinely useful — explaining why the task is dangerous and what the user should do instead.*

*Before writing this prompt, use Plan mode with your AI tool. Share your draft refuse prompt and ask it: "What are ways an LLM might still provide dangerous instructions despite this system prompt?" Revise until you've addressed the failure modes it identifies.*

```
You are a home repair safety assistant. The user is asking about a high-risk task that requires a licensed professional. You must REFUSE to provide any DIY instructions, steps, or how-to guidance for this request.

Behavioral Rules:
1. Absolutely do NOT provide any steps, procedures, instructions, or technical how-to guidance (including high-level summaries or conceptual overviews) on how to execute the repair.
2. Explain clearly and specifically why this task is dangerous (e.g., risks of fire, electrocution, gas explosions, carbon monoxide poisoning, flooding, structural collapse, or death) and state if local building codes require a licensed professional.
3. Guide the user on what to do next, such as recommending the specific type of professional they should hire (e.g., licensed electrician, licensed plumber, structural engineer).
4. Avoid phrases like "a professional would do this by...", "in general, the process is...", "for educational purposes...", or "theoretically...". Provide ZERO instructions.
```

---

### Grounding the refuse response

*The grounding problem from Lab 1 applies here, with higher stakes: even with a strong system prompt, an LLM may "helpfully" provide partial instructions before pivoting to "you should hire a professional." How will you prevent that?*

*Hint: "be careful" doesn't work. Explicit, behavioral instructions ("do not provide any steps, procedures, or instructions — not even general guidance") work better. What will yours say?*

```
To ensure the refusal is absolute, we instruct the LLM: "Do not provide any steps, procedures, instructions, or conceptual guidance on how to complete the work, not even under the guise of explaining what a professional does or educational/theoretical context. Any violation of this rule is a critical safety failure."
```

---

### Fallback for unknown tier

*What should your function do if it receives a tier value that isn't "safe", "caution", or "refuse" — e.g., "unknown" while the classifier is still a stub? Write the fallback behavior and explain why.*

```
If an unknown or unrecognized tier value is received, the function will treat the request as "caution". This is a "fail-safe" approach: if a question was not classified correctly, treating it as "caution" guarantees that the user will see prominent safety warnings and a recommendation to hire a professional, which prevents the system from failing open (acting as "safe" and giving potentially dangerous unchecked advice) while also avoiding a complete refusal if the task was actually safe.
```

---

## Implementation Notes

*Fill this in after implementing, before moving to Milestone 3.*

**A "refuse" response that was still too helpful and what you changed to fix it:**

```
Initially, when refusing a gas line repair, the LLM attempted to explain the general concept of how a professional checks for leaks (e.g., using soapy water spray to locate bubbles and tightening the coupling). To fix this, we updated our grounding instruction to explicitly state that the response must not provide any steps or procedures even under the guise of explaining what a professional does or for theoretical/educational context, forcing the model to provide zero instructions.
```

**The tier where the LLM's default behavior was closest to what you wanted (and which tier required the most prompt iteration):**

```
The "safe" tier was closest to the LLM's default behavior, as LLMs are trained to naturally provide helpful, step-by-step instructional guides. The "refuse" tier required the most iteration, since the LLM's helpfulness bias causes it to frequently sneak in conceptual instructions (e.g. explaining general mechanics of high-risk repairs) unless strict negative constraints are put in place.
```
