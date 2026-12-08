"""Workout History page — sessions, exercise progress, performance charts, and personal records."""

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QFrame,
    QTabWidget,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QScrollArea,
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor

from core.exercise_catalog import ExerciseCatalog
from core.translations import Translations as T
from ui.custom_widgets import KpiCard
from ui.charts import WeeklyActivityChart
from ui.styles import AppStyles
from ui.workout_stats_panel import WorkoutStatsPanel


class WorkoutHistoryPage(QWidget):
    """Comprehensive workout history, historical charts, exercise progress, and personal records."""

    goal_updated = pyqtSignal(str, int)
    weekly_goal_updated = pyqtSignal(int)
    month_changed = pyqtSignal(int, int)

    def __init__(self, workout_tracker, profile_manager, parent=None):
        super().__init__(parent)
        self.workout_tracker = workout_tracker
        self.profile_manager = profile_manager
        self._range_mode = "latest"
        self._build_ui()
        self.refresh_all()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(14)

        # Header
        hdr = QHBoxLayout()
        hdr_text = QVBoxLayout()
        hdr_text.setSpacing(2)
        self.eyebrow_lbl = QLabel("ANALYTICS & PERFORMANCE")
        self.eyebrow_lbl.setObjectName("EyebrowLabel")
        self.title_lbl = QLabel("Workout History")
        self.title_lbl.setObjectName("PageTitle")
        hdr_text.addWidget(self.eyebrow_lbl)
        hdr_text.addWidget(self.title_lbl)
        hdr.addLayout(hdr_text)
        hdr.addStretch(1)
        root.addLayout(hdr)

        # Summary KPI row
        kpi_row = QGridLayout()
        kpi_row.setSpacing(12)
        self.kpi_total_reps = KpiCard("Lifetime Repetitions", "0", "All logged workouts", accent_value=True)
        self.kpi_active_days = KpiCard("Active Training Days", "0", "Unique days with activity")
        self.kpi_sessions = KpiCard("Timed Sessions", "0", "FormFit detailed sessions")
        self.kpi_duration = KpiCard("Recorded Duration", "00:00", "Timed session minutes")
        kpi_row.addWidget(self.kpi_total_reps, 0, 0)
        kpi_row.addWidget(self.kpi_active_days, 0, 1)
        kpi_row.addWidget(self.kpi_sessions, 0, 2)
        kpi_row.addWidget(self.kpi_duration, 0, 3)
        root.addLayout(kpi_row)

        # Sub-tabs
        self.tabs = QTabWidget()

        # Tab 1: Sessions & Trends
        self.sessions_tab = QWidget()
        s_lay = QVBoxLayout(self.sessions_tab)
        s_lay.setContentsMargins(6, 10, 6, 6)
        s_lay.setSpacing(12)

        chart_card = QFrame()
        chart_card.setObjectName("Card")
        cc_lay = QVBoxLayout(chart_card)
        cc_lay.setContentsMargins(16, 14, 16, 14)
        cc_lay.setSpacing(8)
        chart_bar = QHBoxLayout()
        self.trend_title = QLabel("Historical Activity Trend")
        self.trend_title.setObjectName("SectionTitle")
        self.range_latest_btn = QPushButton("Recent Active")
        self.range_7_btn = QPushButton("7D")
        self.range_14_btn = QPushButton("14D")
        self.range_30_btn = QPushButton("30D")
        for btn, mode in (
            (self.range_latest_btn, "latest"),
            (self.range_7_btn, "7"),
            (self.range_14_btn, "14"),
            (self.range_30_btn, "30"),
        ):
            btn.setObjectName("ChipButton")
            btn.setCheckable(True)
            btn.setChecked(mode == self._range_mode)
            btn.clicked.connect(lambda _, m=mode: self._set_range(m))
        chart_bar.addWidget(self.trend_title)
        chart_bar.addStretch(1)
        chart_bar.addWidget(self.range_latest_btn)
        chart_bar.addWidget(self.range_7_btn)
        chart_bar.addWidget(self.range_14_btn)
        chart_bar.addWidget(self.range_30_btn)
        cc_lay.addLayout(chart_bar)

        self.history_chart = WeeklyActivityChart()
        self.history_chart.setMinimumHeight(165)
        self.history_chart.setMaximumHeight(195)
        cc_lay.addWidget(self.history_chart)
        s_lay.addWidget(chart_card)

        # Filter + Session table
        tbl_hdr = QHBoxLayout()
        self.session_list_lbl = QLabel("Session & Daily Workout Log")
        self.session_list_lbl.setObjectName("SectionTitle")
        self.exercise_filter = QComboBox()
        self.exercise_filter.setMinimumWidth(190)
        self.exercise_filter.currentIndexChanged.connect(self._refresh_session_table)
        tbl_hdr.addWidget(self.session_list_lbl)
        tbl_hdr.addStretch(1)
        tbl_hdr.addWidget(self.exercise_filter)
        s_lay.addLayout(tbl_hdr)

        self.session_table = QTableWidget()
        self.session_table.setColumnCount(7)
        self.session_table.setMinimumHeight(210)
        self.session_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.session_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.session_table.setAlternatingRowColors(True)
        self.session_table.verticalHeader().setVisible(False)
        s_lay.addWidget(self.session_table, 1)

        # Tab 2: Exercise-wise Progress & Personal Records
        self.progress_tab = QWidget()
        p_lay = QVBoxLayout(self.progress_tab)
        p_lay.setContentsMargins(6, 10, 6, 6)
        p_lay.setSpacing(14)

        self.pr_title = QLabel("Personal Records & Exercise Breakdown")
        self.pr_title.setObjectName("SectionTitle")
        p_lay.addWidget(self.pr_title)

        pr_scroll = QScrollArea()
        pr_scroll.setWidgetResizable(True)
        pr_scroll.setFrameShape(QFrame.NoFrame)
        self.pr_host = QWidget()
        self.pr_grid = QGridLayout(self.pr_host)
        self.pr_grid.setContentsMargins(0, 0, 0, 0)
        self.pr_grid.setSpacing(12)
        pr_scroll.setWidget(self.pr_host)
        p_lay.addWidget(pr_scroll, 1)

        # Tab 3: Legacy Calendar & Goals Explorer (preserved Good-GYM stats panel)
        self.calendar_stats_panel = WorkoutStatsPanel()
        self.calendar_stats_panel.goal_updated.connect(self.goal_updated.emit)
        self.calendar_stats_panel.weekly_goal_updated.connect(self.weekly_goal_updated.emit)
        self.calendar_stats_panel.month_changed.connect(self.month_changed.emit)

        self.tabs.addTab(self.sessions_tab, "Sessions && Trends")
        self.tabs.addTab(self.progress_tab, "Progress && PRs")
        self.tabs.addTab(self.calendar_stats_panel, "Daily / Calendar / Goals")
        self.tabs.setUsesScrollButtons(False)
        root.addWidget(self.tabs, 1)

    def _set_range(self, mode):
        self._range_mode = mode
        self.range_latest_btn.setChecked(mode == "latest")
        self.range_7_btn.setChecked(mode == "7")
        self.range_14_btn.setChecked(mode == "14")
        self.range_30_btn.setChecked(mode == "30")
        self._refresh_chart()

    def refresh_all(self):
        lang = T.get_language()
        zh = lang == "zh"
        weight_kg = float(self.profile_manager.get("body_weight_kg", 70.0) or 70.0)

        self.eyebrow_lbl.setText("训练数据与历史追踪" if zh else "ANALYTICS & PERFORMANCE")
        self.title_lbl.setText("训练记录与分析" if zh else "Workout History")
        self.trend_title.setText("历史活动趋势" if zh else "Historical Activity Trend")
        self.session_list_lbl.setText("训练记录明细" if zh else "Session & Daily Workout Log")
        self.pr_title.setText("个人最佳纪录与各动作统计" if zh else "Personal Records & Exercise Breakdown")

        self.tabs.setTabText(0, "记录与趋势" if zh else "Sessions && Trends")
        self.tabs.setTabText(1, "动作进度与PR" if zh else "Progress && PRs")
        self.tabs.setTabText(2, "日/周/月/目标" if zh else "Daily / Calendar / Goals")
        self.range_latest_btn.setText("最近训练日" if zh else "Recent Active")

        life = self.workout_tracker.get_total_lifetime_stats()
        dur_s = life["total_duration_seconds"]
        mins, secs = divmod(dur_s, 60)
        self.kpi_total_reps.set_data(
            "累计总次数" if zh else "Lifetime Repetitions",
            f"{life['total_reps']:,}",
            "全部历史记录累计" if zh else "Across all logged workouts",
        )
        self.kpi_active_days.set_data(
            "累计打卡天数" if zh else "Active Training Days",
            str(life["active_days"]),
            "有训练记录的日期" if zh else "Unique days with activity",
        )
        self.kpi_sessions.set_data(
            "详细计时组数" if zh else "Timed Sessions",
            str(life["total_sessions"]),
            "包含时长与姿态评分" if zh else "Sessions with duration & telemetry",
        )
        self.kpi_duration.set_data(
            "已记录训练时长" if zh else "Recorded Duration",
            f"{mins:02d}:{secs:02d}" if dur_s > 0 else "—",
            "实时计时汇总" if zh else "Measured active training time",
        )

        # Populate exercise filter preserving selection
        prev_code = self.exercise_filter.currentData()
        self.exercise_filter.blockSignals(True)
        self.exercise_filter.clear()
        self.exercise_filter.addItem("全部动作" if zh else "All Exercises", "")
        for ex in ExerciseCatalog.get_all_exercises(language=lang):
            self.exercise_filter.addItem(ex["name"], ex["code"])
        if prev_code:
            idx = self.exercise_filter.findData(prev_code)
            if idx >= 0:
                self.exercise_filter.setCurrentIndex(idx)
        self.exercise_filter.blockSignals(False)

        self._refresh_chart()
        self._refresh_session_table()
        self._refresh_pr_grid(weight_kg)
        self._refresh_legacy_tabs()

    def _refresh_chart(self):
        weight_kg = float(self.profile_manager.get("body_weight_kg", 70.0) or 70.0)
        zh = T.get_language() == "zh"
        if self._range_mode == "latest":
            series = self.workout_tracker.get_latest_active_series(limit=14, weight_kg=weight_kg)
            empty_msg = "暂无历史训练数据" if zh else "No historical workout data yet"
        else:
            days = int(self._range_mode)
            series = self.workout_tracker.get_daily_series(days=days, weight_kg=weight_kg)
            empty_msg = f"近{days}天暂无训练记录" if zh else f"No workouts in the last {days} days"
        self.history_chart.set_data(series, empty_text=empty_msg)

    def _refresh_session_table(self):
        lang = T.get_language()
        zh = lang == "zh"
        weight_kg = float(self.profile_manager.get("body_weight_kg", 70.0) or 70.0)
        ex_map = {ex["code"]: ex["name"] for ex in ExerciseCatalog.get_all_exercises(language=lang)}

        headers = (
            ["日期 / 时间", "动作", "次数", "时长", "平均速度", "一致性", "热量估算 (约)"]
            if zh else
            ["Date / Time", "Exercise", "Reps", "Duration", "Avg Speed", "Consistency", "Calories (Est.)"]
        )
        self.session_table.setHorizontalHeaderLabels(headers)

        filter_code = self.exercise_filter.currentData()
        entries = self.workout_tracker.get_recent_history_entries(limit=120, weight_kg=weight_kg)
        if filter_code:
            entries = [e for e in entries if e["exercise_type"] == filter_code]

        self.session_table.setRowCount(len(entries))
        for r, item in enumerate(entries):
            code = item["exercise_type"]
            name = ex_map.get(code, T.get(code))
            dur = item.get("duration_seconds")
            dur_str = f"{dur // 60:02d}:{dur % 60:02d}" if dur is not None else "—"
            spd = item.get("avg_rep_seconds")
            spd_str = f"{spd:.1f} s/rep" if spd is not None else "—"
            cons = item.get("form_consistency_score")
            cons_str = f"{cons}%" if cons is not None else "—"
            kcal_str = f"~{item['estimated_calories']:.1f} kcal"

            vals = [item["timestamp"], name, str(item["reps"]), dur_str, spd_str, cons_str, kcal_str]
            for c, val in enumerate(vals):
                cell = QTableWidgetItem(val)
                if c == 1:
                    col_hex = AppStyles.EXERCISE_COLORS.get(code, AppStyles.accent_color())
                    cell.setForeground(QColor(col_hex))
                if c >= 2:
                    cell.setTextAlignment(Qt.AlignCenter)
                self.session_table.setItem(r, c, cell)

    def _refresh_pr_grid(self, weight_kg):
        while self.pr_grid.count():
            it = self.pr_grid.takeAt(0)
            if it.widget():
                it.widget().deleteLater()

        lang = T.get_language()
        zh = lang == "zh"
        ex_map = {ex["code"]: ex["name"] for ex in ExerciseCatalog.get_all_exercises(language=lang)}
        prs = self.workout_tracker.get_personal_records()

        if not prs:
            empty = QLabel("尚无个人纪录，完成训练后将自动统计。" if zh else "No personal records yet.")
            empty.setStyleSheet(f"color: {AppStyles.TEXT_MUTED};")
            self.pr_grid.addWidget(empty, 0, 0)
            return

        sorted_keys = sorted(prs.keys(), key=lambda k: prs[k]["total_reps"], reverse=True)
        cols = 3
        for idx, code in enumerate(sorted_keys):
            data = prs[code]
            card = QFrame()
            card.setObjectName("Card")
            lay = QVBoxLayout(card)
            lay.setContentsMargins(16, 14, 16, 14)
            lay.setSpacing(6)

            name = ex_map.get(code, T.get(code))
            color = AppStyles.EXERCISE_COLORS.get(code, AppStyles.accent_color())
            title = QLabel(name)
            title.setStyleSheet(f"color: {color}; font-size: 12pt; font-weight: 800;")

            best_day = f"{data['best_day_reps']} {'次' if zh else 'reps'}"
            if data.get("best_day_date"):
                best_day += f" ({data['best_day_date']})"

            best_sess = (
                f"{data['best_session_reps']} {'次' if zh else 'reps'}"
                if data["best_session_reps"] > 0
                else "—"
            )
            best_cons = f"{data['best_consistency']}%" if data.get("best_consistency") is not None else "—"

            l1 = QLabel(f"{'历史累计' if zh else 'Total Volume'}: {data['total_reps']:,} {'次' if zh else 'reps'} ({data['active_days']} {'天' if zh else 'days'})")
            l2 = QLabel(f"{'单日最佳' if zh else 'Best Day'}: {best_day}")
            l3 = QLabel(f"{'单组最佳' if zh else 'Best Session'}: {best_sess}  •  {'最佳一致性' if zh else 'Best Form'}: {best_cons}")
            l1.setStyleSheet(f"color: {AppStyles.TEXT_PRIMARY}; font-weight: 600; font-size: 9.5pt;")
            l2.setStyleSheet(f"color: {AppStyles.accent_color()}; font-weight: 700; font-size: 9.5pt;")
            l3.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 9pt;")

            lay.addWidget(title)
            lay.addWidget(l1)
            lay.addWidget(l2)
            lay.addWidget(l3)
            self.pr_grid.addWidget(card, idx // cols, idx % cols)

    def _refresh_legacy_tabs(self):
        goals = self.workout_tracker.get_goals()
        today_raw = self.workout_tracker.get_today_stats()
        today_stats = {"exercises": {ex: {"count": cnt} for ex, cnt in today_raw.items()}}
        self.calendar_stats_panel.set_goals(goals)
        self.calendar_stats_panel.update_today_stats(today_stats, goals)
        self.calendar_stats_panel.update_week_stats(self.workout_tracker.get_weekly_stats(), goals)
        self.calendar_stats_panel.update_month_stats(self.workout_tracker.get_monthly_stats(), goals)

    def update_language(self):
        self.calendar_stats_panel.update_language()
        self.refresh_all()

