"""Comprehensive test suite for FormFit AI (engine, coaching, persistence, webcam, UI)."""

import json
import math
import os
import shutil
import sys
import tempfile
import time
import unittest
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from core.rtmpose_processor import ensure_windows_msvc_runtime
ensure_windows_msvc_runtime()

from exercise_counters import ExerciseCounter
from core.rtmpose_processor import RTMPoseProcessor
from core.exercise_catalog import ExerciseCatalog
from core.coaching_engine import CoachingEngine
from core.profile_manager import ProfileManager
from core.workout_tracker import WorkoutTracker
from core.translations import Translations as T


def _make_keypoints_for_angle(left_idx, right_idx, angle_deg):
    """Build synthetic COCO-17 keypoints placing (left_idx, right_idx) joints at angle_deg."""
    kp = np.zeros((17, 2), dtype=np.float64)
    # Fill reasonable upright human defaults so posture heuristics stay valid
    defaults = {
        0: (320, 60), 1: (312, 52), 2: (328, 52), 3: (304, 58), 4: (336, 58),
        5: (280, 120), 6: (360, 120),
        7: (260, 190), 8: (380, 190),
        9: (250, 260), 10: (390, 260),
        11: (290, 240), 12: (350, 240),
        13: (285, 340), 14: (355, 340),
        15: (285, 440), 16: (355, 440),
    }
    for idx, pos in defaults.items():
        kp[idx] = pos

    rad = math.radians(angle_deg)
    for triplet in (left_idx, right_idx):
        a, b, c = triplet
        bx, by = defaults[b]
        kp[a] = [bx, by - 100.0]
        kp[b] = [bx, by]
        kp[c] = [bx + 100.0 * math.sin(rad), by - 100.0 * math.cos(rad)]
    return kp


class TestExerciseCounterAndEngine(unittest.TestCase):
    """Verify preserved Good-GYM counting engine across all exercises + new telemetry."""

    def test_all_builtin_exercises_count_accurately(self):
        ec = ExerciseCounter(smoothing_window=1)
        self.assertGreaterEqual(len(ec.exercise_configs), 11)

        for ex_code, cfg in ec.exercise_configs.items():
            ec.reset_counter()
            ec.last_count_time = 0
            ec.min_rep_time = 0.0  # remove wall-clock sleep in synthetic unit test

            up_a = cfg["up_angle"]
            down_a = cfg["down_angle"]
            direction = ec.get_angle_direction(cfg)
            left_kp = cfg["keypoints"]["left"]
            right_kp = cfg["keypoints"]["right"]

            if direction == "decreasing":
                start_a = min(178, down_a + 10)
                target_a = max(15, up_a - 10)
            else:
                start_a = min(178, up_a + 10)
                target_a = max(10, down_a - 10)

            for rep in range(1, 4):
                ec.count_exercise(_make_keypoints_for_angle(left_kp, right_kp, start_a), ex_code)
                ec.count_exercise(_make_keypoints_for_angle(left_kp, right_kp, target_a), ex_code)
                expected = rep * 2 if ex_code in ec.leg_exercises else rep
                self.assertEqual(
                    ec.counter,
                    expected,
                    msg=f"Exercise {ex_code} failed on rep {rep} (direction={direction})",
                )

    def test_incomplete_rep_and_consistency_score(self):
        ec = ExerciseCounter(smoothing_window=1)
        ec.min_rep_time = 0.0
        kp_idx = ec.exercise_configs["squat"]["keypoints"]

        # Initially consistency score must be None (never fabricated)
        self.assertIsNone(ec.get_form_consistency_score())

        # Incomplete squat attempt: stand (170) -> partial (125, midpoint=135) -> stand (170)
        ec.count_exercise(_make_keypoints_for_angle(kp_idx["left"], kp_idx["right"], 172), "squat")
        ec.count_exercise(_make_keypoints_for_angle(kp_idx["left"], kp_idx["right"], 125), "squat")
        ec.count_exercise(_make_keypoints_for_angle(kp_idx["left"], kp_idx["right"], 172), "squat")
        self.assertEqual(ec.counter, 0)
        self.assertEqual(ec.incomplete_reps, 1)

        # Complete 3 consistent squats
        for _ in range(3):
            ec.count_exercise(_make_keypoints_for_angle(kp_idx["left"], kp_idx["right"], 172), "squat")
            ec.count_exercise(_make_keypoints_for_angle(kp_idx["left"], kp_idx["right"], 95), "squat")
        self.assertEqual(ec.counter, 3)
        score = ec.get_form_consistency_score()
        self.assertIsNotNone(score)
        self.assertGreaterEqual(score, 80)


class TestRTMPoseAndCoaching(unittest.TestCase):
    """Verify RTMPose CPU inference, custom exercise dispatch, and coaching separation."""

    def test_rtmpose_cpu_inference_and_custom_fallback(self):
        ec = ExerciseCounter()
        ec.exercise_configs["custom_test"] = {
            "down_angle": 150,
            "up_angle": 70,
            "angle_direction": "decreasing",
            "keypoints": {"left": [5, 7, 9], "right": [6, 8, 10]},
            "is_leg_exercise": False,
        }
        rp = RTMPoseProcessor(ec, mode="lightweight", device="cpu")
        rp.exercise_configs["custom_test"] = {"angle_point": [6, 8, 10]}

        blank = np.zeros((360, 640, 3), dtype=np.uint8)
        _, angle, pt, kps = rp.process_frame(blank, "squat", count_enabled=True)
        self.assertIsNotNone(kps)

        # Test custom exercise angle calculation through RTMPoseProcessor
        synth = _make_keypoints_for_angle([5, 7, 9], [6, 8, 10], 160)
        ang, angle_pt = rp.get_exercise_angle(synth, "custom_test")
        self.assertIsNotNone(ang)
        self.assertIsNotNone(angle_pt)

    def test_coaching_observations_and_no_medical_claims(self):
        coach = CoachingEngine()
        kp = _make_keypoints_for_angle([11, 13, 15], [12, 14, 16], 100)
        # Simulate knees caving inward relative to wide ankles
        kp[13] = [310, 340]
        kp[14] = [330, 340]
        kp[15] = [250, 440]
        kp[16] = [390, 440]
        fb = coach.evaluate_frame(
            exercise_type="squat",
            keypoints=kp,
            counter_telemetry={
                "valid_reps": 0,
                "incomplete_reps": 0,
                "stage": "up",
                "smoothed_angle": 100.0,
                "left_angle": 100.0,
                "right_angle": 100.0,
                "rom_peaks": [],
            },
            exercise_config={"down_angle": 110, "up_angle": 160, "is_leg_exercise": False},
            session_state="active",
        )
        self.assertIn("observation", fb)
        self.assertIn("suggestion", fb)
        self.assertIn("collapse inward", fb["suggestion"].lower())
        combined = (fb["observation"] + " " + fb["suggestion"]).lower()
        for banned in ("diagnos", "injury", "torn", "fracture", "medical"):
            self.assertNotIn(banned, combined)


class TestPersistenceAndCatalog(unittest.TestCase):
    """Verify WorkoutTracker history compatibility, PR computation, and ProfileManager."""

    def test_existing_history_loads_and_sessions_persist(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            # Copy real project data into isolated temp dir
            src_data = os.path.join(PROJECT_ROOT, "data")
            for fn in ("workout_history.json", "workout_goals.json"):
                shutil.copy2(os.path.join(src_data, fn), os.path.join(tmpdir, fn))

            tracker = WorkoutTracker()
            tracker.data_dir = tmpdir
            tracker.data_file = os.path.join(tmpdir, "workout_history.json")
            tracker.workout_history = tracker.load_history()
            tracker.workout_goals = tracker.load_goals()

            self.assertGreaterEqual(len(tracker.workout_history["daily_records"]), 40)
            prs_before = tracker.get_personal_records()
            self.assertIn("squat", prs_before)
            self.assertGreater(prs_before["squat"]["best_day_reps"], 0)

            res = tracker.add_workout_session({
                "exercise_type": "squat",
                "reps": 25,
                "incomplete_reps": 1,
                "duration_seconds": 62,
                "avg_rep_seconds": 2.4,
                "form_consistency_score": 91,
                "estimated_calories": 8.8,
                "strengths": ["Completed 25 valid Squat repetitions."],
                "improvements": ["Solid execution."],
            })
            self.assertTrue(res["new_session_pr"])
            recent = tracker.get_recent_history_entries(limit=5)
            self.assertEqual(recent[0]["exercise_type"], "squat")
            self.assertEqual(recent[0]["reps"], 25)
            self.assertEqual(recent[0]["duration_seconds"], 62)

    def test_profile_and_catalog(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = ProfileManager(data_dir=tmpdir)
            pm.set_weight_from_display(165.0, "lbs")
            self.assertAlmostEqual(pm.get("body_weight_kg"), 74.8, delta=0.2)
            exercises = ExerciseCatalog.get_all_exercises("en")
            self.assertGreaterEqual(len(exercises), 11)
            kcal = ExerciseCatalog.estimate_calories("squat", reps=20, duration_seconds=50, weight_kg=70)
            self.assertGreater(kcal, 0.0)


class TestWebcamAndGUI(unittest.TestCase):
    """Verify real webcam capture, pose pipeline, and full PyQt5 5-page rendering."""

    def test_webcam_capture_and_rtmpose(self):
        import cv2
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            self.skipTest("No accessible webcam in test environment.")
        ret, frame = cap.read()
        cap.release()
        self.assertTrue(ret, "Webcam opened but failed to read frame.")
        self.assertGreater(frame.shape[0], 0)
        self.assertGreater(frame.shape[1], 0)

        ec = ExerciseCounter()
        rp = RTMPoseProcessor(ec, mode="lightweight", device="cpu")
        _, _, _, kps = rp.process_frame(frame, "squat", count_enabled=True)
        self.assertIsNotNone(kps)

    def test_gui_launch_navigation_and_rendering(self):
        from PyQt5.QtWidgets import QApplication
        from PyQt5.QtTest import QTest
        from app.main_window import WorkoutTrackerApp

        app = QApplication.instance() or QApplication(sys.argv)
        win = WorkoutTrackerApp()
        win.show()
        QTest.qWait(350)

        # Verify all 5 pages render cleanly without exceptions
        scratch_dir = r"C:\Users\HP\.gemini\antigravity\brain\8e543628-1eac-4f5a-93f1-3fa3db2b1661\scratch"
        os.makedirs(scratch_dir, exist_ok=True)

        for page_key in ("dashboard", "library", "history", "settings", "training"):
            win.navigate_to(page_key)
            QTest.qWait(2600 if page_key == "training" else 250)
            app.processEvents()
            self.assertEqual(win.current_page, page_key)
            pix = win.grab()
            self.assertFalse(pix.isNull())
            pix.save(os.path.join(scratch_dir, f"ui_{page_key}.png"))

        # Test multiple exercise selections & counter lifecycle
        for ex_code in ("squat", "pushup", "bicep_curl", "overhead_press", "leg_raise"):
            win.change_exercise(ex_code)
            self.assertEqual(win.exercise_type, ex_code)

        # Test start/pause/reset session
        win.start_session()
        self.assertEqual(win.session_state, "active")
        win.toggle_pause_session()
        self.assertEqual(win.session_state, "paused")
        win.reset_counter()
        self.assertEqual(win.current_count, 0)

        # Test language toggle EN <-> ZH and back to EN
        win.change_language("zh")
        self.assertEqual(T.get_language(), "zh")
        win.change_language("en")
        self.assertEqual(T.get_language(), "en")

        win.close()
        app.processEvents()


class TestLocalhostWebRuntime(unittest.TestCase):
    """Verify web_app.FormFitWebRuntime engine integration without probing sockets."""

    def test_web_runtime_session_and_frame_processing(self):
        import cv2
        from web_app import FormFitWebRuntime

        rt = FormFitWebRuntime()
        dash = rt.get_dashboard_data()
        self.assertIn("today", dash)
        self.assertGreaterEqual(len(dash["exercises"]), 11)

        hist = rt.get_history_data("latest")
        self.assertGreater(hist["lifetime"]["total_reps"], 0)
        self.assertIn("squat", hist["personal_records"])

        st = rt.start_session()
        self.assertEqual(st["session_state"], "active")
        rt.adjust_counter(3)
        st = rt.toggle_pause_session()
        self.assertEqual(st["session_state"], "paused")

        blank = np.zeros((360, 640, 3), dtype=np.uint8)
        ok, jpg = cv2.imencode(".jpg", blank)
        self.assertTrue(ok)
        out_jpg = rt.process_uploaded_frame(jpg.tobytes())
        self.assertIsNotNone(out_jpg)

        summary = rt.build_stop_summary()
        self.assertEqual(summary["reps"], 3)
        rt.reset_session()
        rt.voice_coach.shutdown()

    def test_http_handler_routes(self):
        import threading
        import urllib.request
        from http.server import ThreadingHTTPServer
        from web_app import FormFitWebRuntime, make_handler

        rt = FormFitWebRuntime()
        srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(rt))
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            for path in ("/", "/styles.css", "/app.js", "/assets/Logo.png"):
                with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as resp:
                    self.assertEqual(resp.status, 200)
                    self.assertGreater(len(resp.read()), 0)

            for path in ("/api/dashboard", "/api/exercises", "/api/history", "/api/profile", "/api/state"):
                with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as resp:
                    self.assertEqual(resp.status, 200)
                    payload = json.loads(resp.read().decode("utf-8"))
                    self.assertIsInstance(payload, dict)

            for path, body in (
                ("/api/session/start", {}),
                ("/api/session/adjust", {"delta": 2}),
                ("/api/session/pause", {}),
                ("/api/session/stop", {}),
                ("/api/session/reset", {}),
            ):
                req = urllib.request.Request(
                    f"http://127.0.0.1:{port}{path}",
                    data=json.dumps(body).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=5) as resp:
                    self.assertEqual(resp.status, 200)
                    payload = json.loads(resp.read().decode("utf-8"))
                    self.assertIsInstance(payload, dict)
        finally:
            srv.shutdown()
            srv.server_close()
            rt.voice_coach.shutdown()


if __name__ == "__main__":
    unittest.main(verbosity=2)

