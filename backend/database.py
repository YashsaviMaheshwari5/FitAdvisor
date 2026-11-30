"""MongoDB persistence and authentication engine for FitAdvisor."""

import base64
from datetime import datetime
import os
import uuid

from pymongo import MongoClient
from pymongo.errors import ConfigurationError, DuplicateKeyError, PyMongoError
from werkzeug.security import generate_password_hash, check_password_hash

import config  # Loads local .env before reading environment variables.

DATABASE_NAME = os.environ.get("MONGODB_DATABASE", "fit_advisor")
EXERCISE_COLLECTION_NAME = os.environ.get("MONGODB_EXERCISE_COLLECTION", "exercises_train")
DEFAULT_LOCAL_URI = "mongodb://127.0.0.1:27017/"

_CLIENT = None
_DATABASE = None


def get_database():
    """Return a connected MongoDB Database instance with automatic local fallback."""
    global _CLIENT, _DATABASE
    if _DATABASE is not None:
        return _DATABASE

    db_name = os.environ.get("MONGODB_DATABASE", "fit_advisor")
    raw_uri = os.environ.get("MONGODB_URI")
    primary_uri = (raw_uri.strip().strip('"').strip("'") if raw_uri else None) or DEFAULT_LOCAL_URI
    uris_to_try = [primary_uri]
    if primary_uri != DEFAULT_LOCAL_URI:
        uris_to_try.append(DEFAULT_LOCAL_URI)

    last_error = None
    for uri in uris_to_try:
        try:
            client = MongoClient(uri, serverSelectionTimeoutMS=3000)
            # Ping database to verify connection
            client.admin.command("ping")
            try:
                db = client[db_name]
            except ConfigurationError:
                db = client["fit_advisor"]
            _CLIENT = client
            _DATABASE = db
            return _DATABASE
        except Exception as error:
            last_error = error

    # If connection fails, raise informative error or fallback
    raise RuntimeError(f"Could not connect to MongoDB at {uris_to_try}: {last_error}")


def _users_collection():
    return get_database()["users"]


def _workouts_collection():
    return get_database()["user_workouts"]


def create_table():
    """Initialize MongoDB collections and indexes for users, auth, and workouts."""
    try:
        db = get_database()
        # Users collection indexes: unique email and creation timestamp
        db["users"].create_index("email", unique=True)
        db["users"].create_index("created_at")

        # Workout collection indexes
        db["user_workouts"].create_index("workout_id")
        db["user_workouts"].create_index("user_id")
        db["user_workouts"].create_index("user_email")
        db["user_workouts"].create_index("created_at")

        print("Connected to MongoDB successfully. Authentication and workout collections ready.")
    except Exception as error:
        print(f"Notice: MongoDB index initialization notice: {error}")


# ==================================================
# USER AUTHENTICATION & REGISTRATION (Saved in MongoDB)
# ==================================================

def register_user(name, email, password):
    """
    Register a new user account in MongoDB.
    Returns (True, user_dict) on success, or (False, error_message).
    """
    name = (name or "").strip()
    email = (email or "").strip().lower()
    password = (password or "")

    if not name:
        return False, "Please enter your full name."
    if not email or "@" not in email:
        return False, "Please enter a valid email address."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."

    db = get_database()
    users_col = db["users"]

    # Check if user already exists
    existing = users_col.find_one({"email": email})
    if existing:
        return False, "An account with this email address is already registered. Please log in."

    user_id = str(uuid.uuid4())
    now = datetime.now().isoformat()
    password_hash = generate_password_hash(password)

    user_doc = {
        "_id": user_id,
        "id": user_id,
        "name": name,
        "email": email,
        "password_hash": password_hash,
        "created_at": now,
        "last_login": now,
        "profile": {},
        "current_workout_id": None,
    }

    try:
        users_col.insert_one(user_doc)
        # Remove password hash from returned representation
        safe_user = dict(user_doc)
        safe_user.pop("password_hash", None)
        return True, safe_user
    except DuplicateKeyError:
        return False, "An account with this email address already exists."
    except Exception as error:
        return False, f"Could not create account in MongoDB: {error}"


def authenticate_user(email, password):
    """
    Authenticate a user by email and password against MongoDB credentials.
    Returns (True, user_dict) on success, or (False, error_message).
    """
    email = (email or "").strip().lower()
    password = (password or "")

    if not email or not password:
        return False, "Please enter both your email and password."

    try:
        db = get_database()
        user = db["users"].find_one({"email": email})
        if not user:
            return False, "No account found with this email address. Please sign up."

        stored_hash = user.get("password_hash")
        if not stored_hash or not check_password_hash(stored_hash, password):
            return False, "Incorrect password. Please try again."

        # Update last_login timestamp
        now = datetime.now().isoformat()
        db["users"].update_one({"_id": user["_id"]}, {"$set": {"last_login": now}})
        user["last_login"] = now

        safe_user = dict(user)
        safe_user.pop("password_hash", None)
        return True, safe_user
    except Exception as error:
        return False, f"Login error: {error}"


def get_user_by_id(user_id):
    """Retrieve user account document by ID from MongoDB."""
    if not user_id:
        return None
    try:
        db = get_database()
        user = db["users"].find_one({"_id": str(user_id)}, {"password_hash": 0})
        return user
    except Exception:
        return None


def get_user_by_email(email):
    """Retrieve user account document by email from MongoDB."""
    if not email:
        return None
    try:
        db = get_database()
        user = db["users"].find_one({"email": str(email).strip().lower()}, {"password_hash": 0})
        return user
    except Exception:
        return None


def save_user_profile(user_id_or_email, profile_data):
    """Update profile information for a user in MongoDB."""
    if not user_id_or_email or not profile_data:
        return
    try:
        db = get_database()
        query = {"$or": [{"_id": str(user_id_or_email)}, {"email": str(user_id_or_email).strip().lower()}]}
        db["users"].update_one(query, {"$set": {"profile": profile_data, "updated_at": datetime.now().isoformat()}})
    except Exception as err:
        print(f"Notice: Could not update user profile in MongoDB ({err}).")


def save_user(name, age, goal, level, body_part, equipment, **extra):
    """Save or update fitness profile to MongoDB users collection."""
    profile_record = {
        "name": name,
        "age": age,
        "goal": goal,
        "level": level,
        "body_part": body_part,
        "equipment": equipment,
        **extra,
    }
    user_id = extra.get("user_id")
    user_email = extra.get("user_email")
    if user_id or user_email:
        save_user_profile(user_id or user_email, profile_record)
    else:
        try:
            get_database()["users_profiles"].insert_one(profile_record.copy())
        except Exception:
            pass


def get_all_users():
    """Return all registered user profiles from MongoDB, newest first."""
    try:
        db = get_database()
        users = db["users"].find({}, {"password_hash": 0}).sort("created_at", -1)
        return list(users)
    except Exception as error:
        print(f"Notice: Could not retrieve profiles from MongoDB ({error}).")
        return []


# ==================================================
# WORKOUT & DIET PERSISTENCE (Saved in MongoDB)
# ==================================================

_MEMORY_WORKOUT_STORE = {}


def save_workout_result(workout_data, user_id=None, user_email=None):
    """
    Save complete workout and diet plan directly to MongoDB user_workouts collection.
    Also links the workout to the authenticated user account.
    """
    workout_id = str(workout_data.get("workout_id") or uuid.uuid4())
    workout_data["workout_id"] = workout_id
    workout_data["id"] = workout_id
    now = datetime.now().isoformat()
    if not workout_data.get("created_at"):
        workout_data["created_at"] = now

    if user_id:
        workout_data["user_id"] = str(user_id)
    if user_email:
        workout_data["user_email"] = str(user_email).strip().lower()

    # Cache in memory
    _MEMORY_WORKOUT_STORE[workout_id] = workout_data

    # Persist in MongoDB
    try:
        db = get_database()
        doc = {
            "workout_id": workout_id,
            "user_id": str(user_id) if user_id else None,
            "user_email": str(user_email).strip().lower() if user_email else None,
            "created_at": now,
            "data": workout_data,
        }
        db["user_workouts"].insert_one(doc)

        # If user is logged in, attach current workout and profile to user document
        if user_id or user_email:
            query = {"$or": [{"_id": str(user_id)}, {"email": str(user_email).strip().lower()}]}
            profile_summary = {
                "name": workout_data.get("name"),
                "age": workout_data.get("age"),
                "height_cm": workout_data.get("height_cm"),
                "weight_kg": workout_data.get("weight_kg"),
                "bmi": workout_data.get("bmi"),
                "bmi_label": workout_data.get("bmi_label"),
                "goal": workout_data.get("goal"),
                "level": workout_data.get("level"),
                "body_parts": workout_data.get("body_parts"),
                "equipment": workout_data.get("equipment"),
                "training_days": workout_data.get("training_days"),
                "session_volume": workout_data.get("session_volume"),
                "diet_preference": workout_data.get("diet_preference"),
            }
            db["users"].update_one(
                query,
                {
                    "$set": {
                        "current_workout_id": workout_id,
                        "profile": profile_summary,
                        "updated_at": now,
                    }
                },
            )
        print(f"Workout and diet data successfully saved to MongoDB (ID: {workout_id}).")
    except Exception as error:
        print(f"Notice: Error saving workout to MongoDB ({error}).")

    return workout_id


def get_workout_result(workout_id):
    """Retrieve complete workout and diet result by ID from memory or MongoDB."""
    if not workout_id:
        return None
    workout_id_str = str(workout_id)

    if workout_id_str in _MEMORY_WORKOUT_STORE:
        return _MEMORY_WORKOUT_STORE[workout_id_str]

    try:
        db = get_database()
        doc = db["user_workouts"].find_one({"workout_id": workout_id_str}, {"_id": 0})
        if doc and "data" in doc:
            _MEMORY_WORKOUT_STORE[workout_id_str] = doc["data"]
            return doc["data"]
    except Exception as error:
        print(f"Notice: Could not load workout from MongoDB ({error}).")

    return None


def get_user_latest_workout(user_id_or_email):
    """Retrieve the most recent saved workout and diet plan for an authenticated user."""
    if not user_id_or_email:
        return None
    try:
        db = get_database()
        val = str(user_id_or_email).strip()
        doc = db["user_workouts"].find_one(
            {"$or": [{"user_id": val}, {"user_email": val.lower()}]},
            sort=[("_id", -1)],
        )
        if doc and "data" in doc:
            w_id = doc.get("workout_id")
            if w_id:
                _MEMORY_WORKOUT_STORE[str(w_id)] = doc["data"]
            return doc["data"]
    except Exception as error:
        print(f"Notice: Could not load user's latest workout ({error}).")
    return None


# Stubs for compatibility
def load_users_from_json():
    """Returns users from MongoDB."""
    return get_all_users()


def save_user_to_json(user_data):
    """Directly saves to MongoDB."""
    return save_workout_result(user_data)


# ==================================================
# EXERCISE CATALOGUE FROM MONGODB
# ==================================================

def get_exercise_catalogue():
    """Return exercises from fit_advisor.exercises_train for the workout page."""
    try:
        db = get_database()
        exercises = list(
            db[EXERCISE_COLLECTION_NAME].aggregate([
                {"$project": {
                    "_id": 0,
                    "Title": "$name_en",
                    "Desc": "$description_en",
                    "Type": "$category",
                    "BodyPart": "$body_part",
                    "Equipment": {"$ifNull": ["$equipment", "bodyweight"]},
                    "Level": "$difficulty",
                    "PrimaryMuscles": {"$ifNull": ["$primary_muscles", ""]},
                    "Instructions": {"$ifNull": ["$instructions_en", ""]},
                    "image_url": {
                        "$ifNull": ["$image_url", {
                            "$ifNull": ["$image_flat_main", {
                                "$ifNull": ["$image_flat_peak", "$image_flat_start"]
                            }]
                        }]
                    },
                    "image_source": {"$ifNull": ["$image_source", ""]},
                }},
            ])
        )
        if not exercises:
            raise RuntimeError(f"The {EXERCISE_COLLECTION_NAME} exercise collection is empty.")
        return exercises
    except Exception as error:
        # Fallback to local CSV if MongoDB exercise collection has issue
        csv_path = os.path.join(os.path.dirname(__file__), "data", "exercises_train.csv")
        if os.path.exists(csv_path):
            import numpy as np
            import pandas as pd
            df = pd.read_csv(csv_path).replace({np.nan: None})
            return [
                {
                    "Title": row.get("name_en", ""),
                    "Desc": row.get("description_en", ""),
                    "Type": row.get("category", ""),
                    "BodyPart": row.get("body_part", ""),
                    "Equipment": row.get("equipment") or "bodyweight",
                    "Level": row.get("difficulty", ""),
                    "PrimaryMuscles": row.get("primary_muscles") or "",
                    "Instructions": row.get("instructions_en") or "",
                    "image_url": row.get("image_url") or row.get("image_flat_peak") or row.get("image_flat_start") or "",
                    "image_source": row.get("image_source") or "Dataset",
                }
                for _, row in df.iterrows()
            ]
        raise RuntimeError("Could not retrieve exercises from MongoDB.") from error


def generate_missing_title_images(exercises):
    """Generate and cache Grok visuals for exercises without title-matched art."""
    if os.environ.get("GENERATE_EXERCISE_IMAGES") != "1" or not os.environ.get("XAI_API_KEY"):
        return exercises

    from exercise_images import get_exercise_image

    collection = get_database()[EXERCISE_COLLECTION_NAME]
    for exercise in exercises:
        if exercise.get("ImageSource") == "wger title match":
            continue

        title = exercise.get("Title")
        if not title:
            continue
        image_url = get_exercise_image(title)
        if not image_url or image_url == exercise.get("ImageUrl"):
            continue

        source = "grok generated" if image_url.startswith("/static/generated_exercises/") else "wger title match"
        try:
            collection.update_many(
                {"title": title},
                {"$set": {"image_url": image_url, "image_source": source}},
            )
        except PyMongoError as error:
            raise RuntimeError("Could not save the generated exercise image.") from error

        exercise["ImageUrl"] = image_url
        exercise["ImageSource"] = source
    return exercises


def get_exercise_image_urls(exercise_titles):
    """Return exercise-title-to-image URL mappings from fit_advisor.exercises_train."""
    requested = {str(title).strip().casefold() for title in exercise_titles if title}
    if not requested:
        return {}

    try:
        collection = get_database()[EXERCISE_COLLECTION_NAME]
        images = {}
        for document in collection.find({}):
            title = next(
                (document.get(field) for field in ("title", "Title", "exercise", "exercise_name", "name")
                 if document.get(field)),
                None,
            )
            if not title or str(title).strip().casefold() not in requested:
                continue

            image = next(
                (document.get(field) for field in ("image_url", "imageUrl", "ImageUrl", "url", "URL", "image")
                 if document.get(field) is not None),
                None,
            )
            if isinstance(image, bytes):
                image = "data:image/jpeg;base64," + base64.b64encode(image).decode("ascii")
            elif isinstance(image, dict):
                image = image.get("url") or image.get("src")

            if isinstance(image, str) and image.strip():
                images[str(title).strip().casefold()] = image.strip()
        return images
    except PyMongoError as error:
        raise RuntimeError("Could not retrieve exercise images from MongoDB.") from error


if __name__ == "__main__":
    create_table()
    print("FitAdvisor MongoDB engine is fully initialized and operational.")
