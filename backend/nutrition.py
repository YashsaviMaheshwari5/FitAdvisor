"""Gym diet and nutrition planning module for FitAdvisor.

Provides evidence-based meal plans, macronutrient targets, and schedule guidelines
specifically tailored for Weight Loss (Fat Loss) and Muscle Gain (Hypertrophy).
"""

from typing import Dict, Any, Optional


AVOID_LIST = [
    {
        "name": "Cold Drinks & Sodas",
        "icon": "🥤",
        "reason": "Packed with high-fructose corn syrup and liquid calories that spike insulin and cause visceral belly fat storage.",
    },
    {
        "name": "Junk & Deep-Fried Foods",
        "icon": "🍔",
        "reason": "Rich in inflammatory trans fats, refined oils, and sodium that cause water retention and lethargy.",
    },
    {
        "name": "Excess Sugar & Sweets",
        "icon": "🍬",
        "reason": "Triggers rapid blood glucose spikes followed by severe energy crashes, driving intense cravings.",
    },
    {
        "name": "Late Night Heavy Eating",
        "icon": "⏰",
        "reason": "Consuming heavy meals right before bed disrupts REM sleep quality and suppresses overnight growth hormone release.",
    },
]

PRO_TIPS = [
    {
        "title": "Drink 3–4 Liters Water Daily",
        "icon": "💧",
        "desc": "Hydration is vital for joint lubrication, nutrient absorption, and flushing out metabolic waste from training.",
    },
    {
        "title": "7–8 Hours Quality Sleep",
        "icon": "😴",
        "desc": "Muscle tissue repair, glycogen restoration, and natural human growth hormone release peak during deep sleep.",
    },
    {
        "title": "Consistency > Perfection",
        "icon": "✅",
        "desc": "Adhering to clean eating 85% of the time consistently produces better long-term transformation than erratic strict diets.",
    },
    {
        "title": "High Protein Foundation",
        "icon": "🥩",
        "desc": "Ensure every meal contains a quality protein source (1.6g to 2.2g per kg of body weight) to fuel recovery.",
    },
]


def calculate_nutrition_profile(
    weight_kg: float,
    height_cm: float,
    age: int,
    goal: str = "Muscle Gain",
    level: str = "Beginner",
) -> Dict[str, Any]:
    """Calculate personalized BMR, TDEE, calories, and macronutrient breakdown."""
    # Ensure sane fallbacks
    weight = max(35.0, min(float(weight_kg or 70.0), 250.0))
    height = max(120.0, min(float(height_cm or 175.0), 230.0))
    user_age = max(14, min(int(age or 25), 90))

    # Mifflin-St Jeor formula baseline BMR
    bmr = 10 * weight + 6.25 * height - 5 * user_age + 5

    # Moderately active gym-goer multiplier
    tdee = bmr * 1.45

    goal_clean = (goal or "").strip().lower()
    if "loss" in goal_clean or "weight" in goal_clean:
        target_calories = max(1400, round(tdee - 450))
        protein_g = round(weight * 2.0)
        fat_g = round((target_calories * 0.25) / 9)
        carbs_g = max(60, round((target_calories - (protein_g * 4 + fat_g * 9)) / 4))
        strategy_desc = "300–500 kcal deficit with high protein to protect lean muscle tissue while targeting fat stores."
        water_l = 3.5
    elif "muscle" in goal_clean or "gain" in goal_clean:
        target_calories = round(tdee + 350)
        protein_g = round(weight * 2.1)
        fat_g = round((target_calories * 0.25) / 9)
        carbs_g = max(120, round((target_calories - (protein_g * 4 + fat_g * 9)) / 4))
        strategy_desc = "Lean 300–400 kcal surplus packed with clean carbohydrates to fuel progressive overload and hypertrophy."
        water_l = 4.0
    else:
        target_calories = round(tdee)
        protein_g = round(weight * 1.8)
        fat_g = round((target_calories * 0.25) / 9)
        carbs_g = max(100, round((target_calories - (protein_g * 4 + fat_g * 9)) / 4))
        strategy_desc = "Balanced maintenance intake ensuring optimal workout energy and metabolic vitality."
        water_l = 3.5

    return {
        "bmr": round(bmr),
        "tdee": round(tdee),
        "calories": target_calories,
        "protein": protein_g,
        "carbs": carbs_g,
        "fats": fat_g,
        "water_liters": water_l,
        "strategy": strategy_desc,
    }


def get_diet_plans(user_profile: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Return structured meal plans for Weight Loss and Muscle Gain, both Veg and Non-Veg."""
    profile = user_profile or {}
    weight = profile.get("weight_kg", 70.0)
    height = profile.get("height_cm", 175.0)
    age = profile.get("age", 25)
    current_goal = profile.get("goal", "Muscle Gain")

    macros_loss = calculate_nutrition_profile(weight, height, age, goal="Weight Loss")
    macros_gain = calculate_nutrition_profile(weight, height, age, goal="Muscle Gain")
    macros_general = calculate_nutrition_profile(weight, height, age, goal="General Fitness")

    # 1. WEIGHT LOSS PLAN (6 Structured Meals matching reference format)
    weight_loss_meals = [
        {
            "meal_name": "Breakfast",
            "time_badge": "8–9 AM",
            "purpose_badge": "Energy + Protein Start",
            "icon": "🍳",
            "non_veg": [
                "3–4 Boiled Eggs (2 whole yolks + 2 whites)",
                "2 Slices Whole Wheat / Brown Bread OR 1 Multigrain Roti",
                "1 Cup Black Tea or Green Tea (without sugar)",
            ],
            "veg": [
                "100g Low-fat Paneer Bhurji OR 1 Bowl Sprouted Moong Salad",
                "2 Slices Whole Wheat / Brown Bread OR 1 Multigrain Roti",
                "1 Cup Green Tea (without sugar)",
            ],
            "calories": "~350 kcal",
            "protein": "24g",
            "goal_tip": "High morning protein stabilizes ghrelin (hunger hormone) and keeps you satisfied until mid-day.",
        },
        {
            "meal_name": "Mid-Morning Snack",
            "time_badge": "11 AM",
            "purpose_badge": "Keeps Metabolism Active",
            "icon": "🍎",
            "non_veg": [
                "1 Medium Fresh Apple OR 1 Small Banana",
                "Handful of Raw Almonds (8–10 nuts) + 2 Walnuts",
            ],
            "veg": [
                "1 Medium Fresh Apple OR 1 Small Banana",
                "Handful of Raw Almonds (8–10 nuts) + 2 Walnuts",
            ],
            "calories": "~170 kcal",
            "protein": "4g",
            "goal_tip": "Low-glycemic fruit fibers and essential fatty acids maintain stable blood glucose levels.",
        },
        {
            "meal_name": "Lunch",
            "time_badge": "2–3 PM",
            "purpose_badge": "Clean Carbs + Protein Combo",
            "icon": "🥗",
            "non_veg": [
                "150g Grilled, Boiled, or Air-Fried Chicken Breast OR Fish Fillet",
                "1–2 Multigrain Roti OR 1 Small Cup Brown / Basmati Rice",
                "1 Bowl Yellow Daal or Lentils",
                "Fresh Rainbow Salad (Cucumber, Carrot, Tomato, Onion with lemon juice)",
            ],
            "veg": [
                "120g Tofu OR Low-Fat Paneer Curry (cooked in minimal olive oil)",
                "1–2 Multigrain Roti OR 1 Small Cup Brown Rice",
                "1 Bowl Thick Daal, Rajma, or Chhole",
                "Fresh Rainbow Salad (Cucumber, Carrot, Tomato, Onion with lemon)",
            ],
            "calories": "~490 kcal",
            "protein": "38g",
            "goal_tip": "Prioritize lean protein and raw salad vegetables first before consuming the rotis/rice.",
        },
        {
            "meal_name": "Pre-Workout",
            "time_badge": "5 PM",
            "purpose_badge": "Boost Energy for Workout",
            "icon": "⚡",
            "non_veg": [
                "1 Ripe Banana (easily digestible clean glycogen)",
                "1 Cup Black Coffee (optional; natural caffeine boost, no sugar/milk)",
            ],
            "veg": [
                "1 Ripe Banana (easily digestible clean glycogen)",
                "1 Cup Black Coffee (optional; natural caffeine boost, no sugar/milk)",
            ],
            "calories": "~110 kcal",
            "protein": "1g",
            "goal_tip": "Natural fruit sugars + caffeine enhance nitric oxide release, vascular focus, and fat oxidation during your workout.",
        },
        {
            "meal_name": "Post-Workout",
            "time_badge": "7 PM",
            "purpose_badge": "Muscle Recovery Important",
            "icon": "🥛",
            "non_veg": [
                "2–3 Boiled Egg Whites OR 1 Scoop Whey Protein in water",
                "1 Glass Skimmed Milk OR Light Buttermilk (Chaas)",
            ],
            "veg": [
                "1 Scoop Whey or Plant-Based Protein in water",
                "1 Glass Skimmed Milk OR 40g Roasted Chana (Bengal Gram)",
            ],
            "calories": "~220 kcal",
            "protein": "26g",
            "goal_tip": "Consuming bioavailable protein within 45 minutes of training halts muscle breakdown without excess calories.",
        },
        {
            "meal_name": "Dinner",
            "time_badge": "9 PM",
            "purpose_badge": "Light but High Protein",
            "icon": "🍲",
            "non_veg": [
                "150g Grilled Chicken Breast, Fish, or 3 Egg White Omelette",
                "Steamed / Sautéed Green Vegetables (Broccoli, French Beans, Zucchini)",
                "Generous Fresh Cucumber & Tomato Salad",
                "⚠️ Note: NO Roti or Rice for Fat Loss goal at night!",
            ],
            "veg": [
                "120g Grilled Paneer Tikka or Soya Chunks Stir-fry",
                "1 Bowl Clear Vegetable Soup or Thick Daal",
                "Generous Fresh Cucumber & Carrot Salad",
                "⚠️ Note: NO Roti or Rice for Fat Loss goal at night!",
            ],
            "calories": "~340 kcal",
            "protein": "32g",
            "goal_tip": "Removing starchy carbs at dinner keeps overnight insulin low, triggering elevated nocturnal fat burning.",
        },
    ]

    # 2. MUSCLE GAIN PLAN (6 Structured Meals matching reference format)
    muscle_gain_meals = [
        {
            "meal_name": "Breakfast",
            "time_badge": "8–9 AM",
            "purpose_badge": "Energy + Protein Start",
            "icon": "🍳",
            "non_veg": [
                "4 Boiled Eggs (3 whole yolks + 1 white) OR 3-Egg Omelette",
                "2–3 Slices 100% Whole Wheat Bread with 1 Tbsp Natural Peanut Butter",
                "1 Bowl Rolled Oats cooked in Milk with 1 Sliced Banana & Honey",
                "1 Cup Green Tea or Milk Tea",
            ],
            "veg": [
                "150g Fresh Paneer Bhurji OR Tofu Scramble",
                "2 Slices Whole Wheat Bread with 1 Tbsp Natural Peanut Butter",
                "1 Bowl Rolled Oats cooked in Milk with Sliced Banana, Raisins & Honey",
                "1 Cup Green Tea or Milk Tea",
            ],
            "calories": "~640 kcal",
            "protein": "38g",
            "goal_tip": "Fuel up early to switch the body out of nocturnal catabolism and supply amino acids for muscle protein synthesis.",
        },
        {
            "meal_name": "Mid-Morning Snack",
            "time_badge": "11 AM",
            "purpose_badge": "Keeps Metabolism Active",
            "icon": "🍎",
            "non_veg": [
                "1 Large Banana AND 1 Fresh Apple",
                "Handful of Raw Almonds (12–15 nuts) + 3 Walnuts + Pumpkin Seeds",
            ],
            "veg": [
                "1 Large Banana AND 1 Fresh Apple",
                "Handful of Raw Almonds (12–15 nuts) + 3 Walnuts + Pumpkin Seeds",
            ],
            "calories": "~290 kcal",
            "protein": "7g",
            "goal_tip": "High micronutrient density and clean caloric density keep your body in a consistent anabolic environment.",
        },
        {
            "meal_name": "Lunch",
            "time_badge": "2–3 PM",
            "purpose_badge": "Clean Carbs + Protein Combo",
            "icon": "🥗",
            "non_veg": [
                "180g–200g Grilled, Baked, or Curried Chicken Breast / Fish",
                "2–3 Multigrain Rotis AND 1 Bowl Steamed Basmati or Brown Rice",
                "1 Bowl Thick Daal, Rajma, or Chhole",
                "1 Bowl Plain Curd (Yogurt) + Fresh Cucumber & Carrot Salad",
            ],
            "veg": [
                "160g Soya Chunks Curry OR 150g Paneer / Tofu Curry",
                "2–3 Multigrain Rotis AND 1 Bowl Steamed Rice",
                "1 Bowl Thick Daal, Rajma, or Chhole",
                "1 Bowl Plain Curd (Yogurt) + Fresh Cucumber & Carrot Salad",
            ],
            "calories": "~760 kcal",
            "protein": "50g",
            "goal_tip": "The combination of complex carbs and complete protein replenishes intramuscular glycogen stores for heavy lifting.",
        },
        {
            "meal_name": "Pre-Workout",
            "time_badge": "5 PM",
            "purpose_badge": "Boost Energy for Workout",
            "icon": "⚡",
            "non_veg": [
                "1–2 Bananas OR 2 Slices Brown Bread with 1 Tbsp Peanut Butter",
                "1 Cup Black Coffee (optional; clean caffeine for mental drive)",
            ],
            "veg": [
                "1–2 Bananas OR 2 Slices Brown Bread with 1 Tbsp Peanut Butter",
                "1 Cup Black Coffee (optional; clean caffeine for mental drive)",
            ],
            "calories": "~230 kcal",
            "protein": "5g",
            "goal_tip": "Easily digestible carbs ensure high cellular ATP availability for high-volume progressive overload.",
        },
        {
            "meal_name": "Post-Workout",
            "time_badge": "7 PM",
            "purpose_badge": "Muscle Recovery Important",
            "icon": "🥛",
            "non_veg": [
                "1 Scoop Whey Protein in Water/Milk OR 3 Boiled Eggs",
                "1 Glass Full Cream / Tone Milk",
                "1 Banana OR 3–4 Dates (for rapid glycogen refilling)",
            ],
            "veg": [
                "1 Scoop Whey or Plant Protein in 250ml Milk",
                "1 Glass Tone Milk + 40g Roasted Chana or Sattu Drink",
                "1 Banana OR 3–4 Dates (for rapid glycogen refilling)",
            ],
            "calories": "~390 kcal",
            "protein": "36g",
            "goal_tip": "High-leucine protein paired with fast carbs triggers an insulin response that shuttles nutrients directly into trained muscles.",
        },
        {
            "meal_name": "Dinner",
            "time_badge": "9 PM",
            "purpose_badge": "Light but High Protein",
            "icon": "🍲",
            "non_veg": [
                "180g Grilled Chicken Breast, Fish Fillet, or Mutton (lean)",
                "1–2 Multigrain Rotis OR 1 Cup Quinoa / Brown Rice",
                "Steamed Vegetables (Broccoli, Peas, Carrots) with Olive Oil",
                "Fresh Salad Bowl (Cucumber, Tomato, Greens)",
            ],
            "veg": [
                "150g Grilled Paneer Tikka or Tofu Stir-Fry with Mixed Veggies",
                "1–2 Multigrain Rotis OR 1 Cup Brown Rice",
                "1 Bowl Thick Yellow Daal",
                "Fresh Salad Bowl (Cucumber, Tomato, Greens)",
            ],
            "calories": "~590 kcal",
            "protein": "44g",
            "goal_tip": "1–2 rotis are included to sustain nitrogen balance and provide slow, steady energy while you sleep.",
        },
    ]

    # 3. GENERAL FITNESS & LONGEVITY PLAN (6 Balanced Feedings)
    general_fitness_meals = [
        {
            "meal_name": "Breakfast",
            "time_badge": "8–9 AM",
            "purpose_badge": "Energy + Protein Start",
            "icon": "🍳",
            "non_veg": [
                "3 Boiled Eggs (2 whole yolks + 1 white) OR 2-Egg Vegetable Omelette",
                "2 Slices Whole Grain Toast OR 1 Multigrain Roti",
                "1 Cup Green Tea, Black Coffee, or Warm Lemon Water",
            ],
            "veg": [
                "100g Low-fat Paneer Bhurji OR 1 Bowl Sprouted Moong Salad",
                "2 Slices Whole Grain Toast OR 1 Multigrain Roti",
                "1 Cup Green Tea or Warm Lemon Honey Water",
            ],
            "calories": "~420 kcal",
            "protein": "26g",
            "goal_tip": "A balanced 1:1 ratio of unrefined carbs to complete protein maintains morning alertness and stable blood glucose.",
        },
        {
            "meal_name": "Mid-Morning Snack",
            "time_badge": "11 AM",
            "purpose_badge": "Keeps Metabolism Active",
            "icon": "🍎",
            "non_veg": [
                "1 Seasonal Fresh Fruit (Apple, Orange, Papaya, or Pomegranate)",
                "Handful of Raw Mixed Nuts (8–10 Almonds, 2 Walnuts, Pumpkin & Chia Seeds)",
            ],
            "veg": [
                "1 Seasonal Fresh Fruit (Apple, Orange, Papaya, or Pomegranate)",
                "Handful of Raw Mixed Nuts (8–10 Almonds, 2 Walnuts, Pumpkin & Chia Seeds)",
            ],
            "calories": "~190 kcal",
            "protein": "5g",
            "goal_tip": "Antioxidant-rich whole fruit fibers paired with heart-healthy omega-3s support sustained cardiovascular energy.",
        },
        {
            "meal_name": "Lunch",
            "time_badge": "2–3 PM",
            "purpose_badge": "Clean Carbs + Protein Combo",
            "icon": "🥗",
            "non_veg": [
                "150g Grilled, Baked, or Curried Chicken Breast / Fish Fillet",
                "1–2 Multigrain Rotis AND/OR 1 Medium Bowl Brown / Steamed Rice",
                "1 Bowl Yellow / Black Daal or Mixed Lentil Curry",
                "Fresh Rainbow Salad (Cucumber, Beetroot, Carrot, Tomato) + 1 Cup Probiotic Curd",
            ],
            "veg": [
                "120g Fresh Paneer, Tofu, or Soya Chunks Curry",
                "1–2 Multigrain Rotis AND/OR 1 Medium Bowl Brown Rice",
                "1 Bowl Thick Daal, Rajma, or Chhole",
                "Fresh Rainbow Salad + 1 Cup Probiotic Curd (Yogurt)",
            ],
            "calories": "~580 kcal",
            "protein": "38g",
            "goal_tip": "The optimal vitality plate: 1/2 raw vegetables and salad, 1/4 clean protein, and 1/4 unrefined complex carbs.",
        },
        {
            "meal_name": "Pre-Workout / Afternoon Snack",
            "time_badge": "5 PM",
            "purpose_badge": "Boost Energy for Workout",
            "icon": "⚡",
            "non_veg": [
                "1 Fresh Banana OR 1 Apple with a small handful of Roasted Chana",
                "1 Cup Green Tea or Black Coffee (no refined sugar)",
            ],
            "veg": [
                "1 Fresh Banana OR 1 Apple with a small handful of Roasted Chana",
                "1 Cup Green Tea or Black Coffee (no refined sugar)",
            ],
            "calories": "~140 kcal",
            "protein": "3g",
            "goal_tip": "Light natural carbohydrates replenish glycogen stores without causing any digestive fullness during workouts.",
        },
        {
            "meal_name": "Post-Workout",
            "time_badge": "7 PM",
            "purpose_badge": "Muscle Recovery Important",
            "icon": "🥛",
            "non_veg": [
                "2 Boiled Eggs OR 1 Scoop Whey / Plant Protein in water",
                "1 Glass Low-Fat Milk OR Chaas (Spiced Buttermilk)",
            ],
            "veg": [
                "1 Scoop Plant or Whey Protein in water (or 1 Glass Skimmed Milk)",
                "40g Boiled Chickpeas (Sprouts) OR Roasted Makhana (Fox Nuts)",
            ],
            "calories": "~240 kcal",
            "protein": "25g",
            "goal_tip": "Rehydrates with vital minerals and supplies essential amino acids to accelerate tissue repair and joint comfort.",
        },
        {
            "meal_name": "Dinner",
            "time_badge": "9 PM",
            "purpose_badge": "Light but High Protein",
            "icon": "🍲",
            "non_veg": [
                "150g Grilled Fish, Chicken Breast, or 3-Egg White Scramble",
                "1 Multigrain Roti (Optional based on daily activity)",
                "1 Bowl Mixed Vegetable Soup or Sautéed Greens (Broccoli, Beans, Carrots)",
                "Large Fresh Salad with fresh lemon juice and olive oil drizzle",
            ],
            "veg": [
                "120g Grilled Paneer Tikka or Soya Chunks Stir-fry with Veggies",
                "1 Multigrain Roti (Optional based on daily activity)",
                "1 Bowl Light Moong Daal Soup",
                "Large Fresh Salad with fresh lemon juice and seeds",
            ],
            "calories": "~420 kcal",
            "protein": "32g",
            "goal_tip": "Easy-to-digest lean proteins and steamed vegetables optimize gut motility and promote deep restorative sleep.",
        },
    ]

    return {
        "current_goal": current_goal,
        "weight_loss": {
            "title": "Fat Loss & Muscle Retention",
            "tagline": "Caloric Deficit • High Protein • Zero Night Starch",
            "macros": macros_loss,
            "meals": weight_loss_meals,
        },
        "muscle_gain": {
            "title": "Muscle Gain & Hypertrophy",
            "tagline": "Clean Caloric Surplus • Progressive Fuel • High Nitrogen Balance",
            "macros": macros_gain,
            "meals": muscle_gain_meals,
        },
        "general_fitness": {
            "title": "General Fitness & Health",
            "tagline": "Balanced Maintenance • Sustained Vitality • Clean Whole Foods",
            "macros": macros_general,
            "meals": general_fitness_meals,
        },
        "avoid_list": AVOID_LIST,
        "pro_tips": PRO_TIPS,
        "motto": "YOUR DIET IS 80% OF YOUR RESULTS",
        "bottom_banner": "★ STAY CONSISTENT, RESULTS WILL FOLLOW!",
    }

