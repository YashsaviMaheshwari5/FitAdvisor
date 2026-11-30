"""Workout recommendations and day-wise split generator for FitAdvisor."""

import pandas as pd
from database import get_exercise_catalogue
from exercise_videos import get_exercise_video_id


IMAGE_FOR_PART = {
    "Chest": "images/exercise-push.png",
    "Back": "images/exercise-pull.png",
    "Legs": "images/exercise-legs.png",
    "Shoulders": "images/body-shoulders.png",
    "Biceps": "images/body-biceps.png",
    "Triceps": "images/body-triceps.png",
    "Core": "images/body-core.png",
    "Glutes": "images/body-glutes.png",
}

EQUIPMENT_DISPLAY_MAP = {
    "bodyweight": "Bodyweight",
    "dumbbell": "Dumbbell",
    "barbell": "Barbell",
    "ez_bar": "EZ Bar",
    "trap_bar": "Trap Bar",
    "cable": "Cable",
    "kettlebell": "Kettlebell",
    "pull_up_bar": "Pull-Up Bar",
    "smith_machine": "Smith Machine",
    "loop_band": "Resistance Loop",
    "resistance_band": "Resistance Band",
    "suspension_trainer": "TRX / Suspension",
    "flat_bench": "Flat Bench",
    "rings": "Gymnastic Rings",
    "stability_ball": "Stability Ball",
    "leg_press": "Leg Press Machine",
    "dip_station": "Dip Station",
    "leg_curl": "Leg Curl Machine",
    "leg_extension": "Leg Extension Machine",
    "shoulder_press_machine": "Shoulder Press Machine",
    "chest_press_machine": "Chest Press Machine",
    "lat_pulldown_machine": "Lat Pulldown Machine",
    "ab_wheel": "Ab Wheel",
    "air_bike": "Air Bike",
    "elliptical": "Elliptical",
    "treadmill": "Treadmill",
}


def normalize_level(level):
    """Map UI level options to dataset difficulty names."""
    if not level:
        return "beginner"
    lvl = str(level).strip().lower()
    if lvl in ("expert", "advanced"):
        return "advanced"
    if lvl == "intermediate":
        return "intermediate"
    return "beginner"


def format_level_display(level_str):
    """User-friendly level label."""
    lvl = str(level_str).strip().lower()
    if lvl == "advanced":
        return "Expert / Advanced"
    if lvl == "intermediate":
        return "Intermediate"
    return "Beginner"


def format_equipment_display(eq_str):
    """Format equipment identifier into readable English."""
    if not eq_str:
        return "Bodyweight"
    eq_lower = str(eq_str).strip().lower()
    if eq_lower in EQUIPMENT_DISPLAY_MAP:
        return EQUIPMENT_DISPLAY_MAP[eq_lower]
    return eq_lower.replace("_", " ").title()


def get_body_part_mask(df, part):
    """Return boolean mask for matching the requested body part focus."""
    if not part or part == "Any":
        return pd.Series(True, index=df.index)

    p = str(part).strip().lower()
    bp = df["BodyPart"].astype(str).str.lower()
    pm = df["PrimaryMuscles"].astype(str).str.lower()
    title = df["Title"].astype(str).str.lower()

    if p == "chest":
        return (bp == "chest") | pm.str.contains("pectoralis", na=False) | title.str.contains("bench press|chest fly|push up|push-up", na=False)

    if p == "back":
        return (
            (bp == "back")
            | pm.str.contains("latissimus|rhomboid|trapezius|erector_spinae", na=False)
            | title.str.contains("pull up|pull-up|lat pulldown|row|deadlift", na=False)
        )

    if p == "legs":
        return (
            bp.isin(["upper_legs", "lower_legs"])
            | pm.str.contains("quadriceps|hamstrings|gluteus|gastrocnemius|soleus|adductors|abductors", na=False)
            | title.str.contains("squat|leg press|lunge|calf raise", na=False)
        )

    if p == "shoulders":
        return (
            (bp == "shoulders")
            | pm.str.contains("deltoid", na=False)
            | title.str.contains("overhead press|shoulder press|lateral raise|front raise|arnold", na=False)
        )

    if p == "biceps":
        return (
            pm.str.contains("biceps|brachialis", na=False)
            | ((bp == "upper_arms") & title.str.contains("curl", na=False))
            | title.str.contains("bicep|chin up|chin-up", na=False)
        )

    if p == "triceps":
        return (
            pm.str.contains("triceps", na=False)
            | ((bp == "upper_arms") & title.str.contains("tricep|extension|dip|skull", na=False))
            | title.str.contains("tricep|pushdown|dip", na=False)
        )

    if p == "core":
        return (
            (bp == "core")
            | pm.str.contains("abdominis|obliques|transverse", na=False)
            | title.str.contains("plank|crunch|leg raise|rollout|pike|russian twist", na=False)
        )

    if p == "glutes":
        return (
            pm.str.contains("gluteus|abductors", na=False)
            | ((bp == "upper_legs") & title.str.contains("hip thrust|glute|bridge|kickback", na=False))
            | title.str.contains("hip thrust|glute bridge", na=False)
        )

    # General fallback
    return (bp == p) | pm.str.contains(p, na=False) | title.str.contains(p, na=False)


def matches_equipment(eq_val, target_eq):
    """Check if exercise equipment meets the user's equipment setting."""
    if not target_eq or str(target_eq).strip().lower() in ("any", "all", "full gym"):
        return True

    eq_str = str(eq_val).strip().lower()
    target = str(target_eq).strip().lower()

    if target == "bodyweight":
        return eq_str in ("bodyweight", "none", "", "pull_up_bar", "dip_station")

    if target == "dumbbell":
        return "dumbbell" in eq_str

    if target == "barbell":
        return any(b in eq_str for b in ("barbell", "ez_bar", "trap_bar", "smith_machine"))

    if target == "cable":
        return "cable" in eq_str

    if target == "machine":
        return any(m in eq_str for m in ("machine", "press", "station", "curl", "extension", "hack_squat", "leg_press", "pulldown", "pec_deck"))

    return target in eq_str


def load_clean_catalogue():
    """Load and format the exercise DataFrame from the database."""
    raw = get_exercise_catalogue()
    df = pd.DataFrame(raw)

    for col in ("Title", "Desc", "Type", "BodyPart", "Equipment", "Level", "PrimaryMuscles", "Instructions"):
        if col not in df.columns:
            df[col] = ""
        else:
            df[col] = df[col].fillna("").astype(str).str.strip()

    if "image_url" not in df.columns:
        df["image_url"] = ""
    else:
        df["image_url"] = df["image_url"].fillna("").astype(str).str.strip()

    if "image_source" not in df.columns:
        df["image_source"] = ""
    else:
        df["image_source"] = df["image_source"].fillna("").astype(str).str.strip()

    return df


def select_day_exercises(df, focus, level, goal, equipment, used_titles=None, count=4):
    """Pick `count` distinct exercises specifically targeting the given `focus`."""
    if used_titles is None:
        used_titles = set()

    # 1. Focus mask
    focus_mask = get_body_part_mask(df, focus)
    focus_pool = df[focus_mask].copy()

    if focus_pool.empty:
        focus_pool = df.copy()

    # 2. Level priority order
    norm_level = normalize_level(level)
    if norm_level == "advanced":
        level_order = ["advanced", "intermediate", "beginner"]
    elif norm_level == "intermediate":
        level_order = ["intermediate", "advanced", "beginner"]
    else:
        level_order = ["beginner", "intermediate", "advanced"]

    # 3. Equipment filter
    eq_mask = focus_pool["Equipment"].apply(lambda eq: matches_equipment(eq, equipment))
    eq_pool = focus_pool[eq_mask]
    if len(eq_pool) < count:
        # Fallback to entire focus pool if equipment filter is too tight
        eq_pool = focus_pool

    # 4. Goal preference (cardio/strength for weight loss, strength/olympic for muscle gain)
    if goal == "Weight Loss":
        goal_pool = eq_pool[eq_pool["Type"].str.lower().isin(["cardio", "strength", "plyometrics"])]
    elif goal == "Muscle Gain":
        goal_pool = eq_pool[eq_pool["Type"].str.lower().isin(["strength", "olympic"])]
    else:
        goal_pool = eq_pool

    if len(goal_pool) < count:
        goal_pool = eq_pool

    # 5. Select exercises iterating through prioritized levels and avoiding used exercises
    selected_rows = []

    def gather_from_pool(pool):
        for lvl in level_order:
            lvl_candidates = pool[pool["Level"].str.lower() == lvl]
            for _, row in lvl_candidates.iterrows():
                title = row["Title"]
                if title and title not in used_titles:
                    used_titles.add(title)
                    selected_rows.append(row)
                    if len(selected_rows) == count:
                        return True
        return False

    # Try strict goal pool first
    done = gather_from_pool(goal_pool)

    # If still need more, try entire eq_pool
    if not done:
        done = gather_from_pool(eq_pool)

    # If still need more, allow bodyweight/any from focus pool
    if not done:
        done = gather_from_pool(focus_pool)

    # If still need more (very rare), allow duplicates or general pool
    if len(selected_rows) < count:
        for _, row in focus_pool.iterrows():
            if len(selected_rows) == count:
                break
            selected_rows.append(row)

    # 6. Prescriptions and metadata
    sets_by_level = {
        "beginner": 3,
        "intermediate": 3,
        "advanced": 4,
    }
    reps_by_goal = {
        "Weight Loss": "12–15 reps",
        "Muscle Gain": "8–12 reps",
        "General Fitness": "10–12 reps",
    }

    result = []
    for row in selected_rows:
        item = row.to_dict()
        lvl_key = normalize_level(item.get("Level", "beginner"))
        item["Sets"] = sets_by_level.get(lvl_key, 3)
        item["Reps"] = reps_by_goal.get(goal, "10–12 reps")
        item["VideoId"] = get_exercise_video_id(item.get("Title", ""), item.get("BodyPart", ""))
        item["ImageUrl"] = item.get("image_url", "")
        item["ImageSource"] = item.get("image_source", "")
        item["Image"] = IMAGE_FOR_PART.get(focus, "images/exercise-push.png")
        item["DisplayLevel"] = format_level_display(item.get("Level", ""))
        item["DisplayEquipment"] = format_equipment_display(item.get("Equipment", ""))
        item["Focus"] = focus
        result.append(item)

    return result


def distribute_body_parts_to_days(selected_parts, num_days):
    """Distribute selected muscle groups across days so that each muscle group gets dedicated training without unwanted repetition."""
    if not selected_parts:
        return [["Chest", "Back", "Legs"][:num_days][i:i + 1] for i in range(num_days)]

    # Standard synergistic anatomical ordering
    synergy_order = ["Chest", "Shoulders", "Triceps", "Back", "Biceps", "Legs", "Glutes", "Core"]
    sorted_parts = [p for p in synergy_order if p in selected_parts]
    for p in selected_parts:
        if p not in sorted_parts:
            sorted_parts.append(p)

    n_parts = len(sorted_parts)

    # 1. Single-day full session
    if num_days <= 1:
        return [list(sorted_parts)]

    # 2. Canonical splits when all 8 body parts are selected:
    if n_parts == 8:
        if num_days == 2:
            return [
                ["Chest", "Back", "Shoulders", "Biceps", "Triceps"],
                ["Legs", "Glutes", "Core"],
            ]
        elif num_days == 3:
            return [
                ["Chest", "Shoulders", "Triceps"],
                ["Back", "Biceps"],
                ["Legs", "Glutes", "Core"],
            ]
        elif num_days == 4:
            return [
                ["Chest", "Triceps"],
                ["Back", "Biceps"],
                ["Legs", "Glutes"],
                ["Shoulders", "Core"],
            ]
        elif num_days == 5:
            return [
                ["Chest"],
                ["Back"],
                ["Legs", "Glutes"],
                ["Shoulders"],
                ["Biceps", "Triceps", "Core"],
            ]
        elif num_days == 6:
            return [
                ["Chest", "Triceps"],
                ["Back", "Biceps"],
                ["Legs", "Glutes"],
                ["Shoulders", "Triceps"],
                ["Back", "Biceps"],
                ["Legs", "Core"],
            ]
        elif num_days >= 7:
            return [
                ["Chest"],
                ["Back"],
                ["Legs"],
                ["Shoulders"],
                ["Biceps", "Triceps"],
                ["Glutes"],
                ["Core"],
            ][:num_days]

    # 3. If exactly 1 body part selected:
    if n_parts == 1:
        return [[sorted_parts[0]] for _ in range(num_days)]

    # 4. If exactly 2 body parts selected (e.g. Chest & Triceps):
    if n_parts == 2:
        if num_days == 2:
            return [[sorted_parts[0]], [sorted_parts[1]]]
        return [list(sorted_parts) for _ in range(num_days)]

    # 5. If number of selected parts matches number of days:
    if n_parts == num_days:
        return [[p] for p in sorted_parts]

    # 6. More parts than days (n_parts > num_days):
    # Group synergistically so each muscle group appears on EXACTLY ONE DAY (zero repetition).
    if n_parts > num_days:
        synergy_pairs = [
            ("Back", "Biceps"),        # Pull synergy
            ("Chest", "Triceps"),      # Push synergy
            ("Legs", "Glutes"),        # Lower synergy
            ("Shoulders", "Core"),     # Accessory / core
            ("Chest", "Shoulders"),    # Push compound
            ("Legs", "Core"),          # Lower + core
            ("Biceps", "Triceps"),     # Arms
            ("Shoulders", "Triceps"),  # Push accessory
        ]
        groups = [[p] for p in sorted_parts]
        for p1, p2 in synergy_pairs:
            if len(groups) <= num_days:
                break
            idx1 = next((i for i, g in enumerate(groups) if p1 in g), None)
            idx2 = next((i for i, g in enumerate(groups) if p2 in g), None)
            if idx1 is not None and idx2 is not None and idx1 != idx2:
                # Merge if combined size is at most 4
                if len(groups[idx1]) + len(groups[idx2]) <= 4:
                    merged = groups[idx1] + groups[idx2]
                    first_idx, second_idx = min(idx1, idx2), max(idx1, idx2)
                    groups.pop(second_idx)
                    groups[first_idx] = merged

        while len(groups) > num_days:
            groups.sort(key=lambda g: len(g))
            merged = groups[0] + groups[1]
            groups = groups[2:] + [merged]

        def group_sort_key(g):
            return min(synergy_order.index(p) if p in synergy_order else 99 for p in g)

        groups.sort(key=group_sort_key)
        return groups

    # 7. Fewer parts than days (n_parts < num_days):
    day_groups = []
    for i in range(num_days):
        day_groups.append([sorted_parts[i % n_parts]])
    return day_groups


MAJOR_PARTS = {"chest", "back", "legs"}
MODERATE_PARTS = {"shoulders", "glutes"}
MINOR_PARTS = {"biceps", "triceps", "core"}


def get_exercise_counts_for_parts(sub_parts, total_selected_parts=1, level="Beginner", volume="Balanced"):
    """
    Manage the number of exercises allocated to each body part:
    - If focused on 2 or more body parts overall: ALWAYS exactly 6 exercises total per session.
    - If focused on only 1 body part overall: 4–5 exercises.
    """
    n = len(sub_parts)
    if n == 0:
        return []

    # Single body part for this day:
    if n == 1:
        if total_selected_parts >= 2:
            return [6]  # Multi-part routine gives 6 exercises per session
        p = sub_parts[0].lower()
        if p in MAJOR_PARTS:
            return [5]
        elif p in MODERATE_PARTS:
            return [4]
        else:
            return [4]

    # WHEN FOCUSED ON 2 OR MORE BODY PARTS -> EXACTLY 6 EXERCISES TOTAL:
    # 1. Exactly 2 body parts (e.g., Chest & Triceps, Back & Biceps, Legs & Glutes, Shoulders & Core)
    if n == 2:
        p1, p2 = sub_parts[0].lower(), sub_parts[1].lower()
        # Major + Minor/Moderate: 4 for major muscle + 2 for supporting muscle = 6 exercises
        if p1 in MAJOR_PARTS and p2 not in MAJOR_PARTS:
            return [4, 2]
        elif p2 in MAJOR_PARTS and p1 not in MAJOR_PARTS:
            return [2, 4]
        elif p1 in MODERATE_PARTS and p2 in MINOR_PARTS:
            return [3, 3]  # e.g., Shoulders: 3, Core: 3 = 6
        elif p2 in MODERATE_PARTS and p1 in MINOR_PARTS:
            return [3, 3]
        else:
            return [3, 3]  # e.g., Chest: 3, Back: 3 = 6; or Biceps: 3, Triceps: 3 = 6

    # 2. Exactly 3 body parts (e.g., Push: Chest + Shoulders + Triceps; or Legs + Glutes + Core)
    if n == 3:
        counts = []
        for p in sub_parts:
            pl = p.lower()
            if pl in MAJOR_PARTS:
                counts.append(3)  # 3 exercises for the primary major muscle
            elif pl in MODERATE_PARTS:
                counts.append(2)  # 2 exercises for moderate muscle
            else:
                counts.append(1)  # 1 exercise for minor/accessory muscle

        # Guarantee exact total of 6
        curr = sum(counts)
        if curr < 6:
            for i, p in enumerate(sub_parts):
                if p.lower() in MAJOR_PARTS:
                    counts[i] += (6 - curr)
                    break
            else:
                counts[0] += (6 - curr)
        elif curr > 6:
            excess = curr - 6
            for _ in range(excess):
                max_idx = counts.index(max(counts))
                if counts[max_idx] > 1:
                    counts[max_idx] -= 1
        return counts

    # 3. Four body parts
    if n == 4:
        counts = []
        for p in sub_parts:
            counts.append(2 if p.lower() in MAJOR_PARTS else 1)
        while sum(counts) < 6:
            for i in range(len(counts)):
                if counts[i] == 1:
                    counts[i] += 1
                    if sum(counts) == 6:
                        break
        while sum(counts) > 6:
            max_idx = counts.index(max(counts))
            counts[max_idx] -= 1
        return counts[:4]

    # 4. Five or more body parts
    counts = [1] * min(n, 6)
    while sum(counts) < 6:
        counts[0] += 1
    return counts


def recommend_weekly_plan(goal, level, body_parts, training_days, equipment="Any", volume="Balanced"):
    """Generate a cohesive, day-wise weekly workout plan with distinct daily exercises managed by body part."""
    df = load_clean_catalogue()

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
    day_names = DAY_SCHEDULES.get(training_days, ["Monday", "Wednesday", "Friday"])

    selected_parts = body_parts or ["Chest", "Back", "Legs"]
    day_part_groups = distribute_body_parts_to_days(selected_parts, len(day_names))

    used_titles = set()
    weekly_plan = []
    all_exercises = []

    for idx, (day_name, sub_parts) in enumerate(zip(day_names, day_part_groups)):
        # Calculate target exercise counts managed per body part (6 exercises for 2+ body parts)
        counts = get_exercise_counts_for_parts(
            sub_parts,
            total_selected_parts=len(selected_parts),
            level=level,
            volume=volume,
        )
        target_day_total = sum(counts)

        day_exercises = []
        part_counts = {}

        for sub_part, count in zip(sub_parts, counts):
            sub_exs = select_day_exercises(
                df=df,
                focus=sub_part,
                level=level,
                goal=goal,
                equipment=equipment,
                used_titles=used_titles,
                count=count,
            )
            day_exercises.extend(sub_exs)
            part_counts[sub_part] = len(sub_exs)

        # Fallback if somehow fewer than target_day_total exercises were found
        if len(day_exercises) < target_day_total:
            extra = select_day_exercises(
                df=df,
                focus=sub_parts[0],
                level=level,
                goal=goal,
                equipment=equipment,
                used_titles=used_titles,
                count=target_day_total - len(day_exercises),
            )
            day_exercises.extend(extra)
            part_counts[sub_parts[0]] = part_counts.get(sub_parts[0], 0) + len(extra)

        focus_label = " & ".join(sub_parts)
        if len(selected_parts) == 8:
            if "Chest" in sub_parts:
                focus_label = f"{focus_label} (Push)"
            elif "Back" in sub_parts:
                focus_label = f"{focus_label} (Pull)"
            elif "Legs" in sub_parts:
                focus_label = f"{focus_label} (Lower)"

        # Prescription text
        norm_lvl = normalize_level(level)
        if goal == "Weight Loss":
            prescription = "3 rounds; 12–15 controlled reps with 45s rest, followed by 15–20 min cardio"
        elif goal == "Muscle Gain":
            sets_text = "4 sets" if norm_lvl == "advanced" else "3–4 sets"
            prescription = f"{sets_text} of 8–12 reps; progressive overload with 90s rest between sets"
        else:
            prescription = "3 sets of 10–12 reps; controlled tempo with 60s rest between sets"

        day_dict = {
            "day": day_name,
            "day_index": idx + 1,
            "focus": focus_label,
            "prescription": prescription,
            "exercises": day_exercises,
            "part_counts": part_counts,
            "total_exercises": len(day_exercises),
        }
        weekly_plan.append(day_dict)
        all_exercises.extend(day_exercises)

    return weekly_plan, all_exercises


def recommend_exercises(goal, level, body_part=None, equipment=None):
    """Backward-compatible helper returning a flat list of exercises."""
    df = load_clean_catalogue()
    used = set()
    results = []

    parts = body_part if isinstance(body_part, (list, tuple)) else ([body_part] if body_part else ["Chest"])
    for part in parts:
        exs = select_day_exercises(
            df=df,
            focus=part,
            level=level,
            goal=goal,
            equipment=equipment,
            used_titles=used,
            count=3
        )
        results.extend(exs)

    return results[:12]
