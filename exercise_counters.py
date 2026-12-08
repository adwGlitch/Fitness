import numpy as np
from collections import deque
import time
import json
import os
import sys

class ExerciseCounter:
    """Basic exercise counter with angle-based detection"""
    
    def __init__(self, smoothing_window=5):
        # Core counting variables
        self.counter = 0
        self.stage = None
        
        # Basic features
        self.smoothing_window = smoothing_window
        self.angle_history = deque(maxlen=smoothing_window)
        self.last_count_time = 0
        self.min_rep_time = 0.5  # Minimum time between reps (seconds)
        
        # Exercise configurations
        self.exercise_configs = self.get_exercise_configs()
        
        # Independent counting for leg exercises - load from config
        self.leg_exercises = [
            exercise_type for exercise_type, config in self.exercise_configs.items()
            if config.get('is_leg_exercise', False)
        ]
        self.leg_stages = {'left': None, 'right': None}  # Track each leg's stage

        # Measurable telemetry for coaching & workout intelligence
        self.incomplete_reps = 0
        self.last_incomplete_reason = None
        self.last_left_angle = None
        self.last_right_angle = None
        self.last_smoothed_angle = None
        self.last_exercise_type = None
        self.rep_durations = []
        self.rom_peaks = []
        self.symmetry_samples = []
        self._phase_start_time = None
        self._active_excursion = None
        self._moved_past_midpoint = False
        self._last_incomplete_time = 0.0
        self._leg_phase_start_time = {'left': None, 'right': None}
        self._leg_active_excursion = {'left': None, 'right': None}
        self._leg_moved_past_midpoint = {'left': False, 'right': False}

    def reload_configs(self):
        """Reload exercise configurations from JSON (e.g., after adding custom exercises)."""
        self.exercise_configs = self.get_exercise_configs()
        self.leg_exercises = [
            exercise_type for exercise_type, config in self.exercise_configs.items()
            if config.get('is_leg_exercise', False)
        ]
        return self.exercise_configs
    
    def get_exercises_file_path(self):
        """Get exercises.json file path, compatible with development and packaged environments"""
        if getattr(sys, 'frozen', False):
            # Packaged environment
            # First check for external data folder next to exe (user editable)
            exe_dir = os.path.dirname(sys.executable)
            external_file = os.path.join(exe_dir, 'data', 'exercises.json')
            if os.path.exists(external_file):
                return external_file
            # Fall back to bundled data inside exe
            base_path = sys._MEIPASS
            exercises_file = os.path.join(base_path, 'data', 'exercises.json')
        else:
            # Development environment, data files are in project directory
            exercises_file = os.path.join('data', 'exercises.json')
        
        return exercises_file
    
    def get_exercise_configs(self):
        """Load exercise-specific angle thresholds from JSON file"""
        exercises_file = self.get_exercises_file_path()
        
        try:
            if os.path.exists(exercises_file):
                with open(exercises_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    exercises = data.get('exercises', {})
                    
                    # Convert to the format expected by the rest of the code
                    configs = {}
                    for exercise_type, config in exercises.items():
                        configs[exercise_type] = {
                            'down_angle': config.get('down_angle'),
                            'up_angle': config.get('up_angle'),
                            'keypoints': config.get('keypoints', {}),
                            'is_leg_exercise': config.get('is_leg_exercise', False),
                            'angle_direction': config.get('angle_direction')
                        }
                    
                    print(f"Loaded {len(configs)} exercises from {exercises_file}")
                    return configs
            else:
                print(f"ERROR: Exercises file not found at {exercises_file}")
                print("Please ensure data/exercises.json exists")
                return {}
        except Exception as e:
            print(f"ERROR loading exercises from JSON: {e}")
            return {}
    
    def reset_counter(self):
        """Reset counter to initial state"""
        self.counter = 0
        self.stage = None
        self.angle_history.clear()
        self.leg_stages = {'left': None, 'right': None}
        self.incomplete_reps = 0
        self.last_incomplete_reason = None
        self.last_left_angle = None
        self.last_right_angle = None
        self.last_smoothed_angle = None
        self.rep_durations = []
        self.rom_peaks = []
        self.symmetry_samples = []
        self._phase_start_time = None
        self._active_excursion = None
        self._moved_past_midpoint = False
        self._last_incomplete_time = 0.0
        self._leg_phase_start_time = {'left': None, 'right': None}
        self._leg_active_excursion = {'left': None, 'right': None}
        self._leg_moved_past_midpoint = {'left': False, 'right': False}
    
    def calculate_angle(self, a, b, c):
        """Calculate angle between three points"""
        try:
            a = np.array(a, dtype=np.float64)
            b = np.array(b, dtype=np.float64)
            c = np.array(c, dtype=np.float64)
            
            # Check for invalid points
            if np.any(np.isnan([a, b, c])) or np.any([a, b, c] == [0, 0]):
                return None
            
            # Calculate vectors
            ba = a - b
            bc = c - b
            
            # Check for zero vectors
            ba_norm = np.linalg.norm(ba)
            bc_norm = np.linalg.norm(bc)
            
            if ba_norm == 0 or bc_norm == 0:
                return None
            
            # Calculate angle using dot product
            cosine_angle = np.dot(ba, bc) / (ba_norm * bc_norm)
            cosine_angle = np.clip(cosine_angle, -1.0, 1.0)  # Prevent numerical errors
            angle = np.arccos(cosine_angle)
            
            return np.degrees(angle)
            
        except Exception as e:
            print(f"Angle calculation error: {e}")
            return None
    
    def smooth_angle(self, angle):
        """Apply smoothing to reduce noise"""
        if angle is None:
            return None
            
        self.angle_history.append(angle)
        
        if len(self.angle_history) < 3:
            return angle
            
        # Use median filter to remove outliers, then average
        angles_array = np.array(list(self.angle_history))
        median_angle = np.median(angles_array)
        
        # Remove outliers (angles > 2 std devs from median)
        std_dev = np.std(angles_array)
        filtered_angles = angles_array[np.abs(angles_array - median_angle) <= 2 * std_dev]
        
        return np.mean(filtered_angles) if len(filtered_angles) > 0 else angle
    
    def check_rep_timing(self):
        """Prevent counting reps too quickly"""
        current_time = time.time()
        if current_time - self.last_count_time < self.min_rep_time:
            return False
        return True
    
    def get_angle_direction(self, config):
        """Infer movement direction when old exercise configs do not specify it."""
        direction = config.get('angle_direction')
        if direction in ('increasing', 'decreasing'):
            return direction
        return 'decreasing' if config['up_angle'] < config['down_angle'] else 'increasing'
    
    def count_exercise(self, keypoints, exercise_type):
        """Generic exercise counting function"""
        try:
            if exercise_type not in self.exercise_configs:
                print(f"Unknown exercise type: {exercise_type}")
                return None
                
            config = self.exercise_configs[exercise_type]
            kp = config['keypoints']
            
            # Calculate angles for both sides
            left_angle = self.calculate_angle(
                keypoints[kp['left'][0]],  # first point
                keypoints[kp['left'][1]],  # middle point
                keypoints[kp['left'][2]]   # last point
            )
            
            right_angle = self.calculate_angle(
                keypoints[kp['right'][0]],  # first point
                keypoints[kp['right'][1]],  # middle point
                keypoints[kp['right'][2]]   # last point
            )
            
            if left_angle is None or right_angle is None:
                return None

            self.last_exercise_type = exercise_type
            self.last_left_angle = float(left_angle)
            self.last_right_angle = float(right_angle)
            
            # Handle leg exercises differently
            if exercise_type in self.leg_exercises:
                avg_leg = self.count_leg_exercise(left_angle, right_angle, config)
                self.last_smoothed_angle = avg_leg
                return avg_leg
            
            # For other exercises, use average angle
            avg_angle = (left_angle + right_angle) / 2
            smoothed_angle = self.smooth_angle(avg_angle)
            
            if smoothed_angle is None:
                return None

            self.last_smoothed_angle = float(smoothed_angle)
            
            # Get thresholds
            up_threshold = config['up_angle']
            down_threshold = config['down_angle']
            direction = self.get_angle_direction(config)
            now = time.time()
            angle_diff = abs(left_angle - right_angle)
            symmetry = max(0.0, 100.0 * (1.0 - min(1.0, angle_diff / 45.0)))
            
            # Counting logic with timing check & measurable rep telemetry
            if direction == 'decreasing':
                midpoint = up_threshold + 0.5 * (down_threshold - up_threshold)
                if smoothed_angle > down_threshold:
                    if self.stage == "down" and self._moved_past_midpoint:
                        if now - self._last_incomplete_time >= 0.8:
                            self.incomplete_reps += 1
                            self.last_incomplete_reason = "incomplete_range"
                            self._last_incomplete_time = now
                    self.stage = "down"
                    self._moved_past_midpoint = False
                    self._active_excursion = None
                    self._phase_start_time = now
                else:
                    if self.stage == "down":
                        if self._phase_start_time is None:
                            self._phase_start_time = now
                        self._active_excursion = (
                            smoothed_angle
                            if self._active_excursion is None
                            else min(self._active_excursion, smoothed_angle)
                        )
                        if smoothed_angle <= midpoint:
                            self._moved_past_midpoint = True
                    if (smoothed_angle < up_threshold and 
                          self.stage == "down" and 
                          self.check_rep_timing()):
                        self.stage = "up"
                        self.counter += 1
                        self.last_count_time = now
                        self.rom_peaks.append(float(self._active_excursion if self._active_excursion is not None else smoothed_angle))
                        if self._phase_start_time is not None:
                            dur = now - self._phase_start_time
                            if 0.4 <= dur <= 20.0:
                                self.rep_durations.append(float(dur))
                        self.symmetry_samples.append(float(symmetry))
                        self._moved_past_midpoint = False
                        self._active_excursion = None
                        self._phase_start_time = None
            else:
                midpoint = down_threshold + 0.5 * (up_threshold - down_threshold)
                if smoothed_angle > up_threshold:
                    if self.stage == "up" and self._moved_past_midpoint:
                        if now - self._last_incomplete_time >= 0.8:
                            self.incomplete_reps += 1
                            self.last_incomplete_reason = "incomplete_depth"
                            self._last_incomplete_time = now
                    self.stage = "up"
                    self._moved_past_midpoint = False
                    self._active_excursion = None
                    self._phase_start_time = now
                else:
                    if self.stage == "up":
                        if self._phase_start_time is None:
                            self._phase_start_time = now
                        self._active_excursion = (
                            smoothed_angle
                            if self._active_excursion is None
                            else min(self._active_excursion, smoothed_angle)
                        )
                        if smoothed_angle <= midpoint:
                            self._moved_past_midpoint = True
                    if (smoothed_angle < down_threshold and 
                          self.stage == "up" and 
                          self.check_rep_timing()):
                        self.stage = "down"
                        self.counter += 1
                        self.last_count_time = now
                        self.rom_peaks.append(float(self._active_excursion if self._active_excursion is not None else smoothed_angle))
                        if self._phase_start_time is not None:
                            dur = now - self._phase_start_time
                            if 0.4 <= dur <= 20.0:
                                self.rep_durations.append(float(dur))
                        self.symmetry_samples.append(float(symmetry))
                        self._moved_past_midpoint = False
                        self._active_excursion = None
                        self._phase_start_time = None
                
            return smoothed_angle
            
        except Exception as e:
            print(f"Exercise counting error: {e}")
            return None
    
    def count_leg_exercise(self, left_angle, right_angle, config):
        """Count leg exercises with complete up-down cycles"""
        up_threshold = config['up_angle']
        down_threshold = config['down_angle']
        direction = self.get_angle_direction(config)
        now = time.time()
        midpoint = min(up_threshold, down_threshold) + 0.5 * abs(up_threshold - down_threshold)
        
        for side, angle in (('left', left_angle), ('right', right_angle)):
            if direction == 'decreasing':
                ready = angle > down_threshold
                counted = angle < up_threshold and self.leg_stages[side] == "down" and self.check_rep_timing()
                ready_stage, counted_stage = "down", "up"
            else:
                ready = angle > up_threshold
                counted = angle < down_threshold and self.leg_stages[side] == "up" and self.check_rep_timing()
                ready_stage, counted_stage = "up", "down"

            if ready:
                if self.leg_stages[side] == ready_stage and self._leg_moved_past_midpoint[side]:
                    if now - self._last_incomplete_time >= 0.8:
                        self.incomplete_reps += 1
                        self.last_incomplete_reason = "incomplete_range"
                        self._last_incomplete_time = now
                self.leg_stages[side] = ready_stage
                self.stage = ready_stage
                self._leg_moved_past_midpoint[side] = False
                self._leg_active_excursion[side] = None
                self._leg_phase_start_time[side] = now
            else:
                if self.leg_stages[side] == ready_stage:
                    if self._leg_phase_start_time[side] is None:
                        self._leg_phase_start_time[side] = now
                    prev_exc = self._leg_active_excursion[side]
                    self._leg_active_excursion[side] = angle if prev_exc is None else min(prev_exc, angle)
                    if angle <= midpoint:
                        self._leg_moved_past_midpoint[side] = True
                if counted:
                    self.counter += 1
                    self.last_count_time = now
                    self.leg_stages[side] = counted_stage
                    self.stage = counted_stage
                    peak = self._leg_active_excursion[side]
                    self.rom_peaks.append(float(peak if peak is not None else angle))
                    if self._leg_phase_start_time[side] is not None:
                        dur = now - self._leg_phase_start_time[side]
                        if 0.4 <= dur <= 20.0:
                            self.rep_durations.append(float(dur))
                    self._leg_moved_past_midpoint[side] = False
                    self._leg_active_excursion[side] = None
                    self._leg_phase_start_time[side] = None
        
        # Return average angle for display purposes
        return (left_angle + right_angle) / 2

    def get_avg_rep_duration(self):
        """Return average measured repetition duration in seconds, or None if no reps timed."""
        if not self.rep_durations:
            return None
        return float(np.mean(self.rep_durations))

    def get_avg_speed_rpm(self):
        """Return average cadence in reps per minute, or None if unavailable."""
        avg_dur = self.get_avg_rep_duration()
        if not avg_dur or avg_dur <= 0:
            return None
        return 60.0 / avg_dur

    def get_form_consistency_score(self):
        """Compute 0-100 consistency score strictly from measured ROM, tempo, and symmetry.

        Returns None when fewer than 2 valid repetitions have measurable telemetry.
        """
        if self.counter < 2 or len(self.rom_peaks) < 2:
            return None

        cfg = self.exercise_configs.get(self.last_exercise_type or '', {})
        up_a = cfg.get('up_angle', 160)
        down_a = cfg.get('down_angle', 100)
        span = max(20.0, abs(float(up_a) - float(down_a)))

        rom_std = float(np.std(self.rom_peaks))
        rom_score = max(0.0, min(100.0, 100.0 * (1.0 - (rom_std / (span * 0.55)))))

        components = [(rom_score, 0.55)]
        if len(self.rep_durations) >= 2:
            mean_dur = float(np.mean(self.rep_durations))
            dur_std = float(np.std(self.rep_durations))
            cv = dur_std / max(mean_dur, 0.1)
            cadence_score = max(0.0, min(100.0, 100.0 * (1.0 - cv * 0.9)))
            components.append((cadence_score, 0.25))

        if self.symmetry_samples:
            sym_score = max(0.0, min(100.0, float(np.mean(self.symmetry_samples))))
            components.append((sym_score, 0.20))

        total_w = sum(w for _, w in components)
        weighted = sum(val * w for val, w in components) / total_w
        return int(round(max(0.0, min(100.0, weighted))))

    def get_telemetry(self):
        """Return a snapshot of measurable movement telemetry for coaching and summaries."""
        avg_dur = self.get_avg_rep_duration()
        return {
            'valid_reps': self.counter,
            'incomplete_reps': self.incomplete_reps,
            'last_incomplete_reason': self.last_incomplete_reason,
            'stage': self.stage,
            'left_angle': self.last_left_angle,
            'right_angle': self.last_right_angle,
            'smoothed_angle': self.last_smoothed_angle,
            'avg_rep_seconds': avg_dur,
            'avg_reps_per_min': (60.0 / avg_dur) if avg_dur and avg_dur > 0 else None,
            'form_consistency_score': self.get_form_consistency_score(),
            'mean_symmetry': float(np.mean(self.symmetry_samples)) if self.symmetry_samples else None,
            'rom_peaks': list(self.rom_peaks),
        }
    
    # Wrapper functions for different exercises
    def count_squat(self, keypoints):
        """Count squat repetitions"""
        return self.count_exercise(keypoints, 'squat')
    
    def count_pushup(self, keypoints):
        """Count pushup repetitions"""
        return self.count_exercise(keypoints, 'pushup')
    
    def count_situp(self, keypoints):
        """Count situp repetitions"""
        return self.count_exercise(keypoints, 'situp')
    
    def count_bicep_curl(self, keypoints):
        """Count bicep curl repetitions"""
        return self.count_exercise(keypoints, 'bicep_curl')
    
    def count_lateral_raise(self, keypoints):
        """Count lateral raise repetitions"""
        return self.count_exercise(keypoints, 'lateral_raise')
    
    def count_overhead_press(self, keypoints):
        """Count overhead press repetitions"""
        return self.count_exercise(keypoints, 'overhead_press')
    
    def count_leg_raise(self, keypoints):
        """Count leg raise repetitions"""
        return self.count_exercise(keypoints, 'leg_raise')
    
    def count_knee_raise(self, keypoints):
        """Count knee raise repetitions"""
        return self.count_exercise(keypoints, 'knee_raise')
    
    def count_knee_press(self, keypoints):
        """Count knee press repetitions"""
        return self.count_exercise(keypoints, 'knee_press')
    
    def count_crunch(self, keypoints):
        """Count crunch repetitions"""
        return self.count_exercise(keypoints, 'crunch')
    
    def count_pullup(self, keypoints):
        """Count pullup repetitions"""
        return self.count_exercise(keypoints, 'pullup')
