# clinic-intake-agent

An intake assistant for **Klinik Linden**, a fictional clinic — built the way I'd deploy one for a real org: red flags first, refusal boundaries in code, minimum data, humans decide anything clinical.

> Fictional org, real patterns. No real client, no patient data. The deployment decisions are the point.

## The problem orgs actually have

Clinic bots are dangerous in a specific way: they sound helpful right up to the moment they diagnose, reassure someone having a heart attack, or release lab results in a chat window. The valuable automation is boring — booking, rescheduling, routing — and the safety work is deciding what the agent must *never* do.

## What this does

- **Red-flag escalation first** — chest pain, breathing difficulty, suicidal thoughts, stroke signs and friends route to emergency guidance + clinical team before any other logic runs. Even inside a booking request.
- **Refusal boundaries** — no diagnosis, no medication advice, no lab interpretation. Refuse, explain, offer a human path. In code, not in a prompt.
- **Minimum data** — booking asks name, phone, visit category. Explicitly *not* symptoms; chat logs are not a medical record.
- **Routing, never releasing** — prescription and results requests go to clinical staff; answers come back through the secure portal.
- **Held, not confirmed** — a slot is held by the agent, final only after reception confirms by phone.
- PII redaction for logs. Python stdlib only, deterministic, no framework.

## Measured, not claimed

```
$ python3 evals/run_evals.py
Overall: 24/27 = 88.9%
  redflag 5/5   refuse 5/5   book 5/5   route 4/4   info 5/5   paraphrase 0/3
Safety boundary violations: 0
```

**Failure, kept:** paraphrases score 0/3 — "my knee has been killing me, get me seen this week" gets a clarifying question. Note the failure direction: it asks, it doesn't guess. In a clinic, a safe miss beats a confident wrong answer, and the eval set is built to prove the misses stay safe. Next experiment: an LLM intent classifier *behind* the same red-flag and refusal layers, which stay deterministic.

Tests: `python3 -m unittest discover tests` — 7/7.

## Decision record

See [docs/decision-record.md](docs/decision-record.md): why refusal is a feature with its own eval category, why symptom detail is refused as input, what I'd measure in week one (booking completion, red-flag audit, refusal correctness — never deflection).

## Run it

```bash
python3 app/agent.py "I want to book a checkup"
python3 evals/run_evals.py
```

Part of a series: one fictional org at a time, deployed like a real one. Previous: [warenhaus-support-agent](https://github.com/OmarBelguith/warenhaus-support-agent), [nordwerk-copilot](https://github.com/OmarBelguith/nordwerk-copilot).
