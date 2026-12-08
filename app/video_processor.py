"""Video processing module — manages frame display, pose overlay, and live telemetry updates."""

import cv2
import os
import time
from PyQt5.QtWidgets import QFileDialog
from PyQt5.QtCore import QTimer

from core.exercise_catalog import ExerciseCatalog
from core.translations import Translations as T


class VideoProcessor:
    """Handles incoming video frames, RTMPose inference throttling, skeleton drawing, and coaching."""

    def __init__(self, main_window):
        self.main_window = main_window
        self.pose_interval_seconds = 1 / 20
        self.metric_interval_seconds = 0.25
        self._last_pose_time = 0
        self._last_metric_time = 0
        self._cached_pose = None

    def reset_pose_cache(self):
        self._last_pose_time = 0
        self._last_metric_time = 0
        self._cached_pose = None

    def _get_pose_result(self, inference_frame):
        frame_shape = inference_frame.shape[:2]
        now = time.perf_counter()
        should_infer = (
            self._cached_pose is None
            or self._cached_pose["shape"] != frame_shape
            or now - self._last_pose_time >= self.pose_interval_seconds
        )

        did_infer = False
        if should_infer:
            count_enabled = getattr(self.main_window, "session_state", "ready") == "active"
            inference_start = time.perf_counter()
            _, current_angle, angle_point, keypoints = self.main_window.pose_processor.process_frame(
                inference_frame,
                self.main_window.exercise_type,
                count_enabled=count_enabled,
            )
            inference_ms = (time.perf_counter() - inference_start) * 1000
            if hasattr(self.main_window, "live_training_page"):
                self.main_window.live_training_page.update_inference(inference_ms)
            if hasattr(self.main_window, "status_rail") and self.main_window.status_rail:
                self.main_window.status_rail.update_inference(inference_ms)

            self._cached_pose = {
                "current_angle": current_angle,
                "angle_point": angle_point,
                "keypoints": keypoints,
                "shape": frame_shape,
            }
            self._last_pose_time = now
            did_infer = True

        return self._cached_pose, did_infer

    def update_image(self, frame, inference_frame=None, fps=0):
        """Update display image, run pose detection, and update coaching UI."""
        try:
            if inference_frame is not None and not hasattr(inference_frame, "shape"):
                fps = inference_frame
                inference_frame = None

            if getattr(self.main_window, "suspend_video_processing", False):
                return

            now = time.perf_counter()
            self.main_window.current_fps = fps
            if now - self._last_metric_time >= self.metric_interval_seconds:
                if hasattr(self.main_window, "live_training_page"):
                    self.main_window.live_training_page.update_fps(fps)
                if hasattr(self.main_window, "status_rail") and self.main_window.status_rail:
                    self.main_window.status_rail.update_fps(fps)
                self._last_metric_time = now

            if inference_frame is None:
                inference_frame = frame

            pose_result, pose_updated = self._get_pose_result(inference_frame)
            current_angle = pose_result["current_angle"]
            angle_point = pose_result["angle_point"]
            keypoints = pose_result["keypoints"]
            pose_height, pose_width = pose_result["shape"]

            display_frame = frame.copy()
            scale_x = display_frame.shape[1] / max(pose_width, 1)
            scale_y = display_frame.shape[0] / max(pose_height, 1)

            if keypoints is not None and self.main_window.pose_processor.show_skeleton:
                scaled_keypoints = keypoints.copy()
                scaled_keypoints[:, 0] *= scale_x
                scaled_keypoints[:, 1] *= scale_y
                display_frame = self.draw_skeleton_on_frame(display_frame, scaled_keypoints)

            if angle_point is not None and len(angle_point) == 3:
                scaled_angle_point = [
                    [int(angle_point[0][0] * scale_x), int(angle_point[0][1] * scale_y)],
                    [int(angle_point[1][0] * scale_x), int(angle_point[1][1] * scale_y)],
                    [int(angle_point[2][0] * scale_x), int(angle_point[2][1] * scale_y)],
                ]
            else:
                scaled_angle_point = None

            if self.main_window.mirror_mode and not getattr(self.main_window.video_thread, "mirror", False):
                display_frame = cv2.flip(display_frame, 1)
                if scaled_angle_point is not None:
                    fw = display_frame.shape[1]
                    scaled_angle_point = [
                        [int(fw - scaled_angle_point[0][0]), scaled_angle_point[0][1]],
                        [int(fw - scaled_angle_point[1][0]), scaled_angle_point[1][1]],
                        [int(fw - scaled_angle_point[2][0]), scaled_angle_point[2][1]],
                    ]

            if scaled_angle_point is not None:
                display_frame = self.draw_angle_lines(display_frame, scaled_angle_point, current_angle)

            display_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            self.main_window.video_display.update_image(display_frame)

            if pose_updated:
                self.update_ui_components(current_angle, keypoints)

        except Exception as e:
            print(f"Error updating image: {e}")

    def draw_skeleton_on_frame(self, frame, keypoints):
        """Draw crisp FormFit AI COCO-17 pose skeleton overlay."""
        try:
            connections = [
                [0, 1], [0, 2], [1, 3], [2, 4],
                [5, 6], [5, 11], [6, 12], [11, 12],
                [5, 7], [7, 9],
                [6, 8], [8, 10],
                [11, 13], [13, 15],
                [12, 14], [14, 16],
            ]
            # BGR colors aligned with FormFit AI dark-charcoal + lime sports-tech palette
            colors = {
                "head": (248, 189, 56),    # Sky cyan
                "torso": (215, 222, 232),  # Crisp slate white
                "arms": (53, 230, 163),    # Electric lime
                "legs": (153, 211, 52),    # Emerald lime
            }

            line_thickness = max(2, int(frame.shape[1] / 640 * 2.5))
            for pt1_idx, pt2_idx in connections:
                if pt1_idx < len(keypoints) and pt2_idx < len(keypoints):
                    pt1 = keypoints[pt1_idx]
                    pt2 = keypoints[pt2_idx]
                    if (pt1[0] == 0 and pt1[1] == 0) or (pt2[0] == 0 and pt2[1] == 0):
                        continue
                    if pt1_idx in (0, 1, 2, 3, 4):
                        color = colors["head"]
                    elif pt1_idx in (5, 6, 11, 12) and pt2_idx in (5, 6, 11, 12):
                        color = colors["torso"]
                    elif pt1_idx in (5, 6, 7, 8, 9, 10) and pt2_idx in (5, 6, 7, 8, 9, 10):
                        color = colors["arms"]
                    else:
                        color = colors["legs"]
                    cv2.line(frame, (int(pt1[0]), int(pt1[1])), (int(pt2[0]), int(pt2[1])), color, line_thickness, cv2.LINE_AA)

            point_radius = max(3, int(frame.shape[1] / 640 * 4.5))
            for i, point in enumerate(keypoints):
                if point[0] == 0 and point[1] == 0:
                    continue
                if i in (0, 1, 2, 3, 4):
                    color = colors["head"]
                elif i in (5, 6, 11, 12):
                    color = colors["torso"]
                elif i in (7, 8, 9, 10):
                    color = colors["arms"]
                else:
                    color = colors["legs"]
                cv2.circle(frame, (int(point[0]), int(point[1])), point_radius, color, -1, cv2.LINE_AA)
                cv2.circle(frame, (int(point[0]), int(point[1])), point_radius + 1, (14, 17, 21), 1, cv2.LINE_AA)

            return frame
        except Exception as e:
            print(f"Error drawing skeleton: {e}")
            return frame

    def draw_angle_lines(self, frame, angle_point, angle_value):
        """Render tracked joint angle lines and numeric readout."""
        try:
            if angle_point is None or len(angle_point) != 3:
                return frame
            pt1, pt2, pt3 = angle_point
            frame_height, frame_width = frame.shape[:2]
            if (pt1[0] == 0 and pt1[1] == 0) or (pt2[0] == 0 and pt2[1] == 0) or (pt3[0] == 0 and pt3[1] == 0):
                return frame
            if (
                pt1[0] < 0 or pt1[0] >= frame_width or pt1[1] < 0 or pt1[1] >= frame_height
                or pt2[0] < 0 or pt2[0] >= frame_width or pt2[1] < 0 or pt2[1] >= frame_height
                or pt3[0] < 0 or pt3[0] >= frame_width or pt3[1] < 0 or pt3[1] >= frame_height
            ):
                return frame

            angle_color = (11, 158, 245)  # Amber-gold in BGR for clean contrast
            line_thickness = max(2, int(frame.shape[1] / 640 * 2.5))
            cv2.line(frame, (pt1[0], pt1[1]), (pt2[0], pt2[1]), angle_color, line_thickness, cv2.LINE_AA)
            cv2.line(frame, (pt2[0], pt2[1]), (pt3[0], pt3[1]), angle_color, line_thickness, cv2.LINE_AA)

            circle_radius = max(4, int(frame.shape[1] / 640 * 5.5))
            cv2.circle(frame, (pt2[0], pt2[1]), circle_radius, (53, 230, 163), -1, cv2.LINE_AA)

            if angle_value is not None:
                text_x = max(8, min(frame_width - 90, pt2[0] - 18))
                text_y = pt2[1] - 16 if pt2[1] >= 28 else pt2[1] + 28
                font_scale = max(0.55, frame.shape[1] / 640 * 0.6)
                text = f"{int(angle_value)} deg"
                cv2.putText(frame, text, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (14, 17, 21), 4, cv2.LINE_AA)
                cv2.putText(frame, text, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (53, 230, 163), 2, cv2.LINE_AA)

            return frame
        except Exception as e:
            print(f"Error drawing angle lines: {e}")
            return frame

    def update_ui_components(self, current_angle, keypoints):
        """Update Live Training telemetry, audio notifications, and AI coaching."""
        try:
            page = getattr(self.main_window, "live_training_page", None)
            stage = getattr(self.main_window.exercise_counter, "stage", None)
            if page:
                page.update_phase(stage)
                page.update_angle(current_angle, self.main_window.exercise_type)

            current_count = self.main_window.exercise_counter.counter
            incomplete = getattr(self.main_window.exercise_counter, "incomplete_reps", 0)
            session_active = getattr(self.main_window, "session_state", "ready") == "active"

            if session_active and current_count > self.main_window.current_count and not self.main_window.is_resetting:
                self.main_window.sound_manager.play_count_sound()
                if current_count % 10 == 0:
                    self.main_window.sound_manager.play_milestone_sound(current_count)
                    ex_name = self.main_window.control_panel.exercise_display_map.get(
                        self.main_window.exercise_type, self.main_window.exercise_type
                    )
                    self.main_window.statusBar.showMessage(
                        f"Milestone: {current_count} {ex_name} repetitions completed!"
                    )
                self.main_window.current_count = current_count

            if page:
                page.update_counter(current_count, incomplete)

            # Real-time AI Coaching evaluation
            if hasattr(self.main_window, "coaching_engine"):
                telemetry = self.main_window.exercise_counter.get_telemetry()
                if not session_active:
                    telemetry["smoothed_angle"] = current_angle
                ex_cfg = self.main_window.exercise_counter.exercise_configs.get(self.main_window.exercise_type)
                goals = self.main_window.workout_tracker.get_goals().get("daily", {})
                daily_goal = int(goals.get(self.main_window.exercise_type, 0) or 0)
                today_prior = int(self.main_window.workout_tracker.get_today_stats().get(self.main_window.exercise_type, 0) or 0)

                feedback = self.main_window.coaching_engine.evaluate_frame(
                    exercise_type=self.main_window.exercise_type,
                    keypoints=keypoints,
                    counter_telemetry=telemetry,
                    exercise_config=ex_cfg,
                    session_state=getattr(self.main_window, "session_state", "ready"),
                    daily_goal=daily_goal,
                    today_prior_reps=today_prior,
                    language=T.get_language(),
                )
                if page:
                    page.update_coaching(feedback)
                if session_active and feedback.get("voice_cue") and hasattr(self.main_window, "voice_coach"):
                    self.main_window.voice_coach.speak(feedback["voice_cue"])

        except Exception as e:
            print(f"Error updating UI components: {str(e)}")

    def change_camera(self, index):
        self.main_window.suspend_video_processing = True
        self.reset_pose_cache()
        self.main_window.statusBar.showMessage(f"Switching to camera {index}...")
        self.main_window.current_camera_id = index
        self.main_window.is_camera_source = True
        self.main_window.current_video_file = None
        if hasattr(self.main_window, "video_display"):
            self.main_window.video_display.show_loading_state(
                f"Connecting to Camera {index}...", "Initializing video stream."
            )
        self.main_window.video_thread.set_camera(index)
        self.main_window.video_thread.set_rotation(self.main_window.rotation_mode)
        self.main_window.video_thread.set_mirror(self.main_window.mirror_mode)
        QTimer.singleShot(250, lambda: setattr(self.main_window, "suspend_video_processing", False))

    def toggle_rotation(self, rotate):
        self.reset_pose_cache()
        self.main_window.rotation_mode = rotate
        self.main_window.video_thread.set_rotation(rotate)
        self.main_window.video_display.set_orientation(portrait_mode=rotate)
        if hasattr(self.main_window, "toggle_rotation_action"):
            self.main_window.toggle_rotation_action.setChecked(rotate)
        self.main_window.statusBar.showMessage(
            "Switched to vertical (90° rotated) mode" if rotate else "Switched to standard landscape mode"
        )

    def toggle_skeleton(self, show):
        self.main_window.pose_processor.set_skeleton_visibility(show)
        if hasattr(self.main_window, "toggle_skeleton_action"):
            self.main_window.toggle_skeleton_action.setChecked(show)
        self.main_window.statusBar.showMessage("Pose skeleton overlay enabled" if show else "Pose skeleton overlay hidden")

    def toggle_mirror(self, mirror):
        self.reset_pose_cache()
        self.main_window.mirror_mode = mirror
        if hasattr(self.main_window, "video_thread"):
            self.main_window.video_thread.set_mirror(mirror)
        if hasattr(self.main_window, "toggle_mirror_action"):
            self.main_window.toggle_mirror_action.setChecked(mirror)
        self.main_window.statusBar.showMessage(f"Mirror mode: {'ON' if mirror else 'OFF'}")

    def open_video_file(self):
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(
            self.main_window,
            T.get("open_video"),
            "",
            T.get("video_files"),
            options=options,
        )
        if file_name:
            try:
                self.reset_pose_cache()
                self.main_window.reset_exercise_state()
                self.main_window.navigate_to("training")
                video_name = os.path.basename(file_name)
                self.main_window.statusBar.showMessage(f"{T.get('video_loaded')}{video_name}")
                self.main_window.is_camera_source = False
                self.main_window.current_video_file = file_name
                self.main_window.video_display.show_loading_state(
                    f"Loading Video: {video_name}", "Running RTMPose pose analysis on video frames."
                )
                self.main_window.video_thread.set_video_file(file_name, loop=False)
            except Exception as e:
                print(f"Error opening video file: {e}")
                self.main_window.statusBar.showMessage(f"Failed to open video file: {str(e)}")

    def switch_to_camera_mode(self):
        try:
            self.main_window.reset_exercise_state()
            self.main_window.navigate_to("training")
            self.reset_pose_cache()
            camera_id = getattr(self.main_window, "current_camera_id", 0)
            self.main_window.is_camera_source = True
            self.main_window.current_video_file = None
            self.main_window.video_display.show_loading_state(
                f"Connecting to Camera {camera_id}...", "Starting real-time pose tracking."
            )
            self.main_window.video_thread.set_camera(camera_id)
            self.main_window.statusBar.showMessage(f"Switched to Camera {camera_id}")
        except Exception as e:
            print(f"Error switching to camera mode: {e}")
            self.main_window.statusBar.showMessage(f"Failed to switch to camera mode: {str(e)}")

    def change_device(self, device):
        try:
            if device == self.main_window.device:
                return
            self.main_window.suspend_video_processing = True
            self.reset_pose_cache()
            if self.main_window.video_thread.isRunning():
                self.main_window.video_thread.stop()

            old_device = self.main_window.device
            self.main_window.device = device
            self.main_window.statusBar.showMessage(f"Switching inference device to {device.upper()}...")
            self.main_window.pose_processor.update_device(device)
            self.main_window.setup_video_thread()
            if self.main_window.current_page == "training":
                QTimer.singleShot(350, self.main_window.start_video)
            self.main_window.update_runtime_badge()
            QTimer.singleShot(250, lambda: setattr(self.main_window, "suspend_video_processing", False))
            self.main_window.statusBar.showMessage(f"RTMPose ({self.main_window.model_mode}) active on {device.upper()}")
        except Exception as e:
            error_msg = f"Device switching failed: {str(e)}"
            self.main_window.statusBar.showMessage(error_msg)
            try:
                self.main_window.device = old_device
                self.main_window.pose_processor.update_device(old_device)
                self.main_window.setup_video_thread()
                if self.main_window.current_page == "training":
                    QTimer.singleShot(350, self.main_window.start_video)
                QTimer.singleShot(250, lambda: setattr(self.main_window, "suspend_video_processing", False))
            except Exception:
                pass

    def change_model(self, model_mode):
        try:
            if model_mode == self.main_window.model_mode:
                return
            self.main_window.suspend_video_processing = True
            self.reset_pose_cache()
            if self.main_window.video_thread.isRunning():
                self.main_window.video_thread.stop()

            old_model_mode = self.main_window.model_mode
            self.main_window.model_mode = model_mode
            self.main_window.statusBar.showMessage(f"Loading RTMPose {model_mode} model...")
            self.main_window.pose_processor.update_model(model_mode)
            self.main_window.setup_video_thread()
            if self.main_window.current_page == "training":
                QTimer.singleShot(350, self.main_window.start_video)
            self.main_window.update_runtime_badge()
            QTimer.singleShot(250, lambda: setattr(self.main_window, "suspend_video_processing", False))
            self.main_window.statusBar.showMessage(f"RTMPose {model_mode} model ready")
        except Exception as e:
            error_msg = f"RTMPose model switching failed: {str(e)}"
            self.main_window.statusBar.showMessage(error_msg)
            try:
                self.main_window.model_mode = old_model_mode
                self.main_window.pose_processor.update_model(old_model_mode)
                self.main_window.setup_video_thread()
                if self.main_window.current_page == "training":
                    QTimer.singleShot(350, self.main_window.start_video)
                QTimer.singleShot(250, lambda: setattr(self.main_window, "suspend_video_processing", False))
            except Exception:
                pass
