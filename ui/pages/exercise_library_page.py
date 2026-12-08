"""Exercise Library page — browse exercises, view anatomical form diagrams, and launch training."""

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QFrame,
    QScrollArea,
    QDialog,
    QFormLayout,
    QSpinBox,
    QComboBox,
    QCheckBox,
    QMessageBox,
)
from PyQt5.QtCore import Qt, pyqtSignal

from core.exercise_catalog import ExerciseCatalog
from core.translations import Translations as T
from ui.charts import ExercisePoseIllustration
from ui.styles import AppStyles


class CustomExerciseDialog(QDialog):
    """Dialog allowing users to create custom JSON exercises without editing code."""

    def __init__(self, parent=None):
        super().__init__(parent)
        zh = T.get_language() == "zh"
        self.setWindowTitle("添加自定义动作" if zh else "Add Custom Exercise")
        self.setMinimumWidth(460)
        self.setStyleSheet(AppStyles.get_global_stylesheet())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        title = QLabel("新建自定义动作配置" if zh else "Create Custom Exercise")
        title.setObjectName("SectionTitle")
        desc = QLabel(
            "将保存到 data/exercises.json，使用 COCO 17 关键点索引（如肩-肘-腕: 5,7,9；髋-膝-踝: 11,13,15）。"
            if zh else
            "Saved directly to data/exercises.json using COCO-17 keypoint indices (e.g., 5,7,9 for left arm; 11,13,15 for left leg)."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 9pt;")
        layout.addWidget(title)
        layout.addWidget(desc)

        form = QFormLayout()
        form.setSpacing(10)

        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("e.g. hammer_curl")
        self.name_en_input = QLineEdit()
        self.name_en_input.setPlaceholderText("e.g. Hammer Curl")
        self.name_zh_input = QLineEdit()
        self.name_zh_input.setPlaceholderText("例如：锤式弯举")

        self.down_spin = QSpinBox()
        self.down_spin.setRange(10, 180)
        self.down_spin.setValue(155)
        self.up_spin = QSpinBox()
        self.up_spin.setRange(10, 180)
        self.up_spin.setValue(60)

        self.preset_combo = QComboBox()
        self.preset_combo.addItem("Arm / Elbow (5,7,9 & 6,8,10)", ("arm", [5, 7, 9], [6, 8, 10]))
        self.preset_combo.addItem("Shoulder (11,5,7 & 12,6,8)", ("shoulder", [11, 5, 7], [12, 6, 8]))
        self.preset_combo.addItem("Leg / Knee (11,13,15 & 12,14,16)", ("leg", [11, 13, 15], [12, 14, 16]))
        self.preset_combo.addItem("Torso / Hip (5,11,15 & 6,12,16)", ("torso", [5, 11, 15], [6, 12, 16]))

        self.leg_check = QCheckBox("Independent Left/Right Leg Counting" if not zh else "左右腿独立计数")

        form.addRow("Exercise ID:", self.code_input)
        form.addRow("English Name:", self.name_en_input)
        form.addRow("Chinese Name:", self.name_zh_input)
        form.addRow("Down Threshold (°):", self.down_spin)
        form.addRow("Up Threshold (°):", self.up_spin)
        form.addRow("Joint Angle Preset:", self.preset_combo)
        form.addRow("", self.leg_check)
        layout.addLayout(form)

        btns = QHBoxLayout()
        btns.addStretch(1)
        cancel_btn = QPushButton("取消" if zh else "Cancel")
        cancel_btn.setObjectName("SecondaryButton")
        cancel_btn.clicked.connect(self.reject)
        save_btn = QPushButton("保存动作" if zh else "Save Exercise")
        save_btn.setObjectName("PrimaryButton")
        save_btn.clicked.connect(self._on_save)
        btns.addWidget(cancel_btn)
        btns.addWidget(save_btn)
        layout.addLayout(btns)
        self.saved_code = None

    def _on_save(self):
        code = self.code_input.text().strip()
        name_en = self.name_en_input.text().strip()
        if not code or not name_en:
            QMessageBox.warning(self, "Validation", "Please provide both Exercise ID and English Name.")
            return
        name_zh = self.name_zh_input.text().strip() or name_en
        down_a = self.down_spin.value()
        up_a = self.up_spin.value()
        _, left_kp, right_kp = self.preset_combo.currentData()
        cfg = {
            "name_zh": name_zh,
            "name_en": name_en,
            "down_angle": down_a,
            "up_angle": up_a,
            "angle_direction": "decreasing" if up_a < down_a else "increasing",
            "keypoints": {"left": left_kp, "right": right_kp},
            "is_leg_exercise": self.leg_check.isChecked(),
            "angle_point": right_kp,
        }
        try:
            self.saved_code = ExerciseCatalog.save_custom_exercise(code, cfg)
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))


class ExerciseLibraryPage(QWidget):
    """Browse built-in and custom exercises with form instructions and quick-launch."""

    start_exercise_requested = pyqtSignal(str)
    exercises_updated = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._selected_category = "All"
        self._selected_code = None
        self._exercises = []
        self._filter_buttons = {}
        self._build_ui()
        self.refresh_exercises()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(18)

        # Left column: Search, filter chips, and exercise card grid
        left_col = QVBoxLayout()
        left_col.setSpacing(12)

        hdr = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        self.eyebrow_lbl = QLabel("MOVEMENT DATABASE")
        self.eyebrow_lbl.setObjectName("EyebrowLabel")
        self.title_lbl = QLabel("Exercise Library")
        self.title_lbl.setObjectName("PageTitle")
        title_box.addWidget(self.eyebrow_lbl)
        title_box.addWidget(self.title_lbl)

        self.add_custom_btn = QPushButton("+ Add Custom Exercise")
        self.add_custom_btn.setObjectName("SecondaryButton")
        self.add_custom_btn.clicked.connect(self._open_custom_dialog)

        hdr.addLayout(title_box)
        hdr.addStretch(1)
        hdr.addWidget(self.add_custom_btn)
        left_col.addLayout(hdr)

        # Search + filter bar
        filter_row = QHBoxLayout()
        filter_row.setSpacing(8)
        self.search_input = QLineEdit()
        self.search_input.setMinimumWidth(190)
        self.search_input.setPlaceholderText("Search exercises or muscle groups...")
        self.search_input.textChanged.connect(self._render_grid)
        filter_row.addWidget(self.search_input, 1)

        for cat in ("All", "Lower Body", "Upper Body", "Core", "Custom"):
            btn = QPushButton(cat)
            btn.setObjectName("ChipButton")
            btn.setCheckable(True)
            btn.setChecked(cat == "All")
            btn.clicked.connect(lambda _, c=cat: self._set_category(c))
            self._filter_buttons[cat] = btn
            filter_row.addWidget(btn)
        left_col.addLayout(filter_row)

        # Scrollable Grid
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        self.grid_host = QWidget()
        self.grid_layout = QGridLayout(self.grid_host)
        self.grid_layout.setContentsMargins(0, 4, 4, 4)
        self.grid_layout.setSpacing(12)
        scroll.setWidget(self.grid_host)
        left_col.addWidget(scroll, 1)

        root.addLayout(left_col, 3)

        # Right column: Selected Exercise Detail Panel
        self.detail_card = QFrame()
        self.detail_card.setObjectName("Card")
        self.detail_card.setMinimumWidth(370)
        self.detail_card.setMaximumWidth(450)

        detail_scroll = QScrollArea()
        detail_scroll.setWidgetResizable(True)
        detail_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        detail_scroll.setFrameShape(QFrame.NoFrame)
        detail_scroll_inner = QWidget()
        d_lay = QVBoxLayout(detail_scroll_inner)
        d_lay.setContentsMargins(18, 18, 18, 18)
        d_lay.setSpacing(12)

        self.detail_category = QLabel("LOWER BODY")
        self.detail_category.setObjectName("EyebrowLabel")
        self.detail_title = QLabel("Squat")
        self.detail_title.setObjectName("PageTitle")
        self.detail_badges = QHBoxLayout()
        self.detail_badges.setSpacing(8)
        self.diff_pill = QLabel("Beginner")
        self.diff_pill.setObjectName("AccentPill")
        self.angle_pill = QLabel("110° – 160°")
        self.angle_pill.setObjectName("BadgePill")
        self.kcal_pill = QLabel("~0.35 kcal/rep (est.)")
        self.kcal_pill.setObjectName("BadgePill")
        self.detail_badges.addWidget(self.diff_pill)
        self.detail_badges.addWidget(self.angle_pill)
        self.detail_badges.addWidget(self.kcal_pill)
        self.detail_badges.addStretch(1)

        self.detail_illustration = ExercisePoseIllustration(compact=False)

        self.muscles_hdr = QLabel("Targeted Muscles")
        self.muscles_hdr.setObjectName("SectionTitle")
        self.muscles_text = QLabel("")
        self.muscles_text.setWordWrap(True)
        self.muscles_text.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY};")

        self.inst_hdr = QLabel("Execution Instructions")
        self.inst_hdr.setObjectName("SectionTitle")
        self.inst_list = QVBoxLayout()
        self.inst_list.setSpacing(5)

        self.cues_hdr = QLabel("Form & Camera Tips")
        self.cues_hdr.setObjectName("SectionTitle")
        self.cues_text = QLabel("")
        self.cues_text.setWordWrap(True)
        self.cues_text.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY};")

        self.train_cta = QPushButton("Train This Exercise")
        self.train_cta.setObjectName("PrimaryButton")
        self.train_cta.setMinimumHeight(42)
        self.train_cta.clicked.connect(self._on_train_clicked)

        d_lay.addWidget(self.detail_category)
        d_lay.addWidget(self.detail_title)
        d_lay.addLayout(self.detail_badges)
        d_lay.addWidget(self.detail_illustration)
        d_lay.addWidget(self.muscles_hdr)
        d_lay.addWidget(self.muscles_text)
        d_lay.addWidget(self.inst_hdr)
        d_lay.addLayout(self.inst_list)
        d_lay.addWidget(self.cues_hdr)
        d_lay.addWidget(self.cues_text)
        d_lay.addStretch(1)
        d_lay.addWidget(self.train_cta)

        detail_scroll.setWidget(detail_scroll_inner)
        dc_lay = QVBoxLayout(self.detail_card)
        dc_lay.setContentsMargins(0, 0, 0, 0)
        dc_lay.addWidget(detail_scroll)

        root.addWidget(self.detail_card, 2)

    def _set_category(self, cat):
        self._selected_category = cat
        for key, btn in self._filter_buttons.items():
            btn.setChecked(key == cat)
        self._render_grid()

    def refresh_exercises(self):
        lang = T.get_language()
        zh = lang == "zh"
        self.eyebrow_lbl.setText("动作百科库" if zh else "MOVEMENT DATABASE")
        self.title_lbl.setText("动作库" if zh else "Exercise Library")
        self.add_custom_btn.setText("+ 添加自定义动作" if zh else "+ Add Custom Exercise")
        self.search_input.setPlaceholderText("搜索动作名称或目标肌群..." if zh else "Search exercises or muscle groups...")
        self.muscles_hdr.setText("目标肌群" if zh else "Targeted Muscles")
        self.inst_hdr.setText("动作步骤" if zh else "Execution Instructions")
        self.cues_hdr.setText("姿态要点与机位建议" if zh else "Form & Camera Tips")
        self.train_cta.setText("立即训练该动作" if zh else "Train This Exercise")

        self._exercises = ExerciseCatalog.get_all_exercises(language=lang)
        if self._exercises and (not self._selected_code or not any(e["code"] == self._selected_code for e in self._exercises)):
            self._selected_code = self._exercises[0]["code"]
        self._render_grid()
        self._render_detail()

    def _render_grid(self):
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        query = self.search_input.text().strip().lower()
        filtered = []
        for ex in self._exercises:
            if self._selected_category == "Custom" and ex["is_builtin"]:
                continue
            elif self._selected_category not in ("All", "Custom") and ex["category_en"] != self._selected_category:
                continue
            if query:
                haystack = " ".join([ex["name"], ex["name_en"], ex["name_zh"], *ex["muscles"]]).lower()
                if query not in haystack:
                    continue
            filtered.append(ex)

        if not filtered:
            empty = QLabel("未找到匹配的训练动作。" if T.get_language() == "zh" else "No exercises match your search.")
            empty.setStyleSheet(f"color: {AppStyles.TEXT_MUTED}; padding: 24px;")
            self.grid_layout.addWidget(empty, 0, 0)
            return

        cols = 2
        for idx, ex in enumerate(filtered):
            card = QFrame()
            is_selected = ex["code"] == self._selected_code
            card.setObjectName("CardInteractive")
            if is_selected:
                card.setStyleSheet(
                    f"QFrame#CardInteractive {{ background-color: {AppStyles.BG_ELEVATED}; "
                    f"border: 1.5px solid {AppStyles.accent_color()}; border-radius: 12px; }}"
                )
            card.setCursor(Qt.PointingHandCursor)

            c_lay = QVBoxLayout(card)
            c_lay.setContentsMargins(14, 12, 14, 12)
            c_lay.setSpacing(8)

            top = QHBoxLayout()
            name_lbl = QLabel(ex["name"])
            name_lbl.setStyleSheet("font-size: 11.5pt; font-weight: 800;")
            diff_lbl = QLabel(ex["difficulty"])
            diff_lbl.setObjectName("BadgePill")
            top.addWidget(name_lbl, 1)
            top.addWidget(diff_lbl)

            illus = ExercisePoseIllustration(compact=True)
            illus.set_exercise_visual(ex["poses"], ex.get("angle_point"))

            muscles_lbl = QLabel(" • ".join(ex["muscles"][:3]))
            muscles_lbl.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 8.5pt;")
            muscles_lbl.setWordWrap(True)

            bottom = QHBoxLayout()
            cat_lbl = QLabel(ex["category"])
            cat_lbl.setStyleSheet(f"color: {AppStyles.accent_color()}; font-size: 8.5pt; font-weight: 700;")
            select_btn = QPushButton("详情" if T.get_language() == "zh" else "Details")
            select_btn.setObjectName("SmallSecondaryButton")
            select_btn.clicked.connect(lambda _, c=ex["code"]: self._select_exercise(c))
            train_btn = QPushButton("训练" if T.get_language() == "zh" else "Train")
            train_btn.setObjectName("SmallPrimaryButton")
            train_btn.clicked.connect(lambda _, c=ex["code"]: self.start_exercise_requested.emit(c))
            bottom.addWidget(cat_lbl)
            bottom.addStretch(1)
            bottom.addWidget(select_btn)
            bottom.addWidget(train_btn)

            c_lay.addLayout(top)
            c_lay.addWidget(illus)
            c_lay.addWidget(muscles_lbl)
            c_lay.addLayout(bottom)

            card.mousePressEvent = lambda e, c=ex["code"]: self._select_exercise(c)
            self.grid_layout.addWidget(card, idx // cols, idx % cols)

        self.grid_layout.setRowStretch((len(filtered) + 1) // cols + 1, 1)

    def _select_exercise(self, code):
        self._selected_code = code
        self._render_grid()
        self._render_detail()

    def _render_detail(self):
        ex = next((e for e in self._exercises if e["code"] == self._selected_code), None)
        if not ex:
            return
        zh = T.get_language() == "zh"
        self.detail_category.setText(ex["category"].upper())
        self.detail_title.setText(ex["name"])
        self.diff_pill.setText(ex["difficulty"])
        self.angle_pill.setText(f"{ex['down_angle']}° – {ex['up_angle']}°")
        self.kcal_pill.setText(f"~{ex['kcal_per_rep']:.2f} kcal ({'约' if zh else 'est.'})")
        self.detail_illustration.set_exercise_visual(ex["poses"], ex.get("angle_point"))
        self.muscles_text.setText(", ".join(ex["muscles"]))

        while self.inst_list.count():
            it = self.inst_list.takeAt(0)
            if it.widget():
                it.widget().deleteLater()

        for i, step in enumerate(ex["instructions"], 1):
            lbl = QLabel(f"{i}. {step}")
            lbl.setWordWrap(True)
            lbl.setStyleSheet(f"color: {AppStyles.TEXT_PRIMARY}; font-size: 9.5pt;")
            self.inst_list.addWidget(lbl)

        cues_lines = [f"• {c}" for c in ex["cues"]]
        cues_lines.append(f"• {'机位建议' if zh else 'Camera Tip'}: {ex['camera_tip']}")
        self.cues_text.setText("\n".join(cues_lines))

    def _on_train_clicked(self):
        if self._selected_code:
            self.start_exercise_requested.emit(self._selected_code)

    def _open_custom_dialog(self):
        dlg = CustomExerciseDialog(self)
        if dlg.exec_() == QDialog.Accepted and dlg.saved_code:
            self._selected_code = dlg.saved_code
            self.refresh_exercises()
            self.exercises_updated.emit()

