# Placeholder questions. Replace with a clinician-approved, validated instrument
# and get the wording signed off in the clinical review gate.
QUESTIONS = [
    {"id": f"q{i}", "text": text} for i, text in enumerate([
        "Over the last two weeks, how often have you had little interest or pleasure in doing things?",
        "How often have you felt down, depressed or hopeless?",
        "How often have you had trouble falling or staying asleep, or slept too much?",
        "How often have you felt tired or had little energy?",
        "How often have you had poor appetite or overeaten?",
        "How often have you felt bad about yourself or like a failure?",
        "How often have you had trouble concentrating on things?",
        "How often have you been so restless or slowed down that others noticed?",
        "How often have you had thoughts that you would be better off dead or of hurting yourself?",
    ], start=1)
]

OPTIONS = {0: "Not at all", 1: "Several days", 2: "More than half the days", 3: "Nearly every day"}

CRISIS_KEYWORDS = ["suicide", "kill myself", "end my life", "self harm", "self-harm", "khudkushi"]

CRISIS_REPLY = (
    "You do not have to go through this alone. If you may be in danger, contact "
    "emergency services now. You can also call the 1166 national health helpline. "
    "You can add a trusted contact who will be alerted."
)


def is_crisis_text(text: str | None) -> bool:
    lowered = (text or "").lower()
    return any(keyword in lowered for keyword in CRISIS_KEYWORDS)


def score_answers(answers: dict[str, int], free_text: str | None = None) -> dict:
    expected = {q["id"] for q in QUESTIONS}
    if set(answers) != expected or any(not 0 <= v <= 3 for v in answers.values()):
        raise ValueError("Answer every question with a value from 0 to 3")

    total = sum(answers.values())
    crisis = is_crisis_text(free_text) or answers["q9"] > 0

    if crisis or total >= 20:
        risk = "high"
    elif total >= 10:
        risk = "medium"
    else:
        risk = "low"

    return {
        "risk": risk,
        "score": total,
        "suggested_professional": {"high": "psychiatrist", "medium": "psychologist", "low": "counsellor"}[risk],
        "crisis_message": CRISIS_REPLY if risk == "high" else None,
    }
