import os
import re

import config  # Loads local .env before Flask reads its settings.
from database import (
    create_table,
    generate_missing_title_images,
    save_user,
    save_workout_result,
    get_workout_result,
    get_user_latest_workout,
    register_user,
    authenticate_user,
    get_user_by_id,
    get_all_users,
)
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_from_directory
from flask_cors import CORS
from recommendation import recommend_exercises, recommend_weekly_plan
from planner import calculate_bmi, bmi_guidance, build_weekly_plan
from ai_coach import get_ai_tip
from nutrition import get_diet_plans

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BACKEND_DIR)
FRONTEND_DIR = os.path.join(PROJECT_ROOT, "frontend")
DIST_DIR = os.path.join(FRONTEND_DIR, "dist")
TEMPLATE_DIR = os.path.join(FRONTEND_DIR, "templates")
STATIC_DIR = os.path.join(FRONTEND_DIR, "static")

app = Flask(
    __name__,
    template_folder=TEMPLATE_DIR,
    static_folder=STATIC_DIR,
)

# Used for the local project. Keep this secret outside the source code
# if you deploy the application publicly.
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "fitadvisor-local-development-key")

# Enable CORS for React frontend (Vite dev server, Vercel deployments, custom domains)
allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://fitadvisor-o030.onrender.com", 
    re.compile(r"^https:\/\/.*\.vercel\.app$"),
]
frontend_env_url = os.environ.get("FRONTEND_URL")
if frontend_env_url:
    allowed_origins.append(frontend_env_url.rstrip("/"))

CORS(
    app,
    supports_credentials=True,
    origins=allowed_origins,
)

# Cross-site cookie configuration for decoupled hosting (e.g. Vercel frontend + Render backend)
is_production = bool(
    os.environ.get("RENDER")
    or os.environ.get("FLASK_ENV") == "production"
    or os.environ.get("FRONTEND_URL")
)

app.config.update(
    SESSION_COOKIE_SAMESITE="None" if is_production else "Lax",
    SESSION_COOKIE_SECURE=True if is_production else False,
    SESSION_COOKIE_HTTPONLY=True,
)


def serve_react_if_available():
    """Helper to serve compiled React SPA from dist when available in production."""
    index_file = os.path.join(DIST_DIR, "index.html")
    if os.path.exists(index_file):
        return send_from_directory(DIST_DIR, "index.html")
    return None


@app.route("/assets/<path:path>")
def serve_dist_assets(path):
    assets_dir = os.path.join(DIST_DIR, "assets")
    if os.path.exists(os.path.join(assets_dir, path)):
        return send_from_directory(assets_dir, path)
    return jsonify({"error": "Asset not found"}), 404


@app.route("/images/<path:path>")
def serve_dist_images(path):
    img_dir = os.path.join(DIST_DIR, "images")
    if os.path.exists(os.path.join(img_dir, path)):
        return send_from_directory(img_dir, path)
    fallback_dir = os.path.join(STATIC_DIR, "images")
    if os.path.exists(os.path.join(fallback_dir, path)):
        return send_from_directory(fallback_dir, path)
    return jsonify({"error": "Image not found"}), 404


@app.route("/generated_exercises/<path:path>")
def serve_dist_generated(path):
    gen_dir = os.path.join(DIST_DIR, "generated_exercises")
    if os.path.exists(os.path.join(gen_dir, path)):
        return send_from_directory(gen_dir, path)
    fallback_dir = os.path.join(STATIC_DIR, "generated_exercises")
    if os.path.exists(os.path.join(fallback_dir, path)):
        return send_from_directory(fallback_dir, path)
    return jsonify({"error": "Generated image not found"}), 404

# Used for the local project. Keep this secret outside the source code
# if you deploy the application publicly.
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "fitadvisor-local-development-key")

BODY_PART_IMAGES = {
    "Chest": "images/exercise-push.png",
    "Back": "images/exercise-pull.png",
    "Legs": "images/exercise-legs.png",
    "Shoulders": "images/body-shoulders.png",
    "Biceps": "images/body-biceps.png",
    "Triceps": "images/body-triceps.png",
    "Core": "images/body-core.png",
    "Glutes": "images/body-glutes.png",
}


@app.context_processor
def inject_user():
    """Make current_user object available automatically in all templates."""
    user_id = session.get("user_id")
    user_name = session.get("user_name")
    user_email = session.get("user_email")
    return {
        "current_user": {
            "is_authenticated": bool(user_id),
            "id": user_id,
            "name": user_name,
            "email": user_email,
        }
    }


@app.route("/")
def home():
    react_view = serve_react_if_available()
    if react_view:
        return react_view
    return render_template("index.html")


# ==================================================
# AUTHENTICATION ROUTES (MongoDB Powered)
# ==================================================

@app.route("/register", methods=["GET", "POST"])
def register():
    """Sign up a new user account and save credentials directly to MongoDB."""
    react_view = serve_react_if_available()
    if react_view and request.method == "GET":
        return react_view

    if session.get("user_id"):
        return redirect(url_for("profile"))

    error = None
    name = ""
    email = ""

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name:
            error = "Please enter your full name."
        elif not email or "@" not in email:
            error = "Please enter a valid email address."
        elif len(password) < 6:
            error = "Password must be at least 6 characters long."
        elif password != confirm_password:
            error = "Passwords do not match. Please verify and re-enter."
        else:
            success, result = register_user(name, email, password)
            if success:
                session["user_id"] = str(result["_id"])
                session["user_name"] = result["name"]
                session["user_email"] = result["email"]
                return redirect(url_for("profile"))
            else:
                error = result

    return render_template("register.html", error=error, name=name, email=email)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Authenticate user credentials against MongoDB."""
    react_view = serve_react_if_available()
    if react_view and request.method == "GET":
        return react_view

    if session.get("user_id"):
        return redirect(url_for("profile"))

    error = None
    message = request.args.get("message")
    email = ""

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        success, result = authenticate_user(email, password)
        if success:
            session["user_id"] = str(result["_id"])
            session["user_name"] = result.get("name", "")
            session["user_email"] = result.get("email", "")

            # If user already has a saved workout in MongoDB, restore it
            if result.get("current_workout_id"):
                session["workout_id"] = str(result["current_workout_id"])
                return redirect(url_for("workouts"))

            saved_workout = get_user_latest_workout(result["_id"])
            if saved_workout and saved_workout.get("workout_id"):
                session["workout_id"] = str(saved_workout["workout_id"])
                return redirect(url_for("workouts"))

            return redirect(url_for("profile"))
        else:
            error = result

    return render_template("login.html", error=error, message=message, email=email)


@app.route("/logout")
def logout():
    """Clear active user session and redirect to login."""
    session.pop("user_id", None)
    session.pop("user_name", None)
    session.pop("user_email", None)
    session.pop("workout_id", None)
    return redirect(url_for("login", message="You have been safely logged out."))


# ==================================================
# PROFILE & WORKOUT PLANNER (MongoDB Persistence)
# ==================================================

@app.route("/profile", methods=["GET", "POST"])
def profile():
    react_view = serve_react_if_available()
    if react_view and request.method == "GET":
        return react_view

    result = None
    saved_profile = None

    # If logged in, fetch user's saved profile if available
    user_id = session.get("user_id")
    if user_id:
        user_doc = get_user_by_id(user_id)
        if user_doc and user_doc.get("profile"):
            saved_profile = user_doc["profile"]

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        age = request.form.get("age", type=int)
        goal = request.form.get("goal", "")
        level = request.form.get("level", "")
        body_parts = request.form.getlist("body_parts")
        equipment = request.form.get("equipment", "Any")
        height_cm = request.form.get("height_cm", type=float)
        weight_kg = request.form.get("weight_kg", type=float)
        training_days = request.form.get("training_days", type=int)
        session_volume = request.form.get("session_volume", "Balanced")
        diet_preference = request.form.get("diet_preference", "Vegetarian")

        if not name or age is None or not 13 <= age <= 100:
            result = {"error": "Please enter a name and a valid age."}

        elif height_cm is None or weight_kg is None or not 100 <= height_cm <= 250 or not 25 <= weight_kg <= 350:
            result = {"error": "Enter a height (100–250 cm) and weight (25–350 kg)."}

        elif training_days is None or not (1 <= training_days <= 7):
            result = {"error": "Please choose between 1 and 7 training days per week."}

        elif not body_parts or not (1 <= len(body_parts) <= len(BODY_PART_IMAGES)):
            result = {"error": "Please select at least one target body part (or select All)."}

        elif goal not in [
            "Weight Loss", "Muscle Gain", "General Fitness"
        ]:
            result = {"error": "Please select a valid fitness goal."}

        elif level not in [
            "Beginner", "Intermediate", "Expert"
        ]:
            result = {"error": "Please select a valid experience level."}

        else:
            try:
                weekly_plan, exercises = recommend_weekly_plan(
                    goal=goal,
                    level=level,
                    body_parts=body_parts,
                    training_days=training_days,
                    equipment=equipment,
                    volume=session_volume,
                )
                exercises = generate_missing_title_images(exercises)
                bmi = calculate_bmi(weight_kg, height_cm)
                bmi_label, bmi_advice = bmi_guidance(bmi, goal)

                # Bundle full profile and recommendations
                workout_dict = {
                    "name": name,
                    "age": age,
                    "goal": goal,
                    "level": level,
                    "body_parts": body_parts,
                    "equipment": equipment,
                    "session_volume": session_volume,
                    "diet_preference": diet_preference,
                    "height_cm": height_cm,
                    "weight_kg": weight_kg,
                    "bmi": bmi,
                    "bmi_label": bmi_label,
                    "bmi_advice": bmi_advice,
                    "training_days": training_days,
                    "exercises": exercises,
                    "weekly_plan": weekly_plan,
                }
                ai_tip = get_ai_tip(workout_dict, bmi, weekly_plan)
                workout_dict["ai_tip"] = ai_tip
                workout_dict["grok_tip"] = ai_tip

                # Attach personalized diet plan to the complete user record
                diet_data = get_diet_plans(workout_dict)
                workout_dict["diet_plan"] = diet_data

                # Save directly into MongoDB user_workouts and link with user account
                user_id = session.get("user_id")
                user_email = session.get("user_email")
                workout_id = save_workout_result(
                    workout_dict,
                    user_id=user_id,
                    user_email=user_email,
                )
                session["workout_id"] = workout_id

                save_user(
                    name=name,
                    age=age,
                    goal=goal,
                    level=level,
                    body_part=", ".join(body_parts),
                    equipment=equipment,
                    height_cm=height_cm,
                    weight_kg=weight_kg,
                    bmi=bmi,
                    bmi_label=bmi_label,
                    bmi_advice=bmi_advice,
                    training_days=training_days,
                    session_volume=session_volume,
                    diet_preference=diet_preference,
                    workout_id=workout_id,
                    user_id=user_id,
                    user_email=user_email,
                )

                return redirect(url_for("workouts"))

            except Exception:
                app.logger.exception("Could not generate workout")
                result = {
                    "error": (
                        "Could not generate recommendations. "
                        "Please check the dataset and try again."
                    )
                }

    return render_template(
        "profile.html",
        result=result,
        body_part_images=BODY_PART_IMAGES,
        saved_profile=saved_profile,
    )


@app.route("/workouts")
def workouts():
    """Display user's weekly workout plan retrieved from MongoDB."""
    react_view = serve_react_if_available()
    if react_view:
        return react_view

    workout_id = session.get("workout_id")
    result = get_workout_result(workout_id)

    # If no workout in session, look up user's latest saved workout from MongoDB
    if not result and session.get("user_id"):
        result = get_user_latest_workout(session["user_id"])
        if result and result.get("workout_id"):
            session["workout_id"] = result["workout_id"]

    if not result:
        return redirect(url_for("profile"))

    return render_template("workouts.html", result=result)


@app.route("/diet")
@app.route("/diet-plan")
def diet():
    """Display user's gym diet plan retrieved from MongoDB."""
    react_view = serve_react_if_available()
    if react_view:
        return react_view

    workout_id = session.get("workout_id")
    user_result = get_workout_result(workout_id)

    if not user_result and session.get("user_id"):
        user_result = get_user_latest_workout(session["user_id"])
        if user_result and user_result.get("workout_id"):
            session["workout_id"] = user_result["workout_id"]

    diet_data = get_diet_plans(user_result)
    return render_template("diet.html", diet_data=diet_data, user_result=user_result)


@app.route("/api/users")
def get_users_api():
    """Return registered user accounts from MongoDB (excluding password hashes)."""
    return jsonify(get_all_users())


# ==================================================
# REST API ENDPOINTS FOR REACT FRONTEND
# ==================================================

@app.route("/api/me", methods=["GET"])
def api_me():
    """Return current authenticated user and session state."""
    user_id = session.get("user_id")
    workout_id = session.get("workout_id")
    if user_id:
        user_doc = get_user_by_id(user_id)
        user_name = session.get("user_name") or (user_doc.get("name") if user_doc else None)
        user_email = session.get("user_email") or (user_doc.get("email") if user_doc else None)
        saved_workout_id = workout_id or (user_doc.get("current_workout_id") if user_doc else None)
        has_workout = bool(saved_workout_id)
        return jsonify({
            "authenticated": True,
            "user": {
                "id": str(user_id),
                "name": user_name,
                "email": user_email,
            },
            "has_workout": has_workout,
            "workout_id": saved_workout_id,
        })
    return jsonify({
        "authenticated": False,
        "user": None,
        "has_workout": bool(workout_id),
        "workout_id": workout_id,
    })


@app.route("/api/register", methods=["POST"])
def api_register():
    """REST API: Register user into MongoDB."""
    data = request.get_json(silent=True) or request.form or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""
    confirm_password = data.get("confirm_password") or ""

    if not name:
        return jsonify({"success": False, "error": "Please enter your full name."}), 400
    if not email or "@" not in email:
        return jsonify({"success": False, "error": "Please enter a valid email address."}), 400
    if len(password) < 6:
        return jsonify({"success": False, "error": "Password must be at least 6 characters long."}), 400
    if password != confirm_password:
        return jsonify({"success": False, "error": "Passwords do not match. Please verify and re-enter."}), 400

    success, result = register_user(name, email, password)
    if success:
        session["user_id"] = str(result["_id"])
        session["user_name"] = result["name"]
        session["user_email"] = result["email"]
        return jsonify({
            "success": True,
            "user": {
                "id": str(result["_id"]),
                "name": result["name"],
                "email": result["email"],
            }
        })
    return jsonify({"success": False, "error": str(result)}), 400


@app.route("/api/login", methods=["POST"])
def api_login():
    """REST API: Authenticate user against MongoDB credentials."""
    data = request.get_json(silent=True) or request.form or {}
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"success": False, "error": "Please enter both your email and password."}), 400

    success, result = authenticate_user(email, password)
    if success:
        session["user_id"] = str(result["_id"])
        session["user_name"] = result.get("name", "")
        session["user_email"] = result.get("email", "")

        workout_id = result.get("current_workout_id")
        if not workout_id:
            saved_workout = get_user_latest_workout(result["_id"])
            if saved_workout and saved_workout.get("workout_id"):
                workout_id = saved_workout["workout_id"]

        if workout_id:
            session["workout_id"] = str(workout_id)

        return jsonify({
            "success": True,
            "user": {
                "id": str(result["_id"]),
                "name": result.get("name", ""),
                "email": result.get("email", ""),
                "has_workout": bool(workout_id),
                "workout_id": workout_id,
            }
        })
    return jsonify({"success": False, "error": str(result)}), 401


@app.route("/api/logout", methods=["POST", "GET"])
def api_logout():
    """REST API: Clear active user session."""
    session.pop("user_id", None)
    session.pop("user_name", None)
    session.pop("user_email", None)
    session.pop("workout_id", None)
    return jsonify({"success": True, "message": "Logged out successfully."})


@app.route("/api/profile", methods=["GET", "POST"])
def api_profile():
    """REST API: Retrieve saved profile or generate and persist new workout recommendation."""
    if request.method == "GET":
        user_id = session.get("user_id")
        saved_profile = None
        if user_id:
            user_doc = get_user_by_id(user_id)
            if user_doc and user_doc.get("profile"):
                saved_profile = user_doc["profile"]
        return jsonify({
            "saved_profile": saved_profile,
            "body_part_images": BODY_PART_IMAGES,
        })

    # POST
    data = request.get_json(silent=True) or request.form or {}
    name = (data.get("name") or "").strip()
    try:
        age = int(data.get("age")) if data.get("age") is not None else None
    except (ValueError, TypeError):
        age = None

    goal = data.get("goal", "")
    level = data.get("level", "")

    body_parts = data.get("body_parts")
    if isinstance(body_parts, str):
        body_parts = [b.strip() for b in body_parts.split(",") if b.strip()]
    elif not isinstance(body_parts, list):
        body_parts = []

    equipment = data.get("equipment", "Any")
    try:
        height_cm = float(data.get("height_cm")) if data.get("height_cm") is not None else None
    except (ValueError, TypeError):
        height_cm = None

    try:
        weight_kg = float(data.get("weight_kg")) if data.get("weight_kg") is not None else None
    except (ValueError, TypeError):
        weight_kg = None

    try:
        training_days = int(data.get("training_days")) if data.get("training_days") is not None else None
    except (ValueError, TypeError):
        training_days = None

    session_volume = data.get("session_volume", "Balanced")
    diet_preference = data.get("diet_preference", "Vegetarian")

    if not name or age is None or not 13 <= age <= 100:
        return jsonify({"success": False, "error": "Please enter a name and a valid age (13–100)."}), 400
    if height_cm is None or weight_kg is None or not 100 <= height_cm <= 250 or not 25 <= weight_kg <= 350:
        return jsonify({"success": False, "error": "Enter a height (100–250 cm) and weight (25–350 kg)."}), 400
    if training_days is None or not (1 <= training_days <= 7):
        return jsonify({"success": False, "error": "Please choose between 1 and 7 training days per week."}), 400
    if not body_parts or not (1 <= len(body_parts) <= len(BODY_PART_IMAGES)):
        return jsonify({"success": False, "error": "Please select at least one target body part (or select All)."}), 400
    if goal not in ["Weight Loss", "Muscle Gain", "General Fitness"]:
        return jsonify({"success": False, "error": "Please select a valid fitness goal."}), 400
    if level not in ["Beginner", "Intermediate", "Expert"]:
        return jsonify({"success": False, "error": "Please select a valid experience level."}), 400

    try:
        weekly_plan, exercises = recommend_weekly_plan(
            goal=goal,
            level=level,
            body_parts=body_parts,
            training_days=training_days,
            equipment=equipment,
            volume=session_volume,
        )
        exercises = generate_missing_title_images(exercises)
        bmi = calculate_bmi(weight_kg, height_cm)
        bmi_label, bmi_advice = bmi_guidance(bmi, goal)

        workout_dict = {
            "name": name,
            "age": age,
            "goal": goal,
            "level": level,
            "body_parts": body_parts,
            "equipment": equipment,
            "session_volume": session_volume,
            "diet_preference": diet_preference,
            "height_cm": height_cm,
            "weight_kg": weight_kg,
            "bmi": bmi,
            "bmi_label": bmi_label,
            "bmi_advice": bmi_advice,
            "training_days": training_days,
            "exercises": exercises,
            "weekly_plan": weekly_plan,
        }
        ai_tip = get_ai_tip(workout_dict, bmi, weekly_plan)
        workout_dict["ai_tip"] = ai_tip
        workout_dict["grok_tip"] = ai_tip

        diet_data = get_diet_plans(workout_dict)
        workout_dict["diet_plan"] = diet_data

        user_id = session.get("user_id")
        user_email = session.get("user_email")
        workout_id = save_workout_result(
            workout_dict,
            user_id=user_id,
            user_email=user_email,
        )
        session["workout_id"] = workout_id

        save_user(
            name=name,
            age=age,
            goal=goal,
            level=level,
            body_part=", ".join(body_parts),
            equipment=equipment,
            height_cm=height_cm,
            weight_kg=weight_kg,
            bmi=bmi,
            bmi_label=bmi_label,
            bmi_advice=bmi_advice,
            training_days=training_days,
            session_volume=session_volume,
            diet_preference=diet_preference,
            workout_id=workout_id,
            user_id=user_id,
            user_email=user_email,
        )

        return jsonify({
            "success": True,
            "workout_id": workout_id,
            "workout": workout_dict,
        })
    except Exception as err:
        app.logger.exception("Could not generate workout via API")
        return jsonify({
            "success": False,
            "error": f"Could not generate recommendations: {err}",
        }), 500


@app.route("/api/workouts", methods=["GET"])
def api_workouts():
    """REST API: Return weekly workout plan for current user session."""
    workout_id = session.get("workout_id")
    result = get_workout_result(workout_id)

    if not result and session.get("user_id"):
        result = get_user_latest_workout(session["user_id"])
        if result and result.get("workout_id"):
            session["workout_id"] = result["workout_id"]

    if not result:
        return jsonify({"success": False, "error": "No workout found. Please complete the assessment first."}), 404

    return jsonify({"success": True, "workout": result})


@app.route("/api/diet", methods=["GET"])
def api_diet():
    """REST API: Return personalized diet plan for current user session."""
    workout_id = session.get("workout_id")
    user_result = get_workout_result(workout_id)

    if not user_result and session.get("user_id"):
        user_result = get_user_latest_workout(session["user_id"])
        if user_result and user_result.get("workout_id"):
            session["workout_id"] = user_result["workout_id"]

    diet_data = get_diet_plans(user_result)
    return jsonify({
        "success": True,
        "diet_data": diet_data,
        "user_result": user_result,
    })


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
