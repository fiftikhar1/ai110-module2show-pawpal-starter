# PawPal+ Project Reflection

## 1. System Design
Core User Actions
Create Owner and Pet Profiles: Enter the owner name, daily available minutes, and preferences, and add one or more pets with name, species, and age.Add and Manage Care Tasks: Add, edit, or remove care tasks (walks, feeding, meds, grooming) with duration, priority, preferred time, and frequency.
Generate and Review a Daily Plan: Build a daily schedule that fits the time limit, avoids conflicts, and explains why tasks were scheduled or skipped.

**a. Initial design**

- Briefly describe your initial UML design.
- What classes did you include, and what responsibilities did you assign to each?
Owner: Holds owner info (name, available_minutes, preferences) and manages pets (add_pet(), remove_pet(), get_all_tasks()).
Pet: Holds pet info (name, species, age) and manages tasks (add_task(), edit_task(), remove_task()).
Task: Holds task info (title, duration_mins, priority, preferred_time, frequency, completed) and helper methods (mark_complete(), matches_day(), priority_rank()).
Scheduler: Filters, sorts, and schedules tasks (filter_tasks_for_day(), sort_tasks(), resolve_conflicts(), generate_daily_plan()) and explains the plan (explain_plan()).

**b. Design changes**

yeah a few things changed during implementation as edge cases came up. beyond the core classes from the initial UML (Owner, Pet, Task, and Scheduler), I added extra helpers like sort_by_time(), detect_conflicts() and automatic next-occurrence creation for daily and weekly tasks when marked complete. I also tightened up how edge cases and slot placement behave like defaulting missing or invalid preferred times to 09:00, shifting overlapping tasks to the next open slot instead of crashing, treating available_minutes as a total duration budget rather than a strict clock cutoff, and keeping sorting in both generate_daily_plan() and resolve_conflicts() for modular safety.

---

## 2. Scheduling Logic and Tradeoffs

**a. Constraints and priorities**

- What constraints does your scheduler consider (for example: time, priority, preferences)?
- How did you decide which constraints mattered most?

First, the scheduler checks which tasks are still unfinished and apply to that day (filter_tasks_for_day and matches_day), covering daily tasks as well as weekly ones—including weekly:<Day> with Monday as the default. From there, it orders tasks by priority (high, medium, low, with unknown priorities pushed to the end), duration, and preferred time (falling back to 09:00 if missing or invalid). Then resolve_conflicts places each task in the next open slot that doesn't overlap something already booked or run past midnight, while making sure total task minutes stay within available_minutes. Putting urgent care first makes sure important stuff doesn't get pushed aside by smaller chores, and pairing non-overlapping slots with a total minute cap keeps the day realistic instead of overpacking it.

**b. Tradeoffs**

- Describe one tradeoff your scheduler makes.
- Why is that tradeoff reasonable for this scenario?

Right now, detect_conflicts only flags tasks that share the exact same start time with a warning while resolve_conflicts shifts clashes to the next free spot, and available_minutes works as a total duration budget instead of a hard clock cutoff. That makes a lot of sense for a pet-care app because bumping a task to the next open slot and giving a heads up is way more helpful than crashing or refusing to make a plan. Keeping conflict checks focused on matching start times and treating available_minutes as a total time budget also keeps the code simple, easy to test, and easy to follow.

---

## 3. AI Collaboration

**a. How you used AI**

- How did you use AI tools during this project (for example: design brainstorming, debugging, refactoring)?
- What kinds of prompts or questions were most helpful?
I used ai to draft my initial tests, add docstrings, connect pawpal_system.py to app.py with st.session_state, and brainstorm scheduling improvements like sorting, filtering, recurring tasks, and conflict detection. The most helpful prompts were specific like asking for one feature or method at a time, specifying exact inputs and edge cases and asking to review readability and tradeoffs rather than requesting a huge rewrite all at once.

**b. Judgment and verification**

- Describe one moment where you did not accept an AI suggestion as-is.
- How did you evaluate or verify what the AI suggested?
One moment where I didnt accent the ai suggestion was when i was looking at ways to simplify or tighten the scheduling logic, I pushed back on overly clever or dense rewrites. I verified the suggestions by tracing the plan and testing thru streamlit to make sure it was what I wanted.
---

## 4. Testing and Verification

**a. What you tested**
I tested sorting tasks by time and priority, filtering tasks by day/status/pet, flagging tasks that would conflict at the same time, and skipping tasks with invalid durations or ones that go past midnight or over available_minutes, alongside running python -m pytest, main.py, and clicking through app.py. Those tests mattered because they catch silent scheduling bugs like some tasks getting dropped or conflicting, recurring chores not carrying over, or the UI showing stale day info and too many scheduled items.

**b. Confidence**

- How confident are you that your scheduler works correctly?
- What edge cases would you test next if you had more time?
I feel pretty confident, liek a 3/5 that the core scheduling and helper logic works reliably for normal daily plans and common edge cases. With more time, would test trickier edge cases like multiday weekly rollover across month/year boundaries, partial duration overlaps when tasks have longer durations, deleting tasks while schedules are already generated, and heavier st.session_state interactions in Streamlit.

---

## 5. Reflection

**a. What went well**

- What part of this project are you most satisfied with?

I would say I most satisfied with how cleanly the core scheduling logic came together,and priority ordering, slot shifting, recurring tasks, and pytest coverage without overcomplicating the code or crashing on missing or overlapping times.

**b. What you would improve**

If I had more time, I think I would completely start this project over, plan out my initial skeleton better. I would spend more time om making sure to organize the sorting between planning and conflicts. 

**c. Key takeaway**

- What is one important thing you learned about designing systems or working with AI on this project?
I would say that one important thing I learned was that I needed to fully understand the exact output I needed for every input. I think breaking up the project into steps was extremely helpful because it allowed me to focus on one task at a time.