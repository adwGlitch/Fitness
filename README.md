# FormFit AI

**Train Smarter. Move Better.**

An intelligent desktop AI fitness assistant built on real-time computer vision that helps users exercise safely with proper form, count repetitions automatically, analyze movement consistency, and track long-term fitness progress — running locally on CPU with full privacy.

---

## Key Capabilities

- **Dashboard**: Daily overview with total repetitions, active workout duration, transparent calorie estimation (*clearly marked as an estimate*), weekly activity chart, personal fitness goal progress, and recent workout history.
- **Live Training**: Real-time webcam / video-file pose tracking via RTMPose, COCO-17 skeleton & joint-angle visualization, Start / Pause / Stop & Finish session timer, live movement phase status, measurable AI form observations, rate-limited voice guidance, and post-workout summary intelligence.
- **Exercise Library**: Searchable & filterable exercise catalog with Start → Target vector pose diagrams, targeted muscle groups, difficulty tags, execution instructions, camera framing tips, and a Custom Exercise Creator persisted to `data/exercises.json`.
- **Workout History & Analytics**: Historical session & daily workout log, 7D/14D/30D & Recent Active trend charts, exercise-wise progress breakdown, personal records (PRs), monthly calendar heatmap, and daily goal tracking.
- **Profile & Settings**: Personalized display name, fitness focus, body weight & metric/imperial units, accent theme presets, EN/中文 bilingual interface, camera & RTMPose model preferences, audio & voice coaching settings, and daily/weekly targets.

---

## Architecture Overview

- `run.py`: Desktop entry point (`FormFit AI v2.0.0`), including Windows MSVC runtime preloading for clean environments.
- `exercise_counters.py`: Preserved angle-based `ExerciseCounter` with 5-frame outlier smoothing, `0.5s` rep debouncing, leg-exercise independence, plus measurable telemetry (incomplete attempts, rep durations, ROM peaks, symmetry, and consistency scoring).
- `core/rtmpose_processor.py`: Local ONNX RTMPose (`yolox_nano` + `rtmpose-t/s/m`) CPU/CUDA inference and dynamic custom exercise dispatch.
- `core/video_thread.py` & `app/video_processor.py`: Multi-backend camera capture, backpressure gating, skeleton/angle overlays, and live telemetry updates.
- `core/coaching_engine.py` & `core/voice_coach.py`: Real-time geometry observations, non-medical coaching cues, and background TTS guidance.
- `core/exercise_catalog.py`, `core/workout_tracker.py`, `core/profile_manager.py`: Persistent JSON storage (`data/exercises.json`, `data/workout_history.json`, `data/workout_goals.json`, `data/user_profile.json`).
- `ui/`: Dark charcoal + electric lime sports-tech PyQt5 UI (`ui/styles.py`, `ui/pages/*`, `ui/dialogs/*`, `ui/charts.py`).

---

## Setup & Running Locally

### 1. Create Virtual Environment & Install Dependencies
```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Run FormFit AI (Desktop or Localhost Web)
```bash
# Desktop PyQt5 App
python run.py

# Or host locally on http://127.0.0.1:8000 (Browser UI)
python web_app.py
```

### 3. Run Automated Tests
```bash
python tests/test_formfit.py
```

---

## Custom Exercises (`data/exercises.json`)

You can add exercises via **Exercise Library → + Add Custom Exercise** or by editing `data/exercises.json` directly using COCO-17 keypoint indices (`0` Nose, `5/6` Shoulders, `7/8` Elbows, `9/10` Wrists, `11/12` Hips, `13/14` Knees, `15/16` Ankles).

---

## Open-Source Attribution & License

FormFit AI is licensed under the **MIT License** (see [LICENSE](LICENSE)).

FormFit AI preserves and builds upon the open-source pose detection, joint-angle counting, and workout persistence foundation of:
- **[Good-GYM](https://github.com/yo-WASSUP/Good-GYM)** by Spike Don (MIT License)
- **[rtmlib / RTMPose](https://github.com/Tau-J/rtmlib)** for ONNX pose estimation

*Disclaimer: FormFit AI provides general fitness movement guidance derived from camera joint-angle measurements. It does not detect injuries or provide medical diagnosis.*
