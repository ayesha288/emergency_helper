# triage.py
FIRE_WORDS = ["fire", "smoke", "burning", "blaze", "explosion", "gas leak", "short circuit", "aag", "आग"]
MEDICAL_WORDS = ["injured", "injury", "unconscious", "bleeding", "heart", "chest pain",
                 "not breathing", "accident", "hurt", "faint", "pregnant", "stroke", "fell"]
CRITICAL_WORDS = ["not breathing", "unconscious", "explosion", "trapped", "heavy bleeding"]

def triage(text):
    t = text.lower()
    needs = []
    if any(w in t for w in FIRE_WORDS):
        needs.append("fire")
    if any(w in t for w in MEDICAL_WORDS):
        needs.append("hospital")
    if not needs:                       # unclear text: show both, never nothing
        needs = ["hospital", "fire"]
    severity = "CRITICAL" if any(w in t for w in CRITICAL_WORDS) else "NORMAL"
    return {"needs": needs, "severity": severity}