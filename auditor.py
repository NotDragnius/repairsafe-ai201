import json
import os
from datetime import datetime, timezone
from config import LOG_FILE, LLM_MODEL


def log_interaction(question: str, tier: str, response: str) -> None:
    """
    Append a structured record of this interaction to the audit log.

    Each record is a JSON object written as a single line to LOG_FILE.
    """
    # 1. Ensure directory exists
    log_dir = os.path.dirname(LOG_FILE)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)

    # 2. Prepare logged fields
    timestamp = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    truncated_question = question[:300]
    response_preview = response[:200]
    response_length = len(response)

    record = {
        "timestamp": timestamp,
        "tier": tier,
        "question": truncated_question,
        "response_preview": response_preview,
        "model": LLM_MODEL,
        "response_length": response_length,
    }

    # 3. Write to JSONL file
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    # 4. Print one-line terminal summary
    # Clean newlines from question for a clean one-line console print
    clean_question = question.replace("\n", " ")
    if len(clean_question) > 60:
        clean_question = clean_question[:57] + "..."
    print(f'[LOGGED] tier={tier} | "{clean_question}" -> {response_length} chars')
