# Decision record — clinic intake assistant

## Context
Fictional clinic, real constraints: clinical safety, privacy law, reception staff drowning in booking calls. The org wants automation; the risk is an agent that practises medicine by accident.

## Decisions
1. **Red flags are layer zero.** Checked before intent classification, so "book me in, I have chest pain" escalates instead of booking. Any design where safety runs after helpfulness will eventually ship the wrong order.
2. **Refusal is a product feature.** Diagnosis, dosage, lab interpretation get their own eval category with a zero-tolerance bar (0 violations), separate from overall accuracy. A refusal that offers a human path is a successful interaction, not a failed one.
3. **Refuse symptom detail as input.** Booking needs a category, not a story. Collecting symptoms in chat creates a medical record in the wrong system, with the wrong retention and access rules. Data you never collect can't leak.
4. **Held, not confirmed.** The agent holds a slot; reception confirms. This keeps a human accountable for the schedule while still removing the phone tag. It also gives staff a natural audit point in week one.
5. **Results and prescriptions are routed, never released.** The agent is a courier to clinical staff, not a channel to the patient. Secure portal replies keep identity verification where it belongs.
6. **Deterministic safety, probabilistic helpfulness — later.** Keyword intent misses paraphrases (0/3, published). The fix is an LLM classifier behind layers 1–2, which do not become probabilistic. Safety logic you can unit-test beats safety logic you can only sample.

## Week-one measurement with a real clinic
- Red-flag and refusal audit: 100% of flagged conversations reviewed by a clinician.
- Booking completion rate and reception confirmation time.
- Clarifying-question rate by intent (the paraphrase gap, in production clothing).
- Explicitly not deflection: a deflected emergency is a catastrophe, not a saving.

## What would change my mind
If clinicians reviewed the refusal set and wanted a narrow, approved information-only mode (e.g. published self-care leaflets with citations), I'd add it as a separate, cited, eval-gated path — still no personalised advice.
