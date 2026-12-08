"""Counter manager — handles exercise changes, manual adjustments, and session logging."""

from core.exercise_catalog import ExerciseCatalog
from core.translations import Translations as T


class CounterManager:
    """Manages repetition counter state and session recording."""

    def __init__(self, main_window):
        self.main_window = main_window

    def change_exercise(self, exercise_type):
        self.main_window.exercise_type = exercise_type
        self.main_window.exercise_counter.reset_counter()
        self.main_window.current_count = 0
        self.main_window.manual_count = 0
        if hasattr(self.main_window, "coaching_engine"):
            self.main_window.coaching_engine.reset()
        if hasattr(self.main_window, "live_training_page"):
            self.main_window.live_training_page.select_exercise(exercise_type)
            self.main_window.live_training_page.update_counter(0, 0)
            self.main_window.live_training_page.update_phase(None)
            self.main_window.live_training_page.update_angle(None)
        ex_name = self.main_window.control_panel.exercise_display_map.get(exercise_type, exercise_type)
        self.main_window.statusBar.showMessage(f"Selected exercise: {ex_name}")

    def reset_counter(self):
        self.main_window.is_resetting = True
        self.main_window.exercise_counter.reset_counter()
        self.main_window.current_count = 0
        self.main_window.manual_count = 0
        self.main_window.session_seconds = 0
        if hasattr(self.main_window, "coaching_engine"):
            self.main_window.coaching_engine.reset()
        if hasattr(self.main_window, "live_training_page"):
            self.main_window.live_training_page.update_counter(0, 0)
            self.main_window.live_training_page.update_phase(None)
            self.main_window.live_training_page.update_timer(0)
        self.main_window.is_resetting = False
        self.main_window.statusBar.showMessage(T.get("counter_reset"))

    def reset_exercise_state(self):
        self.reset_counter()

    def increase_counter(self, new_count):
        self.main_window.current_count = new_count
        self.main_window.exercise_counter.counter = new_count
        self.main_window.manual_count += 1
        inc = getattr(self.main_window.exercise_counter, "incomplete_reps", 0)
        self.main_window.control_panel.update_counter(new_count, inc)
        self.main_window.statusBar.showMessage(f"Count adjusted to {new_count}")

    def decrease_counter(self, new_count):
        self.main_window.current_count = new_count
        self.main_window.exercise_counter.counter = new_count
        if self.main_window.manual_count > 0:
            self.main_window.manual_count -= 1
        inc = getattr(self.main_window.exercise_counter, "incomplete_reps", 0)
        self.main_window.control_panel.update_counter(new_count, inc)
        self.main_window.statusBar.showMessage(f"Count adjusted to {new_count}")

    def confirm_record(self, exercise_type):
        """Quick-save current reps + session telemetry into persistent history."""
        count = int(self.main_window.current_count or 0)
        dur_s = int(getattr(self.main_window, "session_seconds", 0) or 0)
        if count <= 0:
            self.main_window.statusBar.showMessage("No repetitions to save yet.")
            return

        weight_kg = float(self.main_window.profile_manager.get("body_weight_kg", 70.0) or 70.0)
        telemetry = self.main_window.exercise_counter.get_telemetry()
        ex_name = self.main_window.control_panel.exercise_display_map.get(exercise_type, exercise_type)
        insights = self.main_window.coaching_engine.summarize_session(
            ex_name, telemetry, dur_s, language=T.get_language()
        )
        kcal = ExerciseCatalog.estimate_calories(
            exercise_type, reps=count, duration_seconds=dur_s, weight_kg=weight_kg
        )

        result = self.main_window.workout_tracker.add_workout_session({
            "exercise_type": exercise_type,
            "reps": count,
            "incomplete_reps": telemetry.get("incomplete_reps", 0),
            "duration_seconds": dur_s,
            "avg_rep_seconds": telemetry.get("avg_rep_seconds"),
            "form_consistency_score": telemetry.get("form_consistency_score"),
            "estimated_calories": kcal,
            "strengths": insights["strengths"],
            "improvements": insights["improvements"],
        })

        self.main_window.update_today_stats()
        self.main_window.update_stats_overview()
        if hasattr(self.main_window, "sound_manager"):
            self.main_window.sound_manager.play_completion_sound()

        pr_note = " (New Personal Best!)" if result.get("new_session_pr") or result.get("new_daily_pr") else ""
        self.main_window.statusBar.showMessage(
            f"Saved {count} {ex_name} ({result['goal_percentage']}% of daily goal){pr_note}"
        )
        self.reset_counter()
