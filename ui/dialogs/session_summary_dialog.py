"""Post-workout intelligence summary dialog showing verified session metrics."""

from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QFrame,
)
from PyQt5.QtCore import Qt

from core.translations import Translations as T
from ui.styles import AppStyles


class SessionSummaryDialog(QDialog):
    """Displays factual session intelligence before saving or discarding a set."""

    def __init__(self, summary_data, parent=None):
        super().__init__(parent)
        self.summary_data = summary_data
        zh = T.get_language() == "zh"
        self.setWindowTitle("训练总结 — FormFit AI" if zh else "Workout Summary — FormFit AI")
        self.setMinimumWidth(520)
        self.setStyleSheet(AppStyles.get_global_stylesheet())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(14)

        # Header
        eyebrow = QLabel("训练总结" if zh else "SESSION INTELLIGENCE")
        eyebrow.setObjectName("EyebrowLabel")
        title = QLabel(summary_data.get("exercise_name", "Workout"))
        title.setObjectName("PageTitle")
        layout.addWidget(eyebrow)
        layout.addWidget(title)

        # Personal record banner (if earned)
        if summary_data.get("is_new_session_pr") or summary_data.get("is_new_daily_pr"):
            pr_banner = QFrame()
            pr_banner.setStyleSheet(
                f"background-color: {AppStyles.accent()['soft']}; "
                f"border: 1px solid {AppStyles.accent_color()}; border-radius: 10px;"
            )
            pr_layout = QHBoxLayout(pr_banner)
            pr_layout.setContentsMargins(14, 10, 14, 10)
            pr_text = "新个人纪录！超越历史最佳表现" if zh else "Personal Best! You beat your previous record."
            pr_lbl = QLabel(pr_text)
            pr_lbl.setStyleSheet(f"color: {AppStyles.accent_color()}; font-weight: 800;")
            pr_layout.addWidget(pr_lbl)
            layout.addWidget(pr_banner)

        # Core KPIs grid
        grid = QGridLayout()
        grid.setSpacing(10)

        reps = summary_data.get("reps", 0)
        inc = summary_data.get("incomplete_reps", 0)
        dur = int(summary_data.get("duration_seconds", 0) or 0)
        mins, secs = divmod(dur, 60)
        avg_spd = summary_data.get("avg_rep_seconds")
        consistency = summary_data.get("form_consistency_score")
        kcal = summary_data.get("estimated_calories", 0.0)

        metrics = [
            ("有效次数" if zh else "Valid Repetitions", str(reps), True),
            ("未完成幅度" if zh else "Incomplete Attempts", str(inc), False),
            ("训练时长" if zh else "Duration", f"{mins:02d}:{secs:02d}", False),
            (
                "平均速度" if zh else "Avg Movement Speed",
                f"{avg_spd:.1f} s/rep" if avg_spd is not None else ("不适用" if zh else "N/A"),
                False,
            ),
            (
                "动作一致性" if zh else "Form Consistency",
                f"{consistency}%" if consistency is not None else ("样本不足" if zh else "Need 2+ reps"),
                consistency is not None and consistency >= 80,
            ),
            (
                "热量估算 (约)" if zh else "Calories (Estimate)",
                f"~{kcal:.1f} kcal",
                False,
            ),
        ]

        for idx, (lbl_txt, val_txt, highlight) in enumerate(metrics):
            tile = QFrame()
            tile.setObjectName("RecessedTile")
            t_lay = QVBoxLayout(tile)
            t_lay.setContentsMargins(12, 10, 12, 10)
            t_lay.setSpacing(4)
            lbl = QLabel(lbl_txt)
            lbl.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 8.5pt; font-weight: 700;")
            val = QLabel(val_txt)
            val_col = AppStyles.accent_color() if highlight else AppStyles.TEXT_PRIMARY
            val.setStyleSheet(f"color: {val_col}; font-size: 14pt; font-weight: 800;")
            t_lay.addWidget(lbl)
            t_lay.addWidget(val)
            grid.addWidget(tile, idx // 3, idx % 3)

        layout.addLayout(grid)

        # Coaching takeaways
        insights_card = QFrame()
        insights_card.setObjectName("Card")
        in_lay = QVBoxLayout(insights_card)
        in_lay.setContentsMargins(14, 12, 14, 12)
        in_lay.setSpacing(6)

        h_obs = QLabel("动作表现摘要" if zh else "Measured Performance & Areas for Improvement")
        h_obs.setObjectName("SectionTitle")
        in_lay.addWidget(h_obs)

        for item in summary_data.get("strengths", []):
            lbl = QLabel(f"+ {item}")
            lbl.setWordWrap(True)
            lbl.setStyleSheet(f"color: {AppStyles.accent_color()}; font-size: 9.5pt;")
            in_lay.addWidget(lbl)

        for item in summary_data.get("improvements", []):
            lbl = QLabel(f"- {item}")
            lbl.setWordWrap(True)
            lbl.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 9.5pt;")
            in_lay.addWidget(lbl)

        note = QLabel(
            "注：热量为基于动作与时长的估算值；动作建议仅基于角度检测，不用于医疗诊断。"
            if zh else
            "Note: Calories are estimates based on movement metrics. Form insights reflect measured joint angles only and are not medical advice."
        )
        note.setWordWrap(True)
        note.setStyleSheet(f"color: {AppStyles.TEXT_MUTED}; font-size: 8pt; margin-top: 4px;")
        in_lay.addWidget(note)
        layout.addWidget(insights_card)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        discard_btn = QPushButton("丢弃本次" if zh else "Discard")
        discard_btn.setObjectName("SecondaryButton")
        discard_btn.clicked.connect(self.reject)

        save_btn = QPushButton("保存到记录" if zh else "Save to History")
        save_btn.setObjectName("PrimaryButton")
        save_btn.setEnabled(reps > 0 or dur >= 3)
        save_btn.clicked.connect(self.accept)

        btn_row.addWidget(discard_btn)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

