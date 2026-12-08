"""Dashboard page — daily overview, weekly chart, goals, and recent history."""

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QFrame,
    QProgressBar,
    QScrollArea,
)
from PyQt5.QtCore import Qt, pyqtSignal

from core.exercise_catalog import ExerciseCatalog
from core.translations import Translations as T
from ui.custom_widgets import KpiCard
from ui.charts import WeeklyActivityChart
from ui.styles import AppStyles


class DashboardPage(QWidget):
    """Sports-tech overview dashboard for FormFit AI."""

    start_training_requested = pyqtSignal(str)  # optional exercise_code or ""
    navigate_requested = pyqtSignal(str)        # page key: history | library | settings

    def __init__(self, workout_tracker, profile_manager, parent=None):
        super().__init__(parent)
        self.workout_tracker = workout_tracker
        self.profile_manager = profile_manager
        self._build_ui()
        self.refresh_data()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(18)

        # 1. Welcome Hero Banner
        hero = QFrame()
        hero.setObjectName("Card")
        hero_lay = QHBoxLayout(hero)
        hero_lay.setContentsMargins(20, 18, 20, 18)
        hero_lay.setSpacing(16)

        hero_text = QVBoxLayout()
        hero_text.setSpacing(5)
        self.welcome_eyebrow = QLabel("TRAIN SMARTER. MOVE BETTER.")
        self.welcome_eyebrow.setObjectName("EyebrowLabel")
        self.welcome_title = QLabel("Welcome back, Athlete")
        self.welcome_title.setObjectName("PageTitle")
        self.welcome_subtitle = QLabel("")
        self.welcome_subtitle.setObjectName("PageSubtitle")
        self.welcome_subtitle.setWordWrap(True)
        hero_text.addWidget(self.welcome_eyebrow)
        hero_text.addWidget(self.welcome_title)
        hero_text.addWidget(self.welcome_subtitle)

        hero_actions = QHBoxLayout()
        hero_actions.setSpacing(10)
        self.quick_library_btn = QPushButton("Browse Exercises")
        self.quick_library_btn.setObjectName("SecondaryButton")
        self.quick_library_btn.clicked.connect(lambda: self.navigate_requested.emit("library"))

        self.quick_start_btn = QPushButton("Start Live Training")
        self.quick_start_btn.setObjectName("PrimaryButton")
        self.quick_start_btn.clicked.connect(lambda: self.start_training_requested.emit(""))

        hero_actions.addWidget(self.quick_library_btn)
        hero_actions.addWidget(self.quick_start_btn)

        hero_lay.addLayout(hero_text, 1)
        hero_lay.addLayout(hero_actions)
        layout.addWidget(hero)

        # 2. Daily KPI Row (4 Cards)
        kpi_grid = QGridLayout()
        kpi_grid.setSpacing(14)
        self.kpi_reps = KpiCard("Today's Repetitions", "0", "0 / 0 daily target", accent_value=True)
        self.kpi_duration = KpiCard("Workout Duration", "00:00", "Recorded live sessions today")
        self.kpi_calories = KpiCard("Calories (Estimate)", "~0 kcal", "MET & rep estimate (est.)")
        self.kpi_weekly = KpiCard("Weekly Frequency", "0 / 5", "Active days this week")

        kpi_grid.addWidget(self.kpi_reps, 0, 0)
        kpi_grid.addWidget(self.kpi_duration, 0, 1)
        kpi_grid.addWidget(self.kpi_calories, 0, 2)
        kpi_grid.addWidget(self.kpi_weekly, 0, 3)
        layout.addLayout(kpi_grid)

        # 3. Middle Row: Weekly Activity Chart + Personal Fitness Goals
        mid_row = QHBoxLayout()
        mid_row.setSpacing(16)

        chart_card = QFrame()
        chart_card.setObjectName("Card")
        chart_lay = QVBoxLayout(chart_card)
        chart_lay.setContentsMargins(18, 16, 18, 16)
        chart_lay.setSpacing(10)

        chart_hdr = QHBoxLayout()
        self.chart_title = QLabel("7-Day Activity Overview")
        self.chart_title.setObjectName("SectionTitle")
        self.chart_badge = QLabel("Daily Repetitions")
        self.chart_badge.setObjectName("BadgePill")
        chart_hdr.addWidget(self.chart_title)
        chart_hdr.addStretch(1)
        chart_hdr.addWidget(self.chart_badge)
        chart_lay.addLayout(chart_hdr)

        self.weekly_chart = WeeklyActivityChart()
        chart_lay.addWidget(self.weekly_chart, 1)
        mid_row.addWidget(chart_card, 3)

        goals_card = QFrame()
        goals_card.setObjectName("Card")
        goals_lay = QVBoxLayout(goals_card)
        goals_lay.setContentsMargins(18, 16, 18, 16)
        goals_lay.setSpacing(10)

        goals_hdr = QHBoxLayout()
        self.goals_title = QLabel("Personal Fitness Goals")
        self.goals_title.setObjectName("SectionTitle")
        self.edit_goals_btn = QPushButton("Edit Goals")
        self.edit_goals_btn.setObjectName("SecondaryButton")
        self.edit_goals_btn.clicked.connect(lambda: self.navigate_requested.emit("settings"))
        goals_hdr.addWidget(self.goals_title)
        goals_hdr.addStretch(1)
        goals_hdr.addWidget(self.edit_goals_btn)
        goals_lay.addLayout(goals_hdr)

        self.goals_list_layout = QVBoxLayout()
        self.goals_list_layout.setSpacing(10)
        goals_lay.addLayout(self.goals_list_layout)
        goals_lay.addStretch(1)
        mid_row.addWidget(goals_card, 2)

        layout.addLayout(mid_row)

        # 4. Recent Workout History Card
        recent_card = QFrame()
        recent_card.setObjectName("Card")
        recent_lay = QVBoxLayout(recent_card)
        recent_lay.setContentsMargins(18, 16, 18, 16)
        recent_lay.setSpacing(10)

        recent_hdr = QHBoxLayout()
        self.recent_title = QLabel("Recent Workout History")
        self.recent_title.setObjectName("SectionTitle")
        self.view_history_btn = QPushButton("View All History")
        self.view_history_btn.setObjectName("SecondaryButton")
        self.view_history_btn.clicked.connect(lambda: self.navigate_requested.emit("history"))
        recent_hdr.addWidget(self.recent_title)
        recent_hdr.addStretch(1)
        recent_hdr.addWidget(self.view_history_btn)
        recent_lay.addLayout(recent_hdr)

        self.recent_list_layout = QVBoxLayout()
        self.recent_list_layout.setSpacing(8)
        recent_lay.addLayout(self.recent_list_layout)
        layout.addWidget(recent_card)

        layout.addStretch(1)
        scroll.setWidget(container)
        root.addWidget(scroll)

    @staticmethod
    def _clear_layout(lay):
        while lay.count():
            item = lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                DashboardPage._clear_layout(item.layout())

    def refresh_data(self):
        lang = T.get_language()
        zh = lang == "zh"
        name = self.profile_manager.get("display_name", "Athlete")
        focus = self.profile_manager.get("fitness_goal", "General Fitness")
        weight_kg = float(self.profile_manager.get("body_weight_kg", 70.0) or 70.0)
        preferred = self.profile_manager.get("preferred_exercises", [])

        # Hero copy
        self.welcome_eyebrow.setText(T.get("brand_tagline").upper())
        self.welcome_title.setText(
            f"欢迎回来，{name}" if zh else f"Welcome back, {name}"
        )
        self.welcome_subtitle.setText(
            f"当前目标：{focus} • 点击开始即可通过 AI 姿态追踪自动计数与动作评估。"
            if zh else
            f"Current focus: {focus} • Real-time pose tracking, rep counting, and measurable posture feedback."
        )
        self.quick_library_btn.setText("浏览动作库" if zh else "Browse Exercises")
        self.quick_start_btn.setText("开始实时训练" if zh else "Start Live Training")

        # Today KPIs
        today_sum = self.workout_tracker.get_today_summary(weight_kg=weight_kg)
        goals = self.workout_tracker.get_goals()
        daily_goals = goals.get("daily", {})
        weekly_target = int(goals.get("weekly", {}).get("total_workouts", 5) or 5)
        weekly_stats = self.workout_tracker.get_weekly_stats()
        days_worked = int(weekly_stats.get("days_worked_out", 0) or 0)

        target_sum = sum(
            int(daily_goals.get(ex, 0) or 0)
            for ex in (preferred if preferred else daily_goals.keys())
            if int(daily_goals.get(ex, 0) or 0) > 0
        )
        total_reps = today_sum["total_reps"]
        dur_s = today_sum["duration_seconds"]
        mins, secs = divmod(dur_s, 60)
        kcal = today_sum["estimated_calories"]

        self.kpi_reps.set_data(
            "今日总次数" if zh else "Total Repetitions",
            str(total_reps),
            (f"目标完成度：{total_reps} / {target_sum} 次" if zh else f"Target progress: {total_reps} / {target_sum} reps")
            if target_sum > 0 else ("今日实时累计" if zh else "Reps completed today"),
        )
        self.kpi_duration.set_data(
            "今日训练时长" if zh else "Workout Duration",
            f"{mins:02d}:{secs:02d}" if dur_s > 0 else ("00:00" if today_sum["session_count"] else "--:--"),
            f"{today_sum['session_count']} 组已记录" if zh else f"{today_sum['session_count']} recorded session(s) today",
        )
        self.kpi_calories.set_data(
            "热量估算 (估)" if zh else "Calories (Estimate)",
            f"~{kcal:.0f} kcal",
            "基于动作与体重估算（非精密测量）" if zh else "Estimated from reps, duration & body weight",
        )
        self.kpi_weekly.set_data(
            "本周训练天数" if zh else "Weekly Goal",
            f"{days_worked} / {weekly_target}",
            f"本周已完成 {days_worked} 天" if zh else f"{days_worked} active day(s) this week",
        )

        # Weekly chart
        self.chart_title.setText("近7天训练趋势" if zh else "7-Day Activity Overview")
        self.chart_badge.setText("每日总次数" if zh else "Daily Repetitions")
        series = self.workout_tracker.get_daily_series(days=7, weight_kg=weight_kg)
        self.weekly_chart.set_data(
            series,
            empty_text="近7天暂无训练记录" if zh else "No workouts logged in the last 7 days",
        )

        # Personal goals progress
        self.goals_title.setText("个人训练目标" if zh else "Personal Fitness Goals")
        self.edit_goals_btn.setText("调整目标" if zh else "Edit Goals")
        self._clear_layout(self.goals_list_layout)

        exercises_map = {ex["code"]: ex["name"] for ex in ExerciseCatalog.get_all_exercises(language=lang)}
        today_ex = today_sum["exercises"]

        goal_keys = [k for k in preferred if daily_goals.get(k, 0) > 0]
        if not goal_keys:
            goal_keys = [k for k, v in daily_goals.items() if v > 0]
        goal_keys = goal_keys[:5]

        if not goal_keys:
            empty_g = QLabel("暂未设定每日目标，请在设置中添加。" if zh else "No daily targets configured yet.")
            empty_g.setStyleSheet(f"color: {AppStyles.TEXT_MUTED};")
            self.goals_list_layout.addWidget(empty_g)
        else:
            for ex_code in goal_keys:
                goal_val = int(daily_goals.get(ex_code, 0) or 0)
                cur_val = int(today_ex.get(ex_code, 0) or 0)
                ex_name = exercises_map.get(ex_code, ex_code.replace("_", " ").title())
                pct = min(100, int((cur_val / goal_val) * 100)) if goal_val > 0 else 0

                row_frame = QFrame()
                row_frame.setObjectName("RecessedTile")
                r_lay = QVBoxLayout(row_frame)
                r_lay.setContentsMargins(12, 9, 12, 9)
                r_lay.setSpacing(6)

                top_r = QHBoxLayout()
                lbl = QLabel(ex_name)
                lbl.setStyleSheet("font-weight: 700;")
                cnt_lbl = QLabel(f"{cur_val} / {goal_val}")
                cnt_lbl.setStyleSheet(f"color: {AppStyles.accent_color() if pct >= 100 else AppStyles.TEXT_SECONDARY}; font-weight: 700;")
                train_btn = QPushButton("训练" if zh else "Train")
                train_btn.setObjectName("SmallSecondaryButton")
                train_btn.clicked.connect(lambda _, c=ex_code: self.start_training_requested.emit(c))

                top_r.addWidget(lbl)
                top_r.addStretch(1)
                top_r.addWidget(cnt_lbl)
                top_r.addWidget(train_btn)

                bar = QProgressBar()
                bar.setRange(0, 100)
                bar.setValue(pct)
                bar.setTextVisible(False)
                bar.setFixedHeight(7)

                r_lay.addLayout(top_r)
                r_lay.addWidget(bar)
                self.goals_list_layout.addWidget(row_frame)

        # Recent history
        self.recent_title.setText("最近训练记录" if zh else "Recent Workout History")
        self.view_history_btn.setText("查看全部历史" if zh else "View All History")
        self._clear_layout(self.recent_list_layout)

        recent_entries = self.workout_tracker.get_recent_history_entries(limit=6, weight_kg=weight_kg)
        if not recent_entries:
            empty_h = QLabel("尚无训练记录，完成第一组训练即可查看。" if zh else "No workouts recorded yet. Start a live session to log your first set.")
            empty_h.setStyleSheet(f"color: {AppStyles.TEXT_MUTED}; padding: 12px 0;")
            self.recent_list_layout.addWidget(empty_h)
        else:
            for item in recent_entries:
                ex_code = item["exercise_type"]
                ex_name = exercises_map.get(ex_code, T.get(ex_code))
                row = QFrame()
                row.setObjectName("RecessedTile")
                hl = QHBoxLayout(row)
                hl.setContentsMargins(14, 10, 14, 10)
                hl.setSpacing(12)

                date_lbl = QLabel(item["timestamp"])
                date_lbl.setStyleSheet(f"color: {AppStyles.TEXT_MUTED}; font-size: 9pt; min-width: 130px;")
                ex_lbl = QLabel(ex_name)
                ex_lbl.setStyleSheet("font-weight: 700;")
                reps_lbl = QLabel(f"{item['reps']} {'次' if zh else 'reps'}")
                reps_lbl.setStyleSheet(f"color: {AppStyles.accent_color()}; font-weight: 800;")

                dur = item.get("duration_seconds")
                dur_txt = f"{dur // 60:02d}:{dur % 60:02d}" if dur is not None else "—"
                dur_lbl = QLabel(dur_txt)
                dur_lbl.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 9pt;")

                cons = item.get("form_consistency_score")
                cons_txt = f"{cons}% {'一致性' if zh else 'form'}" if cons is not None else ("历史汇总" if zh else "Logged total")
                cons_lbl = QLabel(cons_txt)
                cons_lbl.setObjectName("BadgePill")

                kcal_lbl = QLabel(f"~{item['estimated_calories']:.1f} kcal (est.)")
                kcal_lbl.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 9pt;")

                hl.addWidget(date_lbl)
                hl.addWidget(ex_lbl, 1)
                hl.addWidget(reps_lbl)
                hl.addWidget(dur_lbl)
                hl.addWidget(kcal_lbl)
                hl.addWidget(cons_lbl)
                self.recent_list_layout.addWidget(row)

