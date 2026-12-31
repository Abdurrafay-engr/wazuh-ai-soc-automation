"""Local routing example using synthetic data. No n8n or external services."""
import json


def route(body, summary=None):
    event = body.get("all_fields") or body
    rule = event.get("rule") or {}
    level = rule.get("level")
    if type(level) is not int or level < 0:
        return {"decision": "review invalid level"}
    if level < 5:
        return {"decision": "skip"}
    # Select only the sheet fields. Never copy full_log into the example output.
    row = {
        "Time": event.get("timestamp", ""),
        "Agent": (event.get("agent") or {}).get("name", ""),
        "Rule": rule.get("description", ""),
        "Level": level,
        "SrcIP": (event.get("data") or {}).get("srcip", ""),
        "AI Summary": summary or "AI analysis unavailable",
    }
    return {"decision": "notify and log", "row": row}


if __name__ == "__main__":
    sample = {
        "timestamp": "2026-01-01T12:00:00Z",
        "agent": {"name": "lab-host"},
        "rule": {"level": 5, "description": "Monitored configuration changed"},
        "full_log": "SYNTHETIC_LOG_MARKER",
    }
    low = route({"rule": {"level": 4}})
    direct = route(sample, "Check the change against maintenance records.")
    fallback = route({"all_fields": sample})
    invalid = route({})
    assert low == {"decision": "skip"}
    assert direct["decision"] == "notify and log"
    assert direct["row"]["AI Summary"].startswith("Check")
    assert fallback["row"]["AI Summary"] == "AI analysis unavailable"
    assert invalid["decision"] == "review invalid level"
    assert "SYNTHETIC_LOG_MARKER" not in json.dumps([direct, fallback])
    print(json.dumps([low, direct, fallback, invalid], indent=2))
