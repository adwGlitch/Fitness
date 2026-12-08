"""User profile, preferences, and personalization storage for FormFit AI."""

import copy
import json
import os
import sys


DEFAULT_PROFILE = {
    "display_name": "Athlete",
    "fitness_goal": "General Fitness",
    "training_frequency_days": 5,
    "preferred_exercises": ["squat", "pushup", "overhead_press"],
    "units": "metric",  # "metric" | "imperial"
    "body_weight_kg": 70.0,
    "theme_accent": "lime",  # "lime" | "emerald" | "cyan"
    "language": "en",
    "camera_id": 0,
    "model_mode": "balanced",
    "device": "cpu",
    "mirror_mode": True,
    "show_skeleton": True,
    "rotation_mode": False,
    "sound_effects": True,
    "voice_guidance": True,
    "coaching_verbosity": "balanced",
}


class ProfileManager:
    """Manages persistent user personalization and app preferences in data/user_profile.json."""

    def __init__(self, data_dir=None):
        self.data_dir = data_dir or self._get_data_directory()
        os.makedirs(self.data_dir, exist_ok=True)
        self.profile_file = os.path.join(self.data_dir, "user_profile.json")
        self.profile = self.load_profile()

    @staticmethod
    def _get_data_directory():
        if getattr(sys, "frozen", False):
            return os.path.join(os.path.dirname(sys.executable), "data")
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base_dir, "data")

    def load_profile(self):
        data = copy.deepcopy(DEFAULT_PROFILE)
        if os.path.exists(self.profile_file):
            try:
                with open(self.profile_file, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    data.update(loaded)
            except Exception as e:
                print(f"Failed to load user profile, using defaults: {e}")
        return data

    def save_profile(self):
        try:
            with open(self.profile_file, "w", encoding="utf-8") as f:
                json.dump(self.profile, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Failed to save user profile: {e}")
            return False

    def get(self, key, default=None):
        return self.profile.get(key, DEFAULT_PROFILE.get(key, default))

    def update(self, updates):
        if not isinstance(updates, dict):
            return
        self.profile.update(updates)
        self.save_profile()

    def get_weight_display(self):
        kg = float(self.profile.get("body_weight_kg", 70.0) or 70.0)
        if self.profile.get("units") == "imperial":
            return round(kg * 2.20462, 1), "lbs"
        return round(kg, 1), "kg"

    def set_weight_from_display(self, value, unit):
        val = max(30.0, float(value))
        if unit == "lbs":
            kg = round(val / 2.20462, 1)
        else:
            kg = round(val, 1)
        self.profile["body_weight_kg"] = max(30.0, min(250.0, kg))
        self.save_profile()

