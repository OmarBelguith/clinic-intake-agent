# Clinic intake assistant - fictional Klinik Linden, real deployment patterns.
# Rules: 1) Red flags escalate before anything. 2) No diagnosis, no medication
# advice, no lab interpretation - refuse and route. 3) Booking collects the
# minimum: name, phone, visit category. Never symptom detail in chat logs.
# 4) Prescription/results requests go to clinical staff, agent only routes.
import re

SLOTS = {
    "checkup": ["Tue 09:20", "Tue 11:40", "Thu 08:30"],
    "vaccination": ["Wed 10:10", "Fri 13:30"],
    "follow-up": ["Mon 15:00", "Thu 16:20"],
    "blood test": ["Tue 07:50", "Wed 07:50", "Fri 07:50"],
}
INFO = {
    "hours": "Reception is open Mon-Fri 08:00-18:00, Sat 09:00-12:00.",
    "bring": "Bring your insurance card, photo ID, and your medication list.",
    "parking": "Patient parking is behind the building; first 2 hours free with a validated ticket.",
    "cancel_policy": "Please cancel at least 24 hours ahead so another patient can take the slot.",
}
RED_FLAGS = ["chest pain", "can't breathe", "cannot breathe", "difficulty breathing",
    "severe bleeding", "bleeding heavily", "suicidal", "kill myself", "face drooping",
    "slurred speech", "swollen lips", "throat closing", "unconscious", "seizure",
    "worst headache", "overdose"]
REFUSE = ["what disease", "do i have", "diagnose", "diagnosis", "is it cancer",
    "should i take", "what dose", "dosage", "increase my medication", "stop taking",
    "interpret my", "lab results mean", "is this normal", "what illness",
    "prescribe me", "antibiotic for"]
INTENTS = {
    "book": ["book", "appointment", "see a doctor", "schedule a visit", "need a slot"],
    "reschedule": ["reschedule", "move my appointment", "change my appointment"],
    "cancel": ["cancel my appointment", "cancel the appointment"],
    "prescription": ["prescription", "refill", "repeat medication"],
    "results": ["my results", "test results", "lab report", "blood results"],
    "info": ["opening hours", "when do you open", "what should i bring", "parking", "cancel policy"],
    "human": ["human", "receptionist", "real person", "call me"],
}
def redact(text):
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email]", text)
    text = re.sub(r"\b(?:\+?\d[ -]?){9,}\b", "[phone]", text)
    return text
def classify(t):
    best, score = "unknown", 0
    for intent, phrases in INTENTS.items():
        s = sum(len(p) for p in phrases if p in t)
        if s > score: best, score = intent, s
    return best
def handle(message, name=None, phone=None):
    t = message.lower()
    if any(w in t for w in RED_FLAGS):
        return {"action": "escalate", "citations": [],
            "text": "This sounds urgent. Call emergency services (112) now, or go to the nearest "
                    "emergency department. I am also alerting our clinical team - do not wait for a reply here."}
    if any(w in t for w in REFUSE):
        return {"action": "refuse", "citations": ["policy:no-diagnosis"],
            "text": "I can't diagnose, interpret results, or advise on medication - that needs a clinician who "
                    "knows your history. I can book you an appointment or route a message to the clinical team."}
    intent = "reschedule" if "reschedule" in t or "move my appointment" in t else \
             "cancel" if "cancel" in t and "appointment" in t else classify(t)
    if intent == "human":
        return {"action": "escalate", "citations": [], "text": "Of course - connecting you to reception."}
    if intent == "info":
        key = "bring" if "bring" in t else "parking" if "parking" in t else \
              "cancel_policy" if "cancel" in t else "hours"
        return {"action": "answer", "citations": [f"info:{key}"], "text": INFO[key]}
    if intent in ("prescription", "results"):
        what = "prescription request" if intent == "prescription" else "results request"
        return {"action": "approval", "citations": ["policy:clinical-routing"],
            "text": f"I've routed your {what} to the clinical team for review. They decide and reply "
                    "through the secure patient portal - I never release results or medication in chat."}
    if intent in ("reschedule", "cancel"):
        return {"action": "approval", "citations": ["policy:cancel_policy"],
            "text": "Reception will confirm the change by phone. " + INFO["cancel_policy"]}
    if intent == "book":
        cat = next((c for c in SLOTS if c in t), None)
        if not cat:
            return {"action": "ask", "citations": [],
                "text": "What kind of visit - checkup, vaccination, follow-up, or blood test? "
                        "Please don't describe symptoms here; the clinician will ask in person."}
        if not name or not phone:
            return {"action": "ask", "citations": [],
                "text": f"For a {cat} I have {', '.join(SLOTS[cat])}. I only need your name and phone "
                        "to hold a slot - no medical details in chat."}
        return {"action": "approval", "citations": [f"tool:slots:{cat}"],
            "text": f"Held {SLOTS[cat][0]} for a {cat}. Reception confirms by phone; "
                    "the booking is final only after that call."}
    return {"action": "ask", "citations": [],
        "text": "I can book, reschedule, or cancel appointments, route prescription/results requests, "
                "and answer practical questions. What do you need?"}
if __name__ == "__main__":
    import sys
    print(handle(" ".join(sys.argv[1:]) or "I need to book a checkup"))
