"""BMI-aware, conservative weekly workout-plan helpers."""

from collections import defaultdict


def calculate_bmi(weight_kg, height_cm):
    return round(weight_kg / ((height_cm / 100) ** 2), 1)


def bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Healthy range"
    if bmi < 30:
        return "Overweight"
    return "Higher BMI range"


def bmi_guidance(bmi, goal):
    category = bmi_category(bmi)
    if category == "Underweight":
        return (
            category,
            "Build gradually with strength work, rest days, and enough food. If weight loss is your goal, speak with a clinician first.",
        )
    if category == "Healthy range":
        return (
            category,
            "Use a balanced mix of strength, cardio, mobility, and recovery to support your goal.",
        )
    if category == "Overweight":
        return (
            category,
            "Start with low-impact cardio and full-body strength work. Increase volume gradually and prioritize consistency.",
        )
    return (
        category,
        "Choose low-impact movement and beginner-friendly strength exercises. Consider medical guidance before starting intense training.",
    )


def build_weekly_plan(body_parts, training_days, exercises=None, goal="General Fitness", level="Beginner", equipment="Any", volume="Balanced"):
    """Create an approachable 3- or 4-day split with day-specific movements and recovery."""
    # If exercises is already a weekly plan list or generated via recommend_weekly_plan:
    from recommendation import recommend_weekly_plan

    # If exercises is None or empty, generate cleanly
    if not exercises:
        plan, _ = recommend_weekly_plan(goal, level, body_parts, training_days, equipment, volume=volume)
        return plan

    # If exercises are already tagged with their day/focus:
    by_focus = defaultdict(list)
    for ex in exercises:
        f = ex.get("Focus") or ex.get("BodyPart", "")
        by_focus[f.lower()].append(ex)

    DAY_SCHEDULES = {
        1: ["Monday"],
        2: ["Monday", "Thursday"],
        3: ["Monday", "Wednesday", "Friday"],
        4: ["Monday", "Tuesday", "Thursday", "Saturday"],
        5: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
        6: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
        7: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    }
    training_days = max(1, min(7, int(training_days)))
    active_days = DAY_SCHEDULES.get(training_days, ["Monday", "Wednesday", "Friday"])
    selected = body_parts or ["Chest", "Back", "Legs"]

    # Check if exercises already have distinct focus sets
    used_titles = set()
    plan = []

    day_target = 6 if len(selected) >= 2 else 4

    for position, day_name in enumerate(active_days):
        focus = selected[position % len(selected)]
        matching = by_focus.get(focus.lower(), [])
        
        day_exercises = []
        for ex in matching:
            t = ex.get("Title")
            if t and t not in used_titles:
                day_exercises.append(ex)
                used_titles.add(t)
            if len(day_exercises) == day_target:
                break

        # Fallback if focus didn't have enough pre-tagged exercises
        if len(day_exercises) < day_target:
            for ex in exercises:
                t = ex.get("Title")
                if t and t not in used_titles:
                    day_exercises.append(ex)
                    used_titles.add(t)
                if len(day_exercises) == day_target:
                    break

        if goal == "Weight Loss":
            prescription = "3 rounds; 12–15 controlled reps with 45s rest, then 15–20 min cardio"
        elif goal == "Muscle Gain":
            prescription = "3–4 sets of 8–12 controlled reps; focus on progressive overload and 90s rest"
        else:
            prescription = "3 sets of 10–12 controlled reps; balanced tempo with 60s rest"

        plan.append({
            "day": day_name,
            "day_index": position + 1,
            "focus": focus,
            "exercises": day_exercises,
            "prescription": prescription,
        })

    return plan
