"""Bilingual English / Chinese localization strings for FormFit AI."""


class Translations:
    """Translation module providing English and Chinese interface text."""

    current_language = "en"

    translations = {
        # Brand & Core Identity
        "app_title": {
            "en": "FormFit AI — Train Smarter. Move Better.",
            "zh": "FormFit AI — 科学训练，更优动作",
        },
        "brand_name": {
            "en": "FormFit AI",
            "zh": "FormFit AI",
        },
        "brand_tagline": {
            "en": "Train Smarter. Move Better.",
            "zh": "科学训练，更优动作",
        },
        "app_subtitle": {
            "en": "AI Pose & Performance Coach",
            "zh": "AI 姿态分析与智能健身教练",
        },
        "ready": {
            "en": "Ready",
            "zh": "准备就绪",
        },
        "prepare": {
            "en": "Ready",
            "zh": "准备中",
        },

        # Navigation Sections
        "nav_dashboard": {"en": "Dashboard", "zh": "训练概览"},
        "nav_live_training": {"en": "Live Training", "zh": "实时训练"},
        "nav_exercise_library": {"en": "Exercise Library", "zh": "动作库"},
        "nav_workout_history": {"en": "Workout History", "zh": "训练记录"},
        "nav_settings": {"en": "Profile & Settings", "zh": "个人与设置"},

        # Menu Bar
        "tools_menu": {"en": "Tools", "zh": "工具"},
        "mode_menu": {"en": "Navigate", "zh": "页面导航"},
        "help_menu": {"en": "Help", "zh": "帮助"},
        "language_menu": {"en": "Language", "zh": "语言"},
        "chinese": {"en": "Chinese (中文)", "zh": "中文"},
        "english": {"en": "English", "zh": "英文"},
        "skeleton_display": {"en": "Skeleton", "zh": "显示骨架"},
        "video_file": {"en": "Open Video File", "zh": "打开视频文件"},
        "camera_mode": {"en": "Switch to Camera Mode", "zh": "切换到摄像头模式"},
        "rotation_mode": {"en": "Vertical", "zh": "竖屏旋转"},
        "workout_mode": {"en": "Live Training", "zh": "实时训练"},
        "stats_mode": {"en": "Workout History", "zh": "训练记录"},
        "about": {"en": "About FormFit AI", "zh": "关于 FormFit AI"},

        # Live Training & Camera
        "camera_feed": {"en": "Live Camera Feed", "zh": "实时视觉画面"},
        "tracking_status": {"en": "RTMPose Engine", "zh": "RTMPose 姿态引擎"},
        "live_session": {"en": "LIVE TELEMETRY", "zh": "实时运动数据"},
        "camera_fps": {"en": "CAM FPS", "zh": "摄像头帧率"},
        "ai_fps": {"en": "AI FPS", "zh": "AI 推理帧率"},
        "exercise_data": {"en": "Exercise Data", "zh": "运动数据"},
        "count_completed": {"en": "Repetitions", "zh": "完成次数"},
        "current_angle": {"en": "Joint Angle", "zh": "当前角度"},
        "control_options": {"en": "Controls", "zh": "训练控制"},
        "exercise_type": {"en": "Exercise", "zh": "训练动作"},
        "counter_controls": {"en": "Counter Controls", "zh": "计数控制"},
        "camera": {"en": "Camera", "zh": "摄像头"},
        "increase": {"en": "Increase", "zh": "增加"},
        "decrease": {"en": "Decrease", "zh": "减少"},
        "reset": {"en": "Reset", "zh": "重置"},
        "confirm": {"en": "Save Set", "zh": "保存本组"},
        "start_training": {"en": "Start", "zh": "开始训练"},
        "pause_training": {"en": "Pause", "zh": "暂停"},
        "resume_training": {"en": "Resume", "zh": "继续"},
        "stop_training": {"en": "Stop & Finish", "zh": "结束并总结"},
        "phase_display": {"en": "Movement Phase", "zh": "动作阶段"},
        "current_phase": {"en": "Movement Status", "zh": "当前状态"},
        "up": {"en": "Up / Extended", "zh": "上升 / 伸展"},
        "down": {"en": "Down / Flexed", "zh": "下降 / 收缩"},
        "rest": {"en": "Rest", "zh": "休息"},

        # Exercise names fallback
        "squat": {"en": "Squat", "zh": "深蹲"},
        "pushup": {"en": "Push-up", "zh": "俯卧撑"},
        "situp": {"en": "Sit-up", "zh": "仰卧起坐"},
        "bicep_curl": {"en": "Bicep Curl", "zh": "弯举"},
        "lateral_raise": {"en": "Lateral Raise", "zh": "侧平举"},
        "overhead_press": {"en": "Overhead Press", "zh": "推举"},
        "leg_raise": {"en": "Leg Raise", "zh": "抬腿"},
        "knee_raise": {"en": "Knee Raise", "zh": "抬膝"},
        "knee_press": {"en": "Knee Press", "zh": "压膝"},
        "crunch": {"en": "Crunch", "zh": "卷腹"},
        "pullup": {"en": "Pull-up", "zh": "引体向上"},
        "left_knee_press": {"en": "Left Knee Press", "zh": "左压膝"},
        "right_knee_press": {"en": "Right Knee Press", "zh": "右压膝"},

        # Status & Feedback
        "welcome": {"en": "Welcome to FormFit AI", "zh": "欢迎使用 FormFit AI"},
        "language_changed": {"en": "Language updated", "zh": "界面语言已切换"},
        "switched_to_workout": {"en": "Live Training ready", "zh": "已切换到实时训练"},
        "switched_to_stats": {"en": "Viewing Workout History", "zh": "已切换到训练记录"},
        "counter_reset": {"en": "Counter reset", "zh": "计数器已重置"},
        "goal_reached": {"en": "Daily goal reached!", "zh": "今日目标已达成！"},
        "goal_updated": {"en": "Goal updated", "zh": "目标已更新"},

        # Stats & History
        "fitness_statistics": {"en": "Workout History & Analytics", "zh": "训练历史与数据分析"},
        "workout_stats_panel": {"en": "Workout History & Analytics", "zh": "训练历史与数据分析"},
        "today_tab": {"en": "Today", "zh": "今日"},
        "today_progress": {"en": "Today", "zh": "今日"},
        "week_tab": {"en": "Week", "zh": "本周"},
        "week_stats": {"en": "Weekly Totals", "zh": "本周统计"},
        "month_tab": {"en": "Month", "zh": "本月"},
        "month_stats": {"en": "Monthly Totals", "zh": "本月统计"},
        "goals_tab": {"en": "Goals", "zh": "目标"},
        "fitness_goals": {"en": "Goals", "zh": "目标"},
        "today_exercise_progress": {"en": "Today's Exercise Progress", "zh": "今日动作进度"},
        "no_goals_message": {"en": "No daily exercise goals configured", "zh": "暂未设置每日训练目标"},
        "today_total": {"en": "Today's Total", "zh": "今日总计"},
        "total_completion": {"en": "Today's Total: {count} reps", "zh": "今日总计完成: {count} 次"},
        "weekly_progress": {"en": "Weekly Activity", "zh": "本周运动进度"},
        "weekly_workout_days": {"en": "Active Days This Week", "zh": "本周训练天数"},
        "monthly_progress": {"en": "Monthly Activity", "zh": "本月运动进度"},
        "monthly_stats": {"en": "Monthly Active Days", "zh": "本月训练统计"},
        "workout_goals": {"en": "Personal Fitness Goals", "zh": "个人训练目标"},
        "daily_goals": {"en": "Daily Target (reps)", "zh": "每日目标 (次)"},
        "weekly_goals": {"en": "Weekly Frequency", "zh": "每周训练频率"},
        "days_per_week": {"en": "Workout Days / Week", "zh": "每周训练天数"},
        "save_goals": {"en": "Save Goals", "zh": "保存目标"},

        # Video & Model Controls
        "open_video": {"en": "Open Video File", "zh": "打开视频文件"},
        "video_files": {"en": "Video Files (*.mp4 *.avi *.mov *.wmv *.mkv)", "zh": "视频文件 (*.mp4 *.avi *.mov *.wmv *.mkv)"},
        "error_opening_video": {"en": "Failed to open video file", "zh": "无法打开视频文件"},
        "video_loaded": {"en": "Video loaded: ", "zh": "视频已加载: "},
        "model_type": {"en": "Pose Model", "zh": "姿态模型"},
        "lightweight": {"en": "Lightweight", "zh": "轻量模型"},
        "balanced": {"en": "Balanced", "zh": "平衡模型"},
        "performance": {"en": "Performance", "zh": "高精度模型"},
        "changing_model": {"en": "Switching pose model to", "zh": "正在切换模型到"},
        "model_changed_to": {"en": "Pose model active:", "zh": "模型已切换为"},
        "model_change_failed": {"en": "Pose model switch failed", "zh": "模型切换失败"},
        "severe_error": {"en": "Unexpected error occurred", "zh": "发生严重错误，请重启应用"},
        "mirror_mode": {"en": "Mirror", "zh": "镜像模式"},
        "gpu_acceleration": {"en": "GPU Mode", "zh": "GPU 加速"},
        "gpu_enabled": {"en": "GPU acceleration enabled", "zh": "已启用 GPU 加速"},
        "gpu_disabled": {"en": "Switched to CPU mode", "zh": "已切换到 CPU 模式"},
        "gpu_not_available": {"en": "No CUDA GPU detected — CPU active", "zh": "未检测到可用 GPU，仅支持 CPU 模式"},

        # About HTML (Preserving Open-Source Good-GYM & rtmlib Attribution)
        "about_title": {"en": "About FormFit AI", "zh": "关于 FormFit AI"},
        "about_html": {
            "en": """
                <h2>FormFit AI — Train Smarter. Move Better.</h2>
                <p><b>Version:</b> 2.0.0</p>
                <p>An intelligent desktop AI fitness assistant powered by real-time pose estimation, measurable joint-angle telemetry, movement coaching, and personal workout analytics.</p>
                <p><b>Core Capabilities:</b></p>
                <ul>
                    <li>Local CPU-compatible RTMPose 17-keypoint pose tracking</li>
                    <li>Automatic repetition counting &amp; custom JSON exercise definitions</li>
                    <li>Real-time posture observations, range checks &amp; voice guidance</li>
                    <li>Dashboard, Exercise Library, Workout History &amp; Personal Records</li>
                </ul>
                <hr/>
                <p><b>Open-Source Attribution (MIT License):</b></p>
                <p>FormFit AI preserves and builds upon the open-source pose detection &amp; counting engine of
                <a href="https://github.com/yo-WASSUP/Good-GYM">Good-GYM</a> by Spike Don, and
                <a href="https://github.com/Tau-J/rtmlib">rtmlib / RTMPose</a>.</p>
                <p><i>Disclaimer: FormFit AI provides general fitness movement guidance based on camera angle heuristics and does not diagnose medical conditions or injuries.</i></p>
            """,
            "zh": """
                <h2>FormFit AI — 科学训练，更优动作</h2>
                <p><b>版本：</b>2.0.0</p>
                <p>基于实时人体姿态识别的智能 AI 健身助手，提供动作计数、角度测量、实时训练指导与个性化训练数据分析。</p>
                <p><b>核心特性：</b></p>
                <ul>
                    <li>本地 CPU 兼容的 RTMPose 17关键点姿态追踪</li>
                    <li>自动计数与自定义动作 JSON 配置</li>
                    <li>基于真实角度的姿态观察反馈与语音提示</li>
                    <li>训练概览、动作库、历史统计与个人纪录面板</li>
                </ul>
                <hr/>
                <p><b>开源致谢（MIT License）：</b></p>
                <p>FormFit AI 基于 Spike Don 开源的
                <a href="https://github.com/yo-WASSUP/Good-GYM">Good-GYM</a> 引擎及
                <a href="https://github.com/Tau-J/rtmlib">rtmlib / RTMPose</a> 构建。</p>
                <p><i>提示：FormFit AI 仅提供基于视觉测量的通用运动反馈，不进行医疗或伤病诊断。</i></p>
            """,
        },
    }

    @classmethod
    def get(cls, key):
        if key in cls.translations:
            entry = cls.translations[key]
            return entry.get(cls.current_language, entry.get("en", key))
        return key

    @classmethod
    def get_language(cls):
        return cls.current_language

    @classmethod
    def set_language(cls, language):
        if language in ["zh", "en"]:
            cls.current_language = language
            return True
        return False
