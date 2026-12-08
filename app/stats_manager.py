"""Statistics manager — keeps Dashboard and Workout History synchronized."""


class StatsManager:
    """Synchronizes WorkoutTracker data across Dashboard and Workout History panels."""

    def __init__(self, main_window):
        self.main_window = main_window

    def init_workout_stats(self):
        if hasattr(self.main_window, "workout_history_page"):
            self.main_window.stats_panel = self.main_window.workout_history_page.calendar_stats_panel
            self.main_window.stats_panel.set_goals(self.main_window.workout_tracker.get_goals())

    def update_today_stats(self):
        today_raw = self.main_window.workout_tracker.get_today_stats()
        goals = self.main_window.workout_tracker.get_goals()
        today_stats = {"exercises": {ex: {"count": cnt} for ex, cnt in today_raw.items()}}
        if hasattr(self.main_window, "stats_panel"):
            self.main_window.stats_panel.update_today_stats(today_stats, goals)
        if hasattr(self.main_window, "dashboard_page"):
            self.main_window.dashboard_page.refresh_data()

    def update_stats_overview(self):
        if hasattr(self.main_window, "workout_history_page"):
            self.main_window.workout_history_page.refresh_all()
        if hasattr(self.main_window, "dashboard_page"):
            self.main_window.dashboard_page.refresh_data()

    def load_month_stats(self, year, month):
        try:
            monthly_stats = self.main_window.workout_tracker.get_monthly_stats(year, month)
            goals = self.main_window.workout_tracker.get_goals()
            if hasattr(self.main_window, "stats_panel"):
                self.main_window.stats_panel.update_month_stats(monthly_stats, goals)
        except Exception as e:
            print(f"Error loading monthly data: {e}")
            self.main_window.statusBar.showMessage(f"Failed to load monthly data: {str(e)}")

    def update_goal(self, exercise_type, count):
        self.main_window.workout_tracker.update_goal(exercise_type, count)
        self.update_today_stats()
        ex_name = self.main_window.control_panel.exercise_display_map.get(exercise_type, exercise_type)
        self.main_window.statusBar.showMessage(f"Updated {ex_name} daily goal to {count}")

    def update_weekly_goal(self, count):
        self.main_window.workout_tracker.update_weekly_goal(count)
        self.update_stats_overview()
        self.main_window.statusBar.showMessage(f"Updated weekly workout frequency goal to {count} days")
