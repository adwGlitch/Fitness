"""FormFit AI Localhost Web Server — powered by the preserved RTMPose & ExerciseCounter engine."""

import argparse
import base64
import datetime
import json
import mimetypes
import os
import sys
import tempfile
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import cv2
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.rtmpose_processor import ensure_windows_msvc_runtime
ensure_windows_msvc_runtime()

from core.coaching_engine import CoachingEngine
from core.exercise_catalog import ExerciseCatalog
from core.pose_renderer import draw_angle_lines, draw_skeleton_on_frame
from core.profile_manager import ProfileManager
from core.rtmpose_processor import RTMPoseProcessor
from core.translations import Translations as T
from core.voice_coach import VoiceCoach
from core.workout_tracker import WorkoutTracker
from exercise_counters import ExerciseCounter


def _open_camera_capture(camera_id):
    """Mirror VideoThread's Windows multi-backend camera selection for consistent hardware support."""
    if os.name == "nt":
        modes = [
            ("MSMF", cv2.CAP_MSMF, "MJPG", 800, 600),
            ("DEFAULT", 0, "MJPG", 800, 600),
            ("MSMF", cv2.CAP_MSMF, "MJPG", 640, 480),
            ("DEFAULT", 0, "MJPG", 640, 480),
            ("DSHOW", cv2.CAP_DSHOW, "MJPG", 640, 480),
        ]
    else:
        modes = [("DEFAULT", 0, "MJPG", 800, 640), ("DEFAULT", 0, "MJPG", 640, 480)]

    for _, backend, fourcc, req_w, req_h in modes:
        cap = cv2.VideoCapture(camera_id, backend) if backend else cv2.VideoCapture(camera_id)
        if not cap.isOpened():
            cap.release()
            continue
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*fourcc))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, req_w)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, req_h)
        cap.set(cv2.CAP_PROP_FPS, 30)
        aw = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        ah = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        if aw > 0 and ah > 0:
            return cap
        cap.release()

    fallback = cv2.VideoCapture(camera_id)
    if fallback.isOpened():
        return fallback
    fallback.release()
    return None


class FormFitWebRuntime:
    """Thread-safe backend runtime bridging FormFit AI's CV engine to localhost HTTP/MJPEG."""

    def __init__(self):
        self.lock = threading.RLock()
        self.profile_manager = ProfileManager()
        T.set_language(self.profile_manager.get("language", "en"))

        self.gpu_available = self._detect_cuda()
        self.device = "cuda" if (self.gpu_available and self.profile_manager.get("device") == "cuda") else "cpu"
        self.model_mode = self.profile_manager.get("model_mode", "balanced")
        if self.model_mode not in ("lightweight", "balanced", "performance"):
            self.model_mode = "balanced"

        self.exercise_counter = ExerciseCounter()
        self.pose_processor = RTMPoseProcessor(
            exercise_counter=self.exercise_counter,
            mode=self.model_mode,
            backend="onnxruntime",
            device=self.device,
        )
        self.coaching_engine = CoachingEngine()
        self.voice_coach = VoiceCoach(enabled=bool(self.profile_manager.get("voice_guidance", True)))
        self.workout_tracker = WorkoutTracker()

        self.exercise_type = "squat"
        self.camera_id = int(self.profile_manager.get("camera_id", 0) or 0)
        self.mirror_mode = bool(self.profile_manager.get("mirror_mode", True))
        self.show_skeleton = bool(self.profile_manager.get("show_skeleton", True))
        self.rotation_mode = bool(self.profile_manager.get("rotation_mode", False))
        self.sound_effects = bool(self.profile_manager.get("sound_effects", True))
        self.pose_processor.set_skeleton_visibility(self.show_skeleton)

        # Session state
        self.session_state = "ready"  # "ready" | "active" | "paused"
        self._accumulated_sec = 0.0
        self._active_since = None
        self._last_rep_seen = 0

        # Telemetry snapshot
        self.current_angle = None
        self.last_feedback = {
            "status_label": "Ready",
            "observation": "Waiting for pose alignment inside camera frame.",
            "suggestion": "Start camera and press Start Training when ready.",
            "quality": "neutral",
            "voice_cue": None,
        }
        self.cam_fps = 0.0
        self.ai_fps = 0.0
        self.last_rep_event_id = 0

        # Capture worker state
        self.source_mode = "idle"  # "idle" | "camera" | "video" | "browser"
        self.camera_running = False
        self.camera_error = None
        self.video_file_path = None
        self._capture_thread = None
        self._stop_capture = threading.Event()
        self._latest_jpeg = None
        self._frame_cond = threading.Condition()

    @staticmethod
    def _detect_cuda():
        try:
            import onnxruntime as ort
            if "CUDAExecutionProvider" not in ort.get_available_providers():
                return False
            det_model = os.path.join(PROJECT_ROOT, "models", "yolox_nano_8xb8-300e_humanart-40f6f0d0.onnx")
            if not os.path.exists(det_model):
                return False
            opts = ort.SessionOptions()
            opts.log_severity_level = 4
            sess = ort.InferenceSession(det_model, opts, providers=["CUDAExecutionProvider"])
            ok = "CUDAExecutionProvider" in sess.get_providers()
            del sess
            return ok
        except Exception:
            return False

    def get_elapsed_seconds(self):
        with self.lock:
            total = self._accumulated_sec
            if self.session_state == "active" and self._active_since is not None:
                total += max(0.0, time.monotonic() - self._active_since)
            return int(total)

    def _process_bgr_frame(self, frame):
        """Run RTMPose + ExerciseCounter + CoachingEngine + overlays on one BGR frame."""
        if self.rotation_mode:
            frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
        if self.mirror_mode:
            frame = cv2.flip(frame, 1)

        h, w = frame.shape[:2]
        inf_w = 640
        inf_h = max(1, int(inf_w * h / max(w, 1))) if w >= h else 640
        if h > w:
            inf_h = 640
            inf_w = max(1, int(inf_h * w / max(h, 1)))
        inf_frame = cv2.resize(frame, (inf_w, inf_h))

        t0 = time.perf_counter()
        with self.lock:
            ex_type = self.exercise_type
            count_enabled = self.session_state == "active"
            show_skel = self.show_skeleton
            _, current_angle, angle_point, keypoints = self.pose_processor.process_frame(
                inf_frame, ex_type, count_enabled=count_enabled
            )
            infer_ms = max(0.001, (time.perf_counter() - t0) * 1000.0)
            self.ai_fps = round(1000.0 / infer_ms, 1)
            self.current_angle = current_angle

            telemetry = self.exercise_counter.get_telemetry()
            if not count_enabled:
                telemetry["smoothed_angle"] = current_angle

            if count_enabled and self.exercise_counter.counter > self._last_rep_seen:
                self._last_rep_seen = self.exercise_counter.counter
                self.last_rep_event_id += 1

            ex_cfg = self.exercise_counter.exercise_configs.get(ex_type)
            daily_goal = int(self.workout_tracker.get_goals().get("daily", {}).get(ex_type, 0) or 0)
            today_prior = int(self.workout_tracker.get_today_stats().get(ex_type, 0) or 0)
            fb = self.coaching_engine.evaluate_frame(
                exercise_type=ex_type,
                keypoints=keypoints,
                counter_telemetry=telemetry,
                exercise_config=ex_cfg,
                session_state=self.session_state,
                daily_goal=daily_goal,
                today_prior_reps=today_prior,
                language=T.get_language(),
            )
            self.last_feedback = fb
            if count_enabled and fb.get("voice_cue"):
                self.voice_coach.speak(fb["voice_cue"])

        display_frame = frame.copy()
        sx = w / max(inf_w, 1)
        sy = h / max(inf_h, 1)
        if keypoints is not None and show_skel:
            scaled_kp = keypoints.copy()
            scaled_kp[:, 0] *= sx
            scaled_kp[:, 1] *= sy
            display_frame = draw_skeleton_on_frame(display_frame, scaled_kp)

        if angle_point is not None and len(angle_point) == 3:
            scaled_ap = [
                [int(angle_point[0][0] * sx), int(angle_point[0][1] * sy)],
                [int(angle_point[1][0] * sx), int(angle_point[1][1] * sy)],
                [int(angle_point[2][0] * sx), int(angle_point[2][1] * sy)],
            ]
            display_frame = draw_angle_lines(display_frame, scaled_ap, current_angle)

        ok, enc = cv2.imencode(".jpg", display_frame, [int(cv2.IMWRITE_JPEG_QUALITY), 82])
        return enc.tobytes() if ok else None

    def start_camera(self, camera_id=None):
        self.stop_capture_source()
        with self.lock:
            if camera_id is not None:
                self.camera_id = int(camera_id)
            self.source_mode = "camera"
            self.camera_error = None
            self.camera_running = True
            self._stop_capture.clear()
        self._capture_thread = threading.Thread(target=self._capture_loop, args=(True, None), daemon=True)
        self._capture_thread.start()
        return {"ok": True, "camera_id": self.camera_id}

    def start_video_file(self, file_path):
        if not os.path.exists(file_path):
            return {"ok": False, "error": f"Video file not found: {file_path}"}
        self.stop_capture_source()
        with self.lock:
            self.source_mode = "video"
            self.video_file_path = file_path
            self.camera_error = None
            self.camera_running = True
            self._stop_capture.clear()
        self._capture_thread = threading.Thread(target=self._capture_loop, args=(False, file_path), daemon=True)
        self._capture_thread.start()
        return {"ok": True, "video_file": os.path.basename(file_path)}

    def stop_capture_source(self):
        self._stop_capture.set()
        if self._capture_thread and self._capture_thread.is_alive():
            self._capture_thread.join(timeout=2.5)
        with self.lock:
            self.camera_running = False
            if self.source_mode in ("camera", "video"):
                self.source_mode = "idle"
            self._latest_jpeg = None

    def _capture_loop(self, is_camera, video_path):
        cap = _open_camera_capture(self.camera_id) if is_camera else cv2.VideoCapture(video_path)
        if cap is None or not cap.isOpened():
            msg = (
                f"Unable to open camera {self.camera_id}. Check camera permissions, close other apps using it, or use Browser Camera / Upload Video."
                if is_camera
                else f"Cannot open video file: {video_path}"
            )
            with self.lock:
                self.camera_error = msg
                self.camera_running = False
            return

        fps_src = cap.get(cv2.CAP_PROP_FPS) or 30.0
        target_sleep = 1.0 / min(30.0, max(10.0, fps_src)) if not is_camera else 0.0
        frame_cnt = 0
        t_start = time.perf_counter()
        err_streak = 0

        try:
            while not self._stop_capture.is_set():
                ret, frame = cap.read()
                if not ret:
                    if not is_camera:
                        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        continue
                    err_streak += 1
                    if err_streak >= 30:
                        with self.lock:
                            self.camera_error = f"Lost stream from camera {self.camera_id}."
                        break
                    time.sleep(0.05)
                    continue

                err_streak = 0
                frame_cnt += 1
                elapsed = time.perf_counter() - t_start
                if elapsed >= 1.0:
                    with self.lock:
                        self.cam_fps = round(frame_cnt / elapsed, 1)
                    frame_cnt = 0
                    t_start = time.perf_counter()

                jpeg = self._process_bgr_frame(frame)
                if jpeg is not None:
                    with self._frame_cond:
                        self._latest_jpeg = jpeg
                        self._frame_cond.notify_all()

                if target_sleep > 0:
                    time.sleep(target_sleep)
        finally:
            cap.release()
            with self.lock:
                self.camera_running = False

    def process_uploaded_frame(self, raw_bytes):
        arr = np.frombuffer(raw_bytes, dtype=np.uint8)
        frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if frame is None:
            return None
        with self.lock:
            self.source_mode = "browser"
            self.camera_error = None
        return self._process_bgr_frame(frame)

    def get_live_state(self):
        with self.lock:
            tel = self.exercise_counter.get_telemetry()
            return {
                "session_state": self.session_state,
                "elapsed_seconds": self.get_elapsed_seconds(),
                "exercise_type": self.exercise_type,
                "reps": tel["valid_reps"],
                "incomplete_reps": tel["incomplete_reps"],
                "stage": tel["stage"],
                "angle": round(self.current_angle, 1) if self.current_angle is not None else None,
                "avg_rep_seconds": tel["avg_rep_seconds"],
                "form_consistency_score": tel["form_consistency_score"],
                "coaching": self.last_feedback,
                "cam_fps": self.cam_fps,
                "ai_fps": self.ai_fps,
                "rep_event_id": self.last_rep_event_id,
                "camera_running": self.camera_running,
                "source_mode": self.source_mode,
                "camera_error": self.camera_error,
                "camera_id": self.camera_id,
                "model_mode": self.model_mode,
                "device": self.device,
                "gpu_available": self.gpu_available,
                "mirror_mode": self.mirror_mode,
                "show_skeleton": self.show_skeleton,
                "rotation_mode": self.rotation_mode,
                "voice_guidance": self.voice_coach.enabled,
                "sound_effects": self.sound_effects,
            }

    def start_session(self):
        with self.lock:
            self.exercise_counter.reset_counter()
            self.coaching_engine.reset()
            self._accumulated_sec = 0.0
            self._active_since = time.monotonic()
            self._last_rep_seen = 0
            self.session_state = "active"
            ex = ExerciseCatalog.get_exercise(self.exercise_type, T.get_language())
            ex_name = ex["name"] if ex else self.exercise_type
        self.voice_coach.speak(f"Starting {ex_name}", force=True)
        return self.get_live_state()

    def toggle_pause_session(self):
        with self.lock:
            if self.session_state == "active":
                if self._active_since is not None:
                    self._accumulated_sec += max(0.0, time.monotonic() - self._active_since)
                self._active_since = None
                self.session_state = "paused"
            elif self.session_state == "paused":
                self._active_since = time.monotonic()
                self.session_state = "active"
        return self.get_live_state()

    def reset_session(self):
        with self.lock:
            self.exercise_counter.reset_counter()
            self.coaching_engine.reset()
            self._accumulated_sec = 0.0
            self._active_since = time.monotonic() if self.session_state == "active" else None
            self._last_rep_seen = 0
        return self.get_live_state()

    def adjust_counter(self, delta):
        with self.lock:
            new_val = max(0, int(self.exercise_counter.counter) + int(delta))
            self.exercise_counter.counter = new_val
            self._last_rep_seen = new_val
        return self.get_live_state()

    def build_stop_summary(self):
        with self.lock:
            dur_s = self.get_elapsed_seconds()
            self._accumulated_sec = 0.0
            self._active_since = None
            self.session_state = "ready"

            tel = self.exercise_counter.get_telemetry()
            reps = int(tel["valid_reps"] or 0)
            lang = T.get_language()
            ex = ExerciseCatalog.get_exercise(self.exercise_type, lang)
            ex_name = ex["name"] if ex else self.exercise_type
            weight_kg = float(self.profile_manager.get("body_weight_kg", 70.0) or 70.0)
            kcal = ExerciseCatalog.estimate_calories(
                self.exercise_type, reps=reps, duration_seconds=dur_s, weight_kg=weight_kg
            )
            insights = self.coaching_engine.summarize_session(ex_name, tel, dur_s, language=lang)
            prs = self.workout_tracker.get_personal_records().get(self.exercise_type, {})
            today_prior = int(self.workout_tracker.get_today_stats().get(self.exercise_type, 0) or 0)

            summary = {
                "exercise_type": self.exercise_type,
                "exercise_name": ex_name,
                "reps": reps,
                "incomplete_reps": tel.get("incomplete_reps", 0),
                "duration_seconds": dur_s,
                "avg_rep_seconds": tel.get("avg_rep_seconds"),
                "form_consistency_score": tel.get("form_consistency_score"),
                "estimated_calories": kcal,
                "strengths": insights["strengths"],
                "improvements": insights["improvements"],
                "is_new_session_pr": reps > 0 and reps > int(prs.get("best_session_reps", 0) or 0),
                "is_new_daily_pr": reps > 0 and (today_prior + reps) > int(prs.get("best_day_reps", 0) or 0),
            }
        self.voice_coach.speak("Your set is complete.", force=True)
        return summary

    def save_session_record(self, payload=None):
        with self.lock:
            if payload and payload.get("reps") is not None:
                summary = payload
            else:
                summary = self.build_stop_summary()
            res = self.workout_tracker.add_workout_session(summary)
            self.exercise_counter.reset_counter()
            self.coaching_engine.reset()
            self._accumulated_sec = 0.0
            self._active_since = None
            self._last_rep_seen = 0
            self.session_state = "ready"
        return res

    def update_settings(self, data):
        with self.lock:
            if "exercise_type" in data and data["exercise_type"] in self.exercise_counter.exercise_configs:
                if data["exercise_type"] != self.exercise_type:
                    self.exercise_type = data["exercise_type"]
                    self.exercise_counter.reset_counter()
                    self.coaching_engine.reset()
                    self._last_rep_seen = 0
            if "mirror_mode" in data:
                self.mirror_mode = bool(data["mirror_mode"])
            if "show_skeleton" in data:
                self.show_skeleton = bool(data["show_skeleton"])
                self.pose_processor.set_skeleton_visibility(self.show_skeleton)
            if "rotation_mode" in data:
                self.rotation_mode = bool(data["rotation_mode"])
            if "voice_guidance" in data:
                self.voice_coach.set_enabled(bool(data["voice_guidance"]))
            if "sound_effects" in data:
                self.sound_effects = bool(data["sound_effects"])
            if "model_mode" in data and data["model_mode"] in ("lightweight", "balanced", "performance"):
                if data["model_mode"] != self.model_mode:
                    self.model_mode = data["model_mode"]
                    self.pose_processor.update_model(self.model_mode)
            if "device" in data and data["device"] in ("cpu", "cuda"):
                target_dev = "cuda" if (data["device"] == "cuda" and self.gpu_available) else "cpu"
                if target_dev != self.device:
                    self.device = target_dev
                    self.pose_processor.update_device(self.device)
            if "camera_id" in data:
                new_cam = int(data["camera_id"])
                if new_cam != self.camera_id:
                    self.camera_id = new_cam
                    if self.camera_running and self.source_mode == "camera":
                        self.start_camera(new_cam)
        return self.get_live_state()

    def get_dashboard_data(self):
        with self.lock:
            lang = T.get_language()
            weight_kg = float(self.profile_manager.get("body_weight_kg", 70.0) or 70.0)
            today_sum = self.workout_tracker.get_today_summary(weight_kg=weight_kg)
            weekly = self.workout_tracker.get_weekly_stats()
            goals = self.workout_tracker.get_goals()
            series = self.workout_tracker.get_daily_series(days=7, weight_kg=weight_kg)
            recent = self.workout_tracker.get_recent_history_entries(limit=8, weight_kg=weight_kg)
            exercises = ExerciseCatalog.get_all_exercises(language=lang)
            return {
                "profile": self.profile_manager.profile,
                "language": lang,
                "today": today_sum,
                "weekly": weekly,
                "goals": goals,
                "series_7d": series,
                "recent_history": recent,
                "exercises": exercises,
            }

    def get_history_data(self, range_mode="latest", exercise_filter=""):
        with self.lock:
            lang = T.get_language()
            weight_kg = float(self.profile_manager.get("body_weight_kg", 70.0) or 70.0)
            life = self.workout_tracker.get_total_lifetime_stats()
            if range_mode == "latest":
                trend = self.workout_tracker.get_latest_active_series(limit=14, weight_kg=weight_kg)
            else:
                days = int(range_mode) if str(range_mode).isdigit() else 14
                trend = self.workout_tracker.get_daily_series(days=days, weight_kg=weight_kg)

            entries = self.workout_tracker.get_recent_history_entries(limit=150, weight_kg=weight_kg)
            if exercise_filter:
                entries = [e for e in entries if e["exercise_type"] == exercise_filter]

            prs = self.workout_tracker.get_personal_records()
            ex_totals = self.workout_tracker.get_exercise_totals()
            weekly = self.workout_tracker.get_weekly_stats()
            monthly = self.workout_tracker.get_monthly_stats()
            exercises = ExerciseCatalog.get_all_exercises(language=lang)
            return {
                "lifetime": life,
                "trend": trend,
                "entries": entries,
                "personal_records": prs,
                "exercise_totals": ex_totals,
                "weekly": weekly,
                "monthly": monthly,
                "goals": self.workout_tracker.get_goals(),
                "exercises": exercises,
            }


def make_handler(runtime: FormFitWebRuntime):
    web_dir = os.path.join(PROJECT_ROOT, "web")
    assets_dir = os.path.join(PROJECT_ROOT, "assets")

    class FormFitHTTPHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, format, *args):
            # Keep console output concise (suppress per-poll logs)
            if args and str(args[1]).startswith("5"):
                super().log_message(format, *args)

        def _send_json(self, obj, status=HTTPStatus.OK):
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _send_file(self, path):
            if not os.path.exists(path) or not os.path.isfile(path):
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            mime, _ = mimetypes.guess_type(path)
            with open(path, "rb") as f:
                data = f.read()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", f"{mime or 'application/octet-stream'}; charset=utf-8" if (mime or "").startswith("text/") or mime == "application/javascript" else (mime or "application/octet-stream"))
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _read_json_body(self):
            length = int(self.headers.get("Content-Length", 0) or 0)
            if length <= 0:
                return {}
            raw = self.rfile.read(length)
            return json.loads(raw.decode("utf-8"))

        def do_GET(self):
            parsed = urlparse(self.path)
            path = parsed.path

            if path == "/" or path == "/index.html":
                return self._send_file(os.path.join(web_dir, "index.html"))
            if path in ("/styles.css", "/app.js"):
                return self._send_file(os.path.join(web_dir, path.lstrip("/")))
            if path.startswith("/assets/"):
                safe_name = os.path.basename(path)
                return self._send_file(os.path.join(assets_dir, safe_name))

            if path == "/video_feed":
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                try:
                    last_sent = None
                    while True:
                        with runtime._frame_cond:
                            if runtime._latest_jpeg is None or runtime._latest_jpeg is last_sent:
                                runtime._frame_cond.wait(timeout=0.5)
                            jpeg = runtime._latest_jpeg
                        if not runtime.camera_running and jpeg is None:
                            break
                        if jpeg is not None and jpeg is not last_sent:
                            part = (
                                b"--frame\r\n"
                                b"Content-Type: image/jpeg\r\n"
                                + f"Content-Length: {len(jpeg)}\r\n\r\n".encode("ascii")
                                + jpeg
                                + b"\r\n"
                            )
                            self.wfile.write(part)
                            self.wfile.flush()
                            last_sent = jpeg
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                    pass
                return

            if path == "/api/state":
                return self._send_json(runtime.get_live_state())
            if path == "/api/dashboard":
                return self._send_json(runtime.get_dashboard_data())
            if path == "/api/exercises":
                lang = T.get_language()
                return self._send_json({"exercises": ExerciseCatalog.get_all_exercises(language=lang)})
            if path == "/api/history":
                qs = parse_qs(parsed.query)
                range_mode = qs.get("range", ["latest"])[0]
                ex_filter = qs.get("exercise", [""])[0]
                return self._send_json(runtime.get_history_data(range_mode, ex_filter))
            if path == "/api/profile":
                return self._send_json({
                    "profile": runtime.profile_manager.profile,
                    "goals": runtime.workout_tracker.get_goals(),
                    "gpu_available": runtime.gpu_available,
                    "exercises": ExerciseCatalog.get_all_exercises(language=T.get_language()),
                })

            self.send_error(HTTPStatus.NOT_FOUND)

        def do_POST(self):
            parsed = urlparse(self.path)
            path = parsed.path

            try:
                if path == "/api/process_frame":
                    data = self._read_json_body()
                    img_b64 = data.get("image", "")
                    if "," in img_b64:
                        img_b64 = img_b64.split(",", 1)[1]
                    raw_bytes = base64.b64decode(img_b64)
                    annotated = runtime.process_uploaded_frame(raw_bytes)
                    out_b64 = base64.b64encode(annotated).decode("ascii") if annotated else None
                    return self._send_json({
                        "image": f"data:image/jpeg;base64,{out_b64}" if out_b64 else None,
                        "state": runtime.get_live_state(),
                    })

                if path == "/api/camera/upload_video":
                    length = int(self.headers.get("Content-Length", 0) or 0)
                    raw = self.rfile.read(length)
                    ext = os.path.splitext(self.headers.get("X-Filename", "upload.mp4"))[1] or ".mp4"
                    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
                    tmp.write(raw)
                    tmp.close()
                    return self._send_json(runtime.start_video_file(tmp.name))

                body = self._read_json_body()

                if path == "/api/camera/start":
                    return self._send_json(runtime.start_camera(body.get("camera_id")))
                if path == "/api/camera/stop":
                    runtime.stop_capture_source()
                    return self._send_json(runtime.get_live_state())
                if path == "/api/camera/settings":
                    return self._send_json(runtime.update_settings(body))
                if path == "/api/session/start":
                    return self._send_json(runtime.start_session())
                if path == "/api/session/pause":
                    return self._send_json(runtime.toggle_pause_session())
                if path == "/api/session/stop":
                    return self._send_json(runtime.build_stop_summary())
                if path == "/api/session/save":
                    res = runtime.save_session_record(body if body else None)
                    return self._send_json({"ok": True, "result": res, "state": runtime.get_live_state()})
                if path == "/api/session/reset":
                    return self._send_json(runtime.reset_session())
                if path == "/api/session/adjust":
                    return self._send_json(runtime.adjust_counter(body.get("delta", 0)))
                if path == "/api/exercises/custom":
                    code = body.get("code", "")
                    name_en = body.get("name_en", "").strip()
                    name_zh = body.get("name_zh", "").strip() or name_en
                    down_a = int(body.get("down_angle", 155))
                    up_a = int(body.get("up_angle", 60))
                    left_kp = body.get("left_keypoints", [5, 7, 9])
                    right_kp = body.get("right_keypoints", [6, 8, 10])
                    cfg = {
                        "name_en": name_en,
                        "name_zh": name_zh,
                        "down_angle": down_a,
                        "up_angle": up_a,
                        "angle_direction": "decreasing" if up_a < down_a else "increasing",
                        "keypoints": {"left": left_kp, "right": right_kp},
                        "is_leg_exercise": bool(body.get("is_leg_exercise", False)),
                        "angle_point": right_kp,
                    }
                    saved_code = ExerciseCatalog.save_custom_exercise(code, cfg)
                    with runtime.lock:
                        runtime.exercise_counter.reload_configs()
                        runtime.pose_processor.reload_exercise_configs()
                    return self._send_json({
                        "ok": True,
                        "code": saved_code,
                        "exercises": ExerciseCatalog.get_all_exercises(T.get_language()),
                    })
                if path == "/api/profile":
                    prof = body.get("profile", {})
                    if "language" in prof:
                        T.set_language(prof["language"])
                    runtime.profile_manager.update(prof)
                    runtime.update_settings(prof)
                    if "daily_goals" in body:
                        for ex_k, val in body["daily_goals"].items():
                            runtime.workout_tracker.workout_goals.setdefault("daily", {})[ex_k] = int(val or 0)
                    if "weekly_days" in body:
                        runtime.workout_tracker.workout_goals.setdefault("weekly", {})["total_workouts"] = int(body["weekly_days"] or 5)
                    runtime.workout_tracker.save_goals()
                    return self._send_json({
                        "ok": True,
                        "profile": runtime.profile_manager.profile,
                        "goals": runtime.workout_tracker.get_goals(),
                        "language": T.get_language(),
                    })
                if path == "/api/voice/test":
                    runtime.voice_coach.set_enabled(True)
                    runtime.voice_coach.speak("FormFit AI voice coaching is active.", force=True)
                    return self._send_json({"ok": True})

                self.send_error(HTTPStatus.NOT_FOUND)
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, status=HTTPStatus.BAD_REQUEST)

    return FormFitHTTPHandler


def main():
    parser = argparse.ArgumentParser(description="FormFit AI Localhost Web Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    runtime = FormFitWebRuntime()
    server = ThreadingHTTPServer((args.host, args.port), make_handler(runtime))
    print(f"FormFit AI localhost server running at http://{args.host}:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        runtime.stop_capture_source()
        runtime.voice_coach.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()

