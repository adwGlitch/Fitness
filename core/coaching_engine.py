"""Real-time AI Coaching & Workout Intelligence built on RTMPose & ExerciseCounter telemetry."""

import math
import time
import numpy as np


def _valid_pt(pt):
    return pt is not None and len(pt) >= 2 and not (pt[0] == 0 and pt[1] == 0)


def _midpoint(p1, p2):
    return ((float(p1[0]) + float(p2[0])) * 0.5, (float(p1[1]) + float(p2[1])) * 0.5)


def _angle_3pts(a, b, c):
    a_arr = np.array(a, dtype=np.float64)
    b_arr = np.array(b, dtype=np.float64)
    c_arr = np.array(c, dtype=np.float64)
    ba = a_arr - b_arr
    bc = c_arr - b_arr
    na = np.linalg.norm(ba)
    nc = np.linalg.norm(bc)
    if na == 0 or nc == 0:
        return None
    cos_v = np.clip(np.dot(ba, bc) / (na * nc), -1.0, 1.0)
    return float(np.degrees(np.arccos(cos_v)))


class CoachingEngine:
    """Produces measurable movement observations and non-medical coaching feedback."""

    def __init__(self):
        self._last_rep_count = 0
        self._last_incomplete_count = 0
        self._last_cue_time = 0.0
        self._active_feedback = {
            "status_label": "Ready",
            "observation": "Waiting for pose alignment inside camera frame.",
            "suggestion": "Step into full view and press Start to begin tracking.",
            "quality": "neutral",  # "good" | "caution" | "neutral"
            "voice_cue": None,
        }

    def reset(self):
        self._last_rep_count = 0
        self._last_incomplete_count = 0
        self._last_cue_time = 0.0
        self._active_feedback = {
            "status_label": "Ready",
            "observation": "Waiting for pose alignment inside camera frame.",
            "suggestion": "Step into full view and press Start to begin tracking.",
            "quality": "neutral",
            "voice_cue": None,
        }

    def evaluate_frame(
        self,
        exercise_type,
        keypoints,
        counter_telemetry,
        exercise_config=None,
        session_state="ready",
        daily_goal=0,
        today_prior_reps=0,
        language="en",
    ):
        """Analyze current pose + telemetry; returns separate measured observation and coaching tip."""
        zh = language == "zh"
        if session_state == "paused":
            return {
                "status_label": "已暂停" if zh else "Paused",
                "observation": "会话处于暂停状态，当前不计入次数。" if zh else "Session paused — repetition counting is on hold.",
                "suggestion": "准备好后点击继续恢复训练。" if zh else "Press Resume when you are ready to continue.",
                "quality": "neutral",
                "voice_cue": None,
            }

        if session_state != "active":
            return {
                "status_label": "准备就绪" if zh else "Ready",
                "observation": "等待开始实时训练追踪。" if zh else "Camera ready for real-time pose tracking.",
                "suggestion": "确保训练部位清晰入镜，点击“开始训练”。" if zh else "Position yourself in frame and press Start Training.",
                "quality": "neutral",
                "voice_cue": None,
            }

        reps = counter_telemetry.get("valid_reps", 0)
        inc_reps = counter_telemetry.get("incomplete_reps", 0)
        stage = counter_telemetry.get("stage")
        angle = counter_telemetry.get("smoothed_angle")
        left_a = counter_telemetry.get("left_angle")
        right_a = counter_telemetry.get("right_angle")
        rom_peaks = counter_telemetry.get("rom_peaks", [])

        rep_increased = reps > self._last_rep_count
        inc_increased = inc_reps > self._last_incomplete_count
        self._last_rep_count = reps
        self._last_incomplete_count = inc_reps

        # Visibility check
        if keypoints is None or angle is None:
            return {
                "status_label": "寻找姿态中" if zh else "Detecting Pose",
                "observation": "未检测到目标动作所需的关键关节点。" if zh else "Required joint landmarks are not fully detected.",
                "suggestion": "请适当后退或调整光线，确保全身在画面中。" if zh else "Step back slightly and keep your working joints in view.",
                "quality": "caution",
                "voice_cue": None,
            }

        now = time.time()
        voice_cue = None
        cfg = exercise_config or {}
        down_th = cfg.get("down_angle", 110)
        up_th = cfg.get("up_angle", 160)
        direction = cfg.get("angle_direction") or ("decreasing" if up_th < down_th else "increasing")

        # 1. Immediate milestone / rep completion feedback
        if rep_increased:
            peak = rom_peaks[-1] if rom_peaks else angle
            total_today = today_prior_reps + reps
            if daily_goal and total_today == daily_goal:
                msg = "今日目标已完成！你的这组训练很出色。" if zh else "Your set goal is complete! Great work."
                return {
                    "status_label": "目标达成" if zh else "Goal Reached",
                    "observation": (f"第 {reps} 次完成 • 峰值角度 {int(round(peak))}°" if zh else f"Rep #{reps} counted • Peak angle {int(round(peak))}°"),
                    "suggestion": msg,
                    "quality": "good",
                    "voice_cue": "Your set is complete." if not zh else "目标已完成，表现出色。",
                }

            deep_good = (
                (exercise_type == "squat" and peak <= down_th - 10)
                or (exercise_type == "pushup" and peak <= down_th - 12)
                or (exercise_type == "bicep_curl" and peak <= up_th - 8)
            )
            if deep_good:
                cue_text = "下蹲深度很棒！" if (zh and exercise_type == "squat") else ("幅度很充分！" if zh else ("Great depth!" if exercise_type in ("squat", "pushup") else "Good repetition!"))
                voice_cue = cue_text
            else:
                cue_text = "动作达标，继续保持！" if zh else "Good repetition!"
                if reps == 1 or reps % 5 == 0:
                    voice_cue = cue_text

            self._active_feedback = {
                "status_label": "动作完成" if zh else "Rep Counted",
                "observation": (f"已完成 {reps} 次 • 测量角度 {int(round(peak))}°" if zh else f"Rep #{reps} completed • Measured peak {int(round(peak))}°"),
                "suggestion": cue_text,
                "quality": "good",
                "voice_cue": voice_cue,
            }
            self._last_cue_time = now
            return dict(self._active_feedback)

        # 2. Incomplete rep observation
        if inc_increased:
            voice_cue = "幅度再深一点完成动作。" if zh else "Complete the full range of motion."
            self._active_feedback = {
                "status_label": "幅度不足" if zh else "Partial Range",
                "observation": "检测到未达到目标角度阈值的折返动作。" if zh else "Movement returned before reaching target threshold angle.",
                "suggestion": (
                    f"请下放至目标阈值（{down_th}°）再起身。"
                    if zh and direction == "increasing"
                    else f"Reach past {down_th if direction == 'increasing' else up_th}° to count the rep."
                ),
                "quality": "caution",
                "voice_cue": voice_cue if (now - self._last_cue_time >= 3.5) else None,
            }
            if self._active_feedback["voice_cue"]:
                self._last_cue_time = now
            return dict(self._active_feedback)

        # 3. Real-time posture geometry observations (strictly measurable, non-medical)
        posture_obs, posture_tip, posture_voice = self._check_posture_geometry(
            exercise_type, keypoints, angle, left_a, right_a, cfg, zh
        )
        if posture_obs:
            speak = posture_voice if (posture_voice and now - self._last_cue_time >= 4.5) else None
            if speak:
                self._last_cue_time = now
            return {
                "status_label": "姿态提示" if zh else "Form Check",
                "observation": posture_obs,
                "suggestion": posture_tip,
                "quality": "caution",
                "voice_cue": speak,
            }

        # 4. Normal phase status + angle readout
        if stage == "down":
            phase_text = "下降/底部" if zh else "Lowering / Bottom"
        elif stage == "up":
            phase_text = "上升/起始" if zh else "Extended / Top"
        else:
            phase_text = "追踪中" if zh else "Tracking"

        sym_note = ""
        if left_a is not None and right_a is not None and not cfg.get("is_leg_exercise", False):
            sym_pct = max(0, int(round(100 * (1 - min(1.0, abs(left_a - right_a) / 45.0)))))
            sym_note = f" • {'左右对称' if zh else 'Symmetry'} {sym_pct}%"

        obs = (
            f"当前测量角度: {int(round(angle))}°{sym_note}"
            if zh
            else f"Measured angle: {int(round(angle))}°{sym_note}"
        )
        tip = self._default_phase_tip(exercise_type, stage, angle, down_th, up_th, direction, zh)

        return {
            "status_label": phase_text,
            "observation": obs,
            "suggestion": tip,
            "quality": "neutral",
            "voice_cue": None,
        }

    def _check_posture_geometry(self, exercise_type, kp, angle, left_a, right_a, cfg, zh):
        """Evaluate measurable alignment heuristics without making medical claims."""
        # Knee inward collapse heuristic in squat while descending/bottom
        if exercise_type == "squat" and angle < 145:
            if _valid_pt(kp[11]) and _valid_pt(kp[12]) and _valid_pt(kp[13]) and _valid_pt(kp[14]) and _valid_pt(kp[15]) and _valid_pt(kp[16]):
                hip_w = abs(float(kp[11][0]) - float(kp[12][0]))
                ankle_w = abs(float(kp[15][0]) - float(kp[16][0]))
                knee_w = abs(float(kp[13][0]) - float(kp[14][0]))
                if hip_w > 18 and ankle_w > 18 and knee_w < ankle_w * 0.76:
                    return (
                        f"双膝间距 ({int(knee_w)}px) 明显窄于双踝间距 ({int(ankle_w)}px)。" if zh else f"Measured knee spacing ({int(knee_w)}px) narrower than ankle stance ({int(ankle_w)}px).",
                        "避免膝盖内扣，下蹲时主动将膝盖向外打开对准脚尖。" if zh else "Avoid letting your knees collapse inward; press knees gently over your toes.",
                        "避免膝盖内扣" if zh else "Avoid letting your knees collapse inward.",
                    )

        # Torso lean check for standing upper-body / squat
        if exercise_type in ("squat", "overhead_press", "bicep_curl", "lateral_raise"):
            if _valid_pt(kp[5]) and _valid_pt(kp[6]) and _valid_pt(kp[11]) and _valid_pt(kp[12]):
                sh_mid = _midpoint(kp[5], kp[6])
                hip_mid = _midpoint(kp[11], kp[12])
                dx = abs(sh_mid[0] - hip_mid[0])
                dy = abs(hip_mid[1] - sh_mid[1])
                if dy > 25:
                    lean_deg = math.degrees(math.atan2(dx, dy))
                    threshold = 34.0 if exercise_type == "squat" else 18.0
                    if lean_deg > threshold:
                        return (
                            f"躯干前倾/偏移角度约 {int(round(lean_deg))}°。" if zh else f"Torso lean measured at ~{int(round(lean_deg))}° from vertical.",
                            "保持躯干稳定，收紧核心不要前后晃动。" if zh else "Keep your torso stable and brace your core.",
                            "保持躯干稳定" if zh else "Keep your torso stable.",
                        )

        # Plank line check for push-up
        if exercise_type == "pushup":
            for sh_i, hip_i, ank_i in ((5, 11, 15), (6, 12, 16)):
                if _valid_pt(kp[sh_i]) and _valid_pt(kp[hip_i]) and _valid_pt(kp[ank_i]):
                    body_angle = _angle_3pts(kp[sh_i], kp[hip_i], kp[ank_i])
                    if body_angle is not None and body_angle < 152:
                        return (
                            f"肩-髋-踝夹角为 {int(round(body_angle))}°（未成直线）。" if zh else f"Shoulder-hip-ankle line measured at {int(round(body_angle))}°.",
                            "保持核心收紧，让躯干和臀部保持一条平稳直线。" if zh else "Keep your torso stable and maintain a straight plank line.",
                            "保持躯干稳定" if zh else "Keep your torso stable.",
                        )
                    break

        # Bilateral symmetry warning for symmetric movements
        if (
            not cfg.get("is_leg_exercise", False)
            and left_a is not None
            and right_a is not None
            and abs(left_a - right_a) > 20.0
        ):
            diff = int(round(abs(left_a - right_a)))
            return (
                f"左侧 {int(round(left_a))}° 与右侧 {int(round(right_a))}° 相差 {diff}°。" if zh else f"Left ({int(round(left_a))}°) vs right ({int(round(right_a))}°) differs by {diff}°.",
                "左右两侧发力尽量同步，保持动作对称。" if zh else "Keep both sides moving evenly for balanced control.",
                None,
            )

        return None, None, None

    @staticmethod
    def _default_phase_tip(exercise_type, stage, angle, down_th, up_th, direction, zh):
        if exercise_type == "squat" and stage == "up" and down_th <= angle <= down_th + 20:
            return "继续下蹲一点即可达到标准深度。" if zh else f"Lower slightly past {int(down_th)}° for full squat depth."
        if exercise_type == "pushup" and stage == "up" and down_th <= angle <= down_th + 18:
            return "再下降一点让手肘角度更充分。" if zh else "Control down a touch deeper to finish the rep."
        if direction == "decreasing" and stage == "down":
            return "匀速发力完成向心收缩。" if zh else "Drive smoothly through the concentric phase."
        if stage == "down":
            return "稳住底部姿态并顺畅起身。" if zh else "Hold briefly, then return smoothly to the start position."
        return "保持呼吸平稳与动作节奏。" if zh else "Maintain steady tempo and controlled alignment."

    @staticmethod
    def summarize_session(exercise_name, telemetry, duration_seconds, language="en"):
        """Generate factual workout intelligence highlights and improvement areas."""
        zh = language == "zh"
        valid_reps = telemetry.get("valid_reps", 0)
        incomplete_reps = telemetry.get("incomplete_reps", 0)
        consistency = telemetry.get("form_consistency_score")
        avg_rep_s = telemetry.get("avg_rep_seconds")
        mean_sym = telemetry.get("mean_symmetry")

        strengths = []
        improvements = []

        if valid_reps > 0:
            strengths.append(
                f"完成 {valid_reps} 次有效 {exercise_name}。" if zh else f"Completed {valid_reps} valid {exercise_name} repetitions."
            )
        if consistency is not None:
            if consistency >= 85:
                strengths.append(
                    f"动作一致性得分 {consistency}%（幅度与节奏非常稳定）。"
                    if zh else f"Strong form consistency ({consistency}%) across measured reps."
                )
            elif consistency < 70:
                improvements.append(
                    f"动作一致性为 {consistency}%：建议每次尽量保持相近的下放幅度与速度。"
                    if zh else f"Form consistency measured {consistency}% — aim for uniform depth and tempo on every rep."
                )

        if mean_sym is not None:
            if mean_sym >= 90:
                strengths.append(
                    f"双侧动作对称性良好（{int(round(mean_sym))}%）。"
                    if zh else f"Balanced left/right symmetry ({int(round(mean_sym))}%)."
                )
            elif mean_sym < 82:
                improvements.append(
                    f"双侧对称性 {int(round(mean_sym))}%：可适当放慢速度感受两侧均衡发力。"
                    if zh else f"Left/right symmetry measured {int(round(mean_sym))}% — focus on moving both sides evenly."
                )

        if incomplete_reps > 0:
            improvements.append(
                f"检测到 {incomplete_reps} 次未完成动作幅度，建议放慢节奏做到标准角度。"
                if zh else f"{incomplete_reps} incomplete attempt(s) did not reach the target angle threshold — slow down and finish each range."
            )

        if avg_rep_s is not None and avg_rep_s < 1.1:
            improvements.append(
                f"平均单次耗时 {avg_rep_s:.1f} 秒，节奏偏快，可增加控制感。"
                if zh else f"Average rep time was {avg_rep_s:.1f}s — slightly slower control may improve movement quality."
            )
        elif avg_rep_s is not None:
            strengths.append(
                f"平均节奏为 {avg_rep_s:.1f} 秒/次，控制稳健。"
                if zh else f"Steady movement tempo averaging {avg_rep_s:.1f}s per rep."
            )

        if not improvements and valid_reps > 0:
            improvements.append(
                "继续保持当前幅度与节奏控制，可循序渐进增加次数。"
                if zh else "Solid execution based on measured angles — maintain full range as volume increases."
            )
        if not strengths and duration_seconds > 0:
            strengths.append(
                "已完成本次训练记录。" if zh else "Session logged — complete 2+ full reps to unlock consistency metrics."
            )

        return {
            "strengths": strengths,
            "improvements": improvements,
        }

