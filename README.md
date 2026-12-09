# PawPal+ (Module 2 Project)

You are building **PawPal+**, a Streamlit app that helps a pet owner plan care tasks for their pet.

## Scenario

A busy pet owner needs help staying consistent with pet care. They want an assistant that can:

- Track pet care tasks (walks, feeding, meds, enrichment, grooming, etc.)
- Consider constraints (time available, priority, owner preferences)
- Produce a daily plan and explain why it chose that plan

Your job is to design the system first (UML), then implement the logic in Python, then connect it to the Streamlit UI.

## What you will build

Your final app should:

- Let a user enter basic owner + pet info
- Let a user add/edit tasks (duration + priority at minimum)
- Generate a daily schedule/plan based on constraints and priorities
- Display the plan clearly (and ideally explain the reasoning)
- Include tests for the most important scheduling behaviors

## Getting started

### Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Suggested workflow

1. Read the scenario carefully and identify requirements and edge cases.
2. Draft a UML diagram (classes, attributes, methods, relationships).
3. Convert UML into Python class stubs (no logic yet).
4. Implement scheduling logic in small increments.
5. Add tests to verify key behaviors.
6. Connect your logic to the Streamlit UI in `app.py`.
7. Refine UML so it matches what you actually built.

## 🖥️ Sample Output

Paste a sample of your app's CLI or Streamlit output here so a reader can see what a generated plan looks like:

```
# e.g.:
# Daily plan for Biscuit (Golden Retriever):
#   08:00 — Morning walk (30 min) [priority: high]
#   09:00 — Feeding (10 min) [priority: high]
#   ...
```
Today's Schedule - Wednesday
============================================================
  07:00-07:10 | Mochi: Breakfast | 10 min | priority: high
  07:30-07:35 | Mochi: Medication | 5 min | priority: high
  08:00-08:30 | Biscuit: Morning walk | 30 min | priority: high
  08:30-08:40 | Biscuit: Training | 10 min | priority: medium

Skipped tasks:
  Biscuit: Grooming - Needs 20 minutes, but only 0 available minutes remain.

Plan notes:
  - Scheduled 'Medication' at 07:30 (preferred time was available).
  - Scheduled 'Breakfast' at 07:00 (preferred time was available).
  - Scheduled 'Morning walk' at 08:00 (preferred time was available).
  - Scheduled 'Training' at 08:30 (preferred time conflicted; moved to the next free slot).
  - Skipped 'Grooming': Needs 20 minutes, but only 0 available minutes remain.

## 🧪 Testing PawPal+

```bash

=========================================== test session starts ===========================================
platform win32 -- Python 3.14.7, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Fatima\Documents\ai110-module2show-pawpal-starter
plugins: anyio-4.15.1
collected 18 items                                                                                         

tests\test_pawpal.py .......                                                                         [ 38%]
tests\test_pawpal_system.py ...........                                                              [100%]

=========================================== 18 passed in 0.07s ============================================
PS C:\Users\Fatima\Documents\ai110-module2show-pawpal-starter> 


all of them passed, so I would say my confidence level is a 3/5 currently.
# Run the full test suite:
pytest

# Run with coverage:
pytest --cov
```

Sample test output:

```
# Paste your pytest output here
```

## 📐 Smarter Scheduling

> Fill in once you've implemented scheduling logic.

| Feature | Method(s) | Notes |
|---------|-----------|-------|
| Task sorting | | e.g., by priority, duration |
| Filtering | | e.g., skip tasks if time runs out |
| Conflict handling | | e.g., overlapping time slots |
| Recurring tasks | | e.g., daily vs. weekly |

## 📸 Demo Walkthrough

Describe your app in numbered steps so a reader can follow along without watching a video:

1. <!-- Describe this step -->
2. <!-- Describe this step -->
3. <!-- Describe this step -->
4. <!-- Describe this step -->
5. <!-- Add more steps as needed -->

**Screenshot or video** *(optional)*: <!-- Insert a screenshot or link to a demo video here -->
