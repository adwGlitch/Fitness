import os
import json
import datetime
import sys
from collections import defaultdict

from core.exercise_catalog import ExerciseCatalog

class WorkoutTracker:
    """Fitness record tracker, responsible for storing and managing daily exercise data"""
    
    def __init__(self):
        # Determine data storage path
        self.data_dir = self._get_data_directory()
        self.data_file = os.path.join(self.data_dir, "workout_history.json")
        
        # Create data directory (if it doesn't exist)
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Initialize data
        self.workout_history = self.load_history()
        self.workout_goals = self.load_goals()
        
    def _get_data_directory(self):
        """Get data directory path, compatible with development and packaged environments"""
        if getattr(sys, 'frozen', False):
            # Packaged environment
            # First try the data folder in the same directory as the exe file
            exe_dir = os.path.dirname(sys.executable)
            external_data_dir = os.path.join(exe_dir, "data")
            
            if os.path.exists(external_data_dir):
                print(f"Using external data directory: {external_data_dir}")
                return external_data_dir
            else:
                # If external data directory doesn't exist, create it in the same directory as exe
                print(f"Creating external data directory: {external_data_dir}")
                return external_data_dir
        else:
            # Development environment, use data folder under project directory
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            data_dir = os.path.join(base_dir, "data")
            print(f"Using development environment data directory: {data_dir}")
            return data_dir
        
    def load_history(self):
        """Load historical fitness data"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if not isinstance(data, dict):
                        return self._create_default_history()
                    data.setdefault("daily_records", {})
                    data.setdefault("sessions", [])
                    data.setdefault("personal_records", {})
                    return data
            except (json.JSONDecodeError, IOError) as e:
                print(f"Failed to load historical data: {e}")
                return self._create_default_history()
        else:
            return self._create_default_history()
    
    def _create_default_history(self):
        """Create default historical data structure"""
        return {
            "daily_records": {},
            "sessions": [],
            "personal_records": {},
            "last_updated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def load_goals(self):
        """Load fitness goal data"""
        goals_file = os.path.join(self.data_dir, "workout_goals.json")
        if os.path.exists(goals_file):
            try:
                with open(goals_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return self._create_default_goals()
        else:
            return self._create_default_goals()
    
    def _create_default_goals(self):
        """Create default goal data structure"""
        return {
            "daily": {
                "squat": 20,
                "pushup": 30,
                "situp": 30,
                "bicep_curl": 15,
                "lateral_raise": 15,
                "overhead_press": 15,
                "leg_raise": 15,
                "knee_raise": 15,
                "knee_press": 15
            },
            "weekly": {
                "total_workouts": 5  # Planned workout days per week
            }
        }
    
    def save_history(self):
        """Save historical fitness data"""
        self.workout_history["last_updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.workout_history, f, ensure_ascii=False, indent=2)
    
    def save_goals(self):
        """Save fitness goal data"""
        goals_file = os.path.join(self.data_dir, "workout_goals.json")
        with open(goals_file, 'w', encoding='utf-8') as f:
            json.dump(self.workout_goals, f, ensure_ascii=False, indent=2)
    
    def add_workout_record(self, exercise_type, count):
        """Add single workout record"""
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        
        # Ensure date record exists
        if today not in self.workout_history["daily_records"]:
            self.workout_history["daily_records"][today] = {}
        
        # Update exercise count
        if exercise_type in self.workout_history["daily_records"][today]:
            self.workout_history["daily_records"][today][exercise_type] += count
        else:
            self.workout_history["daily_records"][today][exercise_type] = count
        
        # Save updated data
        self.save_history()
        
        # Check if goal is reached
        return self.check_goal_reached(exercise_type)
    
    def get_today_stats(self):
        """Get today's fitness statistics"""
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        if today in self.workout_history["daily_records"]:
            return self.workout_history["daily_records"][today]
        return {}
    
    def get_weekly_stats(self):
        """Get this week's fitness statistics (by natural week)"""
        # Get current date
        today = datetime.datetime.now()
        
        # Calculate this week's start (Monday) and end (Sunday)
        # weekday(): Monday is 0, Sunday is 6
        current_weekday = today.weekday()
        week_start = today - datetime.timedelta(days=current_weekday)  # This week's Monday
        week_start = datetime.datetime(week_start.year, week_start.month, week_start.day)  # Reset to start of day
        
        week_end = week_start + datetime.timedelta(days=6)  # This week's Sunday
        week_end = datetime.datetime(week_end.year, week_end.month, week_end.day, 23, 59, 59)  # Set to end of day
        
        # Initialize statistics
        stats = defaultdict(int)
        days_worked_out = 0
        daily_progress = {}
        
        # Iterate through historical records
        for date_str, exercises in self.workout_history["daily_records"].items():
            # Parse date
            record_date = datetime.datetime.strptime(date_str, "%Y-%m-%d")
            
            # Check if within this week (Monday to Sunday)
            if week_start <= record_date <= week_end:

                # Count days with records
                days_worked_out += 1
                
                # Add daily progress data
                daily_progress[date_str] = exercises
                
                # Accumulate count for each exercise type
                for exercise, count in exercises.items():
                    stats[exercise] += count
        
        # Create 7-day structured data, sorted by weekday
        weekday_data = {}
        for i in range(7):  # 0=Monday, 6=Sunday
            day_date = week_start + datetime.timedelta(days=i)
            day_str = day_date.strftime("%Y-%m-%d")
            day_name = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][i]
            
            # Find data for this day
            exercises_data = self.workout_history["daily_records"].get(day_str, {})
            
            weekday_data[i] = {
                "date": day_str,
                "day_name": day_name,
                "exercises": exercises_data
            }
        
        return {
            "exercises": dict(stats),
            "days_worked_out": days_worked_out,
            "daily_progress": daily_progress,  # Original daily progress data
            "weekday_data": weekday_data     # New data sorted by weekday
        }
    
    def get_monthly_stats(self, year=None, month=None):
        """Get fitness statistics for specified month
        
        Args:
            year: Year, defaults to current year
            month: Month, defaults to current month
            
        Returns:
            Dictionary containing monthly statistics
        """
        # If year/month not specified, use current year/month
        if year is None or month is None:
            today = datetime.datetime.now()
            year = today.year
            month = today.month
        
        # Get first day of specified month
        first_day = datetime.datetime(year, month, 1)
        
        # Find first day of next month, then subtract one day to get last day of current month
        if month == 12:
            next_month = datetime.datetime(year+1, 1, 1)
        else:
            next_month = datetime.datetime(year, month+1, 1)
        last_day = next_month - datetime.timedelta(days=1)
        
        # Initialize statistics
        stats = defaultdict(int)
        days_worked_out = 0
        daily_progress = {}
        
        # Iterate through historical records
        for date_str, exercises in self.workout_history["daily_records"].items():
            # Parse date
            try:
                record_date = datetime.datetime.strptime(date_str, "%Y-%m-%d")
                
                # Check if within current month
                if first_day <= record_date <= last_day:
                    # Count days with records
                    days_worked_out += 1
                    
                    # Add daily progress data
                    daily_progress[date_str] = exercises
                    
                    # Accumulate count for each exercise type
                    for exercise, count in exercises.items():
                        stats[exercise] += count
            except ValueError as e:
                print(f"  Date format error: {date_str} - {e}")
        
        return {
            "exercises": dict(stats),
            "days_worked_out": days_worked_out,
            "daily_progress": daily_progress  # Add detailed daily progress data
        }
    
    def update_goal(self, exercise_type, count):
        """Update single exercise goal"""
        self.workout_goals["daily"][exercise_type] = count
        self.save_goals()
    
    def update_weekly_goal(self, count):
        """Update weekly workout days goal"""
        self.workout_goals["weekly"]["total_workouts"] = count
        self.save_goals()
    
    def check_goal_reached(self, exercise_type):
        """Check if goal is reached (returns completion percentage)"""
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        if today not in self.workout_history["daily_records"] or exercise_type not in self.workout_history["daily_records"][today]:
            return 0
        
        current = self.workout_history["daily_records"][today][exercise_type]
        goal = self.workout_goals["daily"].get(exercise_type, 0)
        
        if goal <= 0:
            return 100  # Prevent division by zero error
        
        percentage = min(100, int((current / goal) * 100))
        return percentage
    
    def get_goals(self):
        """Get all set goals"""
        return self.workout_goals

    def add_workout_session(self, session_record):
        """Persist a detailed session record and update daily aggregates + personal records."""
        now_dt = datetime.datetime.now()
        date_str = session_record.get("date") or now_dt.strftime("%Y-%m-%d")
        exercise_type = session_record.get("exercise_type", "squat")
        reps = int(session_record.get("reps", 0) or 0)
        duration_sec = int(session_record.get("duration_seconds", 0) or 0)

        existing_prs = self.get_personal_records().get(exercise_type, {})
        prev_best_session = int(existing_prs.get("best_session_reps", 0) or 0)
        prev_best_day = int(existing_prs.get("best_day_reps", 0) or 0)

        sessions = self.workout_history.setdefault("sessions", [])
        record = {
            "id": session_record.get("id") or f"{now_dt.strftime('%Y%m%d_%H%M%S')}_{exercise_type}",
            "date": date_str,
            "timestamp": session_record.get("timestamp") or now_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "exercise_type": exercise_type,
            "reps": reps,
            "incomplete_reps": int(session_record.get("incomplete_reps", 0) or 0),
            "duration_seconds": duration_sec,
            "avg_rep_seconds": session_record.get("avg_rep_seconds"),
            "form_consistency_score": session_record.get("form_consistency_score"),
            "estimated_calories": float(session_record.get("estimated_calories", 0.0) or 0.0),
            "strengths": list(session_record.get("strengths", [])),
            "improvements": list(session_record.get("improvements", [])),
        }
        sessions.append(record)

        if reps > 0:
            daily = self.workout_history.setdefault("daily_records", {})
            daily.setdefault(date_str, {})
            daily[date_str][exercise_type] = int(daily[date_str].get(exercise_type, 0)) + reps

        new_day_total = int(self.workout_history.get("daily_records", {}).get(date_str, {}).get(exercise_type, 0))
        new_session_pr = reps > 0 and reps > prev_best_session
        new_daily_pr = reps > 0 and new_day_total > prev_best_day

        prs = self.workout_history.setdefault("personal_records", {})
        ex_pr = prs.get(exercise_type, {})
        if reps > int(ex_pr.get("best_session_reps", 0) or 0):
            ex_pr["best_session_reps"] = reps
            ex_pr["best_session_date"] = date_str
        if new_day_total > int(ex_pr.get("best_day_reps", 0) or 0):
            ex_pr["best_day_reps"] = new_day_total
            ex_pr["best_day_date"] = date_str
        consistency = record.get("form_consistency_score")
        if consistency is not None and consistency > int(ex_pr.get("best_consistency", 0) or 0):
            ex_pr["best_consistency"] = consistency
        prs[exercise_type] = ex_pr

        self.save_history()
        goal_pct = self.check_goal_reached(exercise_type)
        return {
            "goal_percentage": goal_pct,
            "new_session_pr": new_session_pr,
            "new_daily_pr": new_daily_pr,
            "previous_best_session": prev_best_session,
            "previous_best_day": prev_best_day,
            "record": record,
        }

    def get_today_summary(self, weight_kg=70.0):
        """Return today's rep total, recorded workout duration, and transparent calorie estimate."""
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        daily_map = self.workout_history.get("daily_records", {}).get(today, {})
        sessions_today = [
            s for s in self.workout_history.get("sessions", [])
            if s.get("date") == today
        ]

        total_reps = sum(int(v or 0) for v in daily_map.values())
        total_duration = sum(int(s.get("duration_seconds", 0) or 0) for s in sessions_today)

        session_reps_by_ex = defaultdict(int)
        total_kcal = 0.0
        consistency_vals = []
        for s in sessions_today:
            ex = s.get("exercise_type", "")
            r = int(s.get("reps", 0) or 0)
            session_reps_by_ex[ex] += r
            total_kcal += float(s.get("estimated_calories", 0.0) or 0.0)
            if s.get("form_consistency_score") is not None:
                consistency_vals.append(float(s["form_consistency_score"]))

        # Include calorie estimate for manual/quick counts not tied to a timed session
        for ex, count in daily_map.items():
            uncovered = max(0, int(count or 0) - session_reps_by_ex.get(ex, 0))
            if uncovered > 0:
                total_kcal += ExerciseCatalog.estimate_calories(ex, reps=uncovered, weight_kg=weight_kg)

        return {
            "date": today,
            "total_reps": total_reps,
            "duration_seconds": total_duration,
            "estimated_calories": round(total_kcal, 1),
            "session_count": len(sessions_today),
            "exercises": dict(daily_map),
            "avg_consistency": int(round(sum(consistency_vals) / len(consistency_vals))) if consistency_vals else None,
        }

    def get_daily_series(self, days=7, weight_kg=70.0):
        """Return ordered daily series for the last `days` calendar days ending today."""
        today = datetime.date.today()
        daily_records = self.workout_history.get("daily_records", {})
        sessions_by_date = defaultdict(list)
        for s in self.workout_history.get("sessions", []):
            sessions_by_date[s.get("date", "")].append(s)

        series = []
        for offset in range(days - 1, -1, -1):
            d = today - datetime.timedelta(days=offset)
            d_str = d.strftime("%Y-%m-%d")
            ex_map = daily_records.get(d_str, {})
            day_sessions = sessions_by_date.get(d_str, [])
            total_reps = sum(int(v or 0) for v in ex_map.values())
            dur = sum(int(s.get("duration_seconds", 0) or 0) for s in day_sessions)

            kcal = sum(float(s.get("estimated_calories", 0.0) or 0.0) for s in day_sessions)
            sess_reps = defaultdict(int)
            for s in day_sessions:
                sess_reps[s.get("exercise_type", "")] += int(s.get("reps", 0) or 0)
            for ex, cnt in ex_map.items():
                rem = max(0, int(cnt or 0) - sess_reps.get(ex, 0))
                if rem > 0:
                    kcal += ExerciseCatalog.estimate_calories(ex, reps=rem, weight_kg=weight_kg)

            series.append({
                "date": d_str,
                "label": d.strftime("%a"),
                "short_date": d.strftime("%m/%d"),
                "total_reps": total_reps,
                "duration_seconds": dur,
                "estimated_calories": round(kcal, 1),
                "exercises": dict(ex_map),
            })
        return series

    def get_latest_active_series(self, limit=14, weight_kg=70.0):
        """Return chronological series of the most recent `limit` active workout dates."""
        daily_records = self.workout_history.get("daily_records", {})
        sessions_by_date = defaultdict(list)
        for s in self.workout_history.get("sessions", []):
            sessions_by_date[s.get("date", "")].append(s)

        active_dates = sorted(
            [d for d, ex_map in daily_records.items() if isinstance(ex_map, dict) and sum(int(v or 0) for v in ex_map.values()) > 0]
        )[-limit:]

        series = []
        for d_str in active_dates:
            ex_map = daily_records.get(d_str, {})
            day_sessions = sessions_by_date.get(d_str, [])
            total_reps = sum(int(v or 0) for v in ex_map.values())
            dur = sum(int(s.get("duration_seconds", 0) or 0) for s in day_sessions)
            try:
                dt = datetime.datetime.strptime(d_str, "%Y-%m-%d")
                lbl = dt.strftime("%m/%d")
            except ValueError:
                lbl = d_str[-5:]
            series.append({
                "date": d_str,
                "label": lbl,
                "short_date": lbl,
                "total_reps": total_reps,
                "duration_seconds": dur,
                "exercises": dict(ex_map),
            })
        return series

    def get_personal_records(self):
        """Compute personal bests across both daily_records and detailed sessions."""
        records = defaultdict(lambda: {
            "best_day_reps": 0,
            "best_day_date": None,
            "best_session_reps": 0,
            "best_session_date": None,
            "best_consistency": None,
            "total_reps": 0,
            "active_days": 0,
            "session_count": 0,
        })

        for date_str, ex_map in self.workout_history.get("daily_records", {}).items():
            if not isinstance(ex_map, dict):
                continue
            for ex, raw_cnt in ex_map.items():
                cnt = int(raw_cnt or 0)
                if cnt <= 0:
                    continue
                rec = records[ex]
                rec["total_reps"] += cnt
                rec["active_days"] += 1
                if cnt > rec["best_day_reps"]:
                    rec["best_day_reps"] = cnt
                    rec["best_day_date"] = date_str

        for s in self.workout_history.get("sessions", []):
            ex = s.get("exercise_type")
            if not ex:
                continue
            cnt = int(s.get("reps", 0) or 0)
            rec = records[ex]
            rec["session_count"] += 1
            if cnt > rec["best_session_reps"]:
                rec["best_session_reps"] = cnt
                rec["best_session_date"] = s.get("date")
            cons = s.get("form_consistency_score")
            if cons is not None:
                if rec["best_consistency"] is None or cons > rec["best_consistency"]:
                    rec["best_consistency"] = int(cons)

        return dict(records)

    def get_recent_history_entries(self, limit=25, weight_kg=70.0):
        """Return newest-first workout history combining timed sessions and legacy daily records."""
        entries = []
        session_dates_covered = defaultdict(set)

        for s in reversed(self.workout_history.get("sessions", [])):
            ex = s.get("exercise_type", "")
            date_str = s.get("date", "")
            session_dates_covered[date_str].add(ex)
            entries.append({
                "source": "session",
                "timestamp": s.get("timestamp", date_str),
                "date": date_str,
                "exercise_type": ex,
                "reps": int(s.get("reps", 0) or 0),
                "incomplete_reps": int(s.get("incomplete_reps", 0) or 0),
                "duration_seconds": s.get("duration_seconds"),
                "avg_rep_seconds": s.get("avg_rep_seconds"),
                "form_consistency_score": s.get("form_consistency_score"),
                "estimated_calories": float(s.get("estimated_calories", 0.0) or 0.0),
            })

        # Add legacy / count-only daily records so historical logs remain visible
        daily_records = self.workout_history.get("daily_records", {})
        for date_str in sorted(daily_records.keys(), reverse=True):
            ex_map = daily_records.get(date_str, {})
            if not isinstance(ex_map, dict):
                continue
            for ex, raw_cnt in ex_map.items():
                cnt = int(raw_cnt or 0)
                if cnt <= 0:
                    continue
                if ex in session_dates_covered.get(date_str, set()):
                    continue
                entries.append({
                    "source": "daily_log",
                    "timestamp": date_str,
                    "date": date_str,
                    "exercise_type": ex,
                    "reps": cnt,
                    "incomplete_reps": None,
                    "duration_seconds": None,
                    "avg_rep_seconds": None,
                    "form_consistency_score": None,
                    "estimated_calories": ExerciseCatalog.estimate_calories(ex, reps=cnt, weight_kg=weight_kg),
                })

        entries.sort(key=lambda item: item.get("timestamp", ""), reverse=True)
        return entries[:limit] if limit else entries

    def get_exercise_totals(self, days=None):
        """Aggregate total reps, active days, and average consistency per exercise."""
        cutoff = None
        if days is not None:
            cutoff = (datetime.date.today() - datetime.timedelta(days=days - 1)).strftime("%Y-%m-%d")

        totals = defaultdict(lambda: {
            "total_reps": 0,
            "active_days": 0,
            "duration_seconds": 0,
            "session_count": 0,
            "consistency_scores": [],
        })

        for date_str, ex_map in self.workout_history.get("daily_records", {}).items():
            if cutoff and date_str < cutoff:
                continue
            if not isinstance(ex_map, dict):
                continue
            for ex, cnt in ex_map.items():
                val = int(cnt or 0)
                if val > 0:
                    totals[ex]["total_reps"] += val
                    totals[ex]["active_days"] += 1

        for s in self.workout_history.get("sessions", []):
            if cutoff and (s.get("date") or "") < cutoff:
                continue
            ex = s.get("exercise_type")
            if not ex:
                continue
            totals[ex]["session_count"] += 1
            totals[ex]["duration_seconds"] += int(s.get("duration_seconds", 0) or 0)
            if s.get("form_consistency_score") is not None:
                totals[ex]["consistency_scores"].append(float(s["form_consistency_score"]))

        out = {}
        for ex, data in totals.items():
            scores = data.pop("consistency_scores")
            data["avg_consistency"] = int(round(sum(scores) / len(scores))) if scores else None
            out[ex] = data
        return out

    def get_total_lifetime_stats(self):
        """Return overall summary totals across all recorded dates."""
        daily = self.workout_history.get("daily_records", {})
        total_reps = 0
        active_days = 0
        for _, ex_map in daily.items():
            if isinstance(ex_map, dict):
                day_sum = sum(int(v or 0) for v in ex_map.values())
                if day_sum > 0:
                    total_reps += day_sum
                    active_days += 1
        sessions = self.workout_history.get("sessions", [])
        return {
            "total_reps": total_reps,
            "active_days": active_days,
            "total_sessions": len(sessions),
            "total_duration_seconds": sum(int(s.get("duration_seconds", 0) or 0) for s in sessions),
        }
