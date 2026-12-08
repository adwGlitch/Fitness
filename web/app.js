/* FormFit AI Localhost Web Client */

const state = {
  page: "dashboard",
  language: "en",
  exercises: [],
  selectedExCode: "squat",
  selectedCategory: "All",
  historyRange: "latest",
  lastRepEventId: 0,
  soundEffects: true,
  browserStream: null,
  browserTimer: null,
  pollTimer: null,
  pendingSummary: null,
};

const sounds = {
  count: new Audio("/assets/count.mp3"),
  milestone: new Audio("/assets/milestone.mp3"),
  succeed: new Audio("/assets/succeed.mp3"),
};

const I18N = {
  en: {
    brand_tagline: "Train Smarter. Move Better.",
    brand_tagline_upper: "TRAIN SMARTER. MOVE BETTER.",
    nav_dashboard: "Dashboard",
    nav_training: "Live Training",
    nav_library: "Exercise Library",
    nav_history: "Workout History",
    nav_settings: "Profile & Settings",
    about_btn: "About FormFit AI",
    browse_exercises: "Browse Exercises",
    start_live_training: "Start Live Training",
    kpi_reps: "Today's Repetitions",
    kpi_duration: "Workout Duration",
    kpi_calories: "Calories (Estimate)",
    kpi_cal_sub: "Estimated from reps, duration & weight",
    kpi_weekly: "Weekly Frequency",
    weekly_overview: "7-Day Activity Overview",
    daily_reps: "Daily Repetitions",
    personal_goals: "Personal Fitness Goals",
    edit_goals: "Edit Goals",
    recent_history: "Recent Workout History",
    view_all_history: "View All History",
    live_camera_feed: "Live Camera Feed",
    open_video_file: "Open Video",
    live_telemetry: "LIVE TELEMETRY",
    repetitions: "Repetitions",
    timer: "TIMER",
    movement_status: "Movement Status",
    measured_obs: "Measured Observation",
    coaching_guidance: "Coaching Guidance",
    start_btn: "Start",
    pause_btn: "Pause",
    resume_btn: "Resume",
    stop_btn: "Stop & Finish",
    reset_btn: "Reset",
    save_set_btn: "Save Set",
    exercise_lbl: "Exercise",
    model_lbl: "Pose Model",
    camera_lbl: "Camera",
    skeleton_lbl: "Skeleton",
    mirror_lbl: "Mirror",
    vertical_lbl: "Vertical",
    voice_lbl: "Voice Coach",
    gpu_lbl: "GPU Mode",
    movement_db: "MOVEMENT DATABASE",
    add_custom_ex: "+ Add Custom Exercise",
    analytics_eyebrow: "ANALYTICS & PERFORMANCE",
    hist_total_reps: "Lifetime Repetitions",
    hist_active_days: "Active Training Days",
    hist_sessions: "Timed Sessions",
    hist_duration: "Recorded Duration",
    tab_sessions: "Sessions & Trends",
    tab_prs: "Progress & PRs",
    tab_calendar: "Monthly Calendar & Breakdown",
    hist_trend: "Historical Activity Trend",
    session_log: "Session & Daily Workout Log",
    settings_eyebrow: "PERSONALIZATION & PREFERENCES",
    save_prefs: "Save Preferences",
    user_profile: "User Profile",
    theme_prefs: "Theme & Application Preferences",
    camera_settings: "Camera & Pose Engine Settings",
    daily_targets: "Daily Repetition Targets",
  },
  zh: {
    brand_tagline: "科学训练，更优动作",
    brand_tagline_upper: "科学训练，更优动作",
    nav_dashboard: "训练概览",
    nav_training: "实时训练",
    nav_library: "动作库",
    nav_history: "训练记录",
    nav_settings: "个人与设置",
    about_btn: "关于 FormFit AI",
    browse_exercises: "浏览动作库",
    start_live_training: "开始实时训练",
    kpi_reps: "今日总次数",
    kpi_duration: "今日训练时长",
    kpi_calories: "热量估算 (约)",
    kpi_cal_sub: "基于次数、时长与体重估算",
    kpi_weekly: "本周训练天数",
    weekly_overview: "近7天训练趋势",
    daily_reps: "每日总次数",
    personal_goals: "个人训练目标",
    edit_goals: "调整目标",
    recent_history: "最近训练记录",
    view_all_history: "查看全部历史",
    live_camera_feed: "实时视觉画面",
    open_video_file: "打开视频",
    live_telemetry: "实时运动数据",
    repetitions: "完成次数",
    timer: "计时",
    movement_status: "当前动作状态",
    measured_obs: "视觉测量观察",
    coaching_guidance: "动作指导建议",
    start_btn: "开始训练",
    pause_btn: "暂停",
    resume_btn: "继续",
    stop_btn: "结束并总结",
    reset_btn: "重置",
    save_set_btn: "保存本组",
    exercise_lbl: "训练动作",
    model_lbl: "姿态模型",
    camera_lbl: "摄像头",
    skeleton_lbl: "显示骨架",
    mirror_lbl: "镜像模式",
    vertical_lbl: "竖屏旋转",
    voice_lbl: "语音提示",
    gpu_lbl: "GPU 模式",
    movement_db: "动作百科库",
    add_custom_ex: "+ 添加自定义动作",
    analytics_eyebrow: "训练数据与历史追踪",
    hist_total_reps: "累计总次数",
    hist_active_days: "累计打卡天数",
    hist_sessions: "详细计时组数",
    hist_duration: "已记录训练时长",
    tab_sessions: "记录与趋势",
    tab_prs: "动作进度与PR",
    tab_calendar: "月度日历与汇总",
    hist_trend: "历史活动趋势",
    session_log: "训练记录明细",
    settings_eyebrow: "个性化配置与偏好设置",
    save_prefs: "保存设置",
    user_profile: "个人档案与目标",
    theme_prefs: "主题与交互偏好",
    camera_settings: "摄像头与姿态识别设置",
    daily_targets: "每日动作目标次数",
  },
};

function t(key) {
  return (I18N[state.language] && I18N[state.language][key]) || I18N.en[key] || key;
}

async function apiGet(url) {
  const res = await fetch(url);
  return res.json();
}

async function apiPost(url, payload = {}) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return res.json();
}

function fmtTime(sec) {
  const s = Math.max(0, Number(sec || 0));
  const m = Math.floor(s / 60);
  const r = Math.floor(s % 60);
  return `${String(m).padStart(2, "0")}:${String(r).padStart(2, "0")}`;
}

function applyTranslations() {
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const k = el.getAttribute("data-i18n");
    if (k) el.textContent = t(k);
  });
  updateHeaderTitle();
}

function updateHeaderTitle() {
  const keyMap = {
    dashboard: "nav_dashboard",
    training: "nav_training",
    library: "nav_library",
    history: "nav_history",
    settings: "nav_settings",
  };
  document.getElementById("headerPageTitle").textContent = t(keyMap[state.page] || "nav_dashboard");
}

function navigateTo(pageKey) {
  const prev = state.page;
  state.page = pageKey;
  document.querySelectorAll(".nav-btn").forEach((b) => b.classList.toggle("active", b.dataset.page === pageKey));
  document.querySelectorAll(".page").forEach((p) => p.classList.toggle("active", p.id === `page-${pageKey}`));
  updateHeaderTitle();

  if (prev === "training" && pageKey !== "training") {
    stopBrowserCamera();
    apiPost("/api/camera/stop").catch(() => {});
  }

  if (pageKey === "dashboard") loadDashboard();
  else if (pageKey === "training") initTrainingPage();
  else if (pageKey === "library") loadLibrary();
  else if (pageKey === "history") loadHistory();
  else if (pageKey === "settings") loadSettings();
}

/* SVG Bar Chart */
function renderBarChart(containerId, series, emptyText) {
  const el = document.getElementById(containerId);
  if (!series || series.length === 0) {
    el.innerHTML = `<div class="muted" style="padding:40px 0;text-align:center;">${emptyText}</div>`;
    return;
  }
  const w = 620;
  const h = 190;
  const padL = 36, padR = 12, padT = 22, padB = 28;
  const plotW = w - padL - padR;
  const plotH = h - padT - padB;
  const maxVal = Math.max(...series.map((d) => d.total_reps || 0), 0);
  const axisMax = maxVal > 0 ? Math.max(20, Math.ceil(maxVal / 20) * 20) : 20;
  const n = series.length;
  const slot = plotW / n;
  const barW = Math.min(34, Math.max(10, slot * 0.52));

  let svg = `<svg viewBox="0 0 ${w} ${h}" width="100%" height="190" role="img">`;
  [0, 0.5, 1].forEach((f) => {
    const y = padT + plotH * (1 - f);
    svg += `<line x1="${padL}" y1="${y}" x2="${w - padR}" y2="${y}" stroke="#222832" stroke-dasharray="4 4" />`;
    svg += `<text x="${padL - 6}" y="${y + 4}" text-anchor="end" fill="#6B7685" font-size="10">${Math.round(axisMax * f)}</text>`;
  });

  series.forEach((d, idx) => {
    const reps = d.total_reps || 0;
    const cx = padL + slot * (idx + 0.5);
    const x = cx - barW / 2;
    const isLast = idx === n - 1;
    svg += `<rect x="${x}" y="${padT}" width="${barW}" height="${plotH}" rx="5" fill="#10141A" />`;
    if (reps > 0) {
      const bh = Math.max(6, (reps / axisMax) * plotH);
      const y = padT + plotH - bh;
      svg += `<rect x="${x}" y="${y}" width="${barW}" height="${bh}" rx="5" fill="var(--accent)" opacity="${isLast ? 1 : 0.78}" />`;
      if (n <= 15 || reps === maxVal) {
        svg += `<text x="${cx}" y="${Math.max(12, y - 5)}" text-anchor="middle" fill="#F5F7FA" font-size="10" font-weight="700">${reps}</text>`;
      }
    }
    if (n <= 10 || idx % Math.max(1, Math.floor(n / 7)) === 0 || isLast) {
      svg += `<text x="${cx}" y="${h - 8}" text-anchor="middle" fill="${isLast ? "#F5F7FA" : "#6B7685"}" font-size="10">${d.label}</text>`;
    }
  });
  svg += "</svg>";
  el.innerHTML = svg;
}

/* SVG Anatomical COCO-17 Pose Figure */
const POSE_LINKS = [
  [5, 6], [5, 11], [6, 12], [11, 12],
  [5, 7], [7, 9], [6, 8], [8, 10],
  [11, 13], [13, 15], [12, 14], [14, 16],
];

function renderPoseFigureSvg(pts, anglePts, isTarget) {
  if (!pts || pts.length < 17) return "";
  const w = 110, h = 110;
  const stroke = isTarget ? "var(--accent)" : "#8D99A8";
  const px = (i) => 10 + pts[i][0] * (w - 20);
  const py = (i) => 10 + pts[i][1] * (h - 20);

  let svg = `<svg viewBox="0 0 ${w} ${h}" width="100%" height="96">`;
  svg += `<circle cx="${px(0)}" cy="${py(0)}" r="6" fill="#161B22" stroke="${stroke}" stroke-width="2" />`;
  POSE_LINKS.forEach(([a, b]) => {
    svg += `<line x1="${px(a)}" y1="${py(a)}" x2="${px(b)}" y2="${py(b)}" stroke="${stroke}" stroke-width="2.5" stroke-linecap="round" />`;
  });
  if (isTarget && anglePts && anglePts.length === 3) {
    const [a, b, c] = anglePts;
    svg += `<line x1="${px(a)}" y1="${py(a)}" x2="${px(b)}" y2="${py(b)}" stroke="#F59E0B" stroke-width="3.2" stroke-linecap="round" />`;
    svg += `<line x1="${px(b)}" y1="${py(b)}" x2="${px(c)}" y2="${py(c)}" stroke="#F59E0B" stroke-width="3.2" stroke-linecap="round" />`;
    svg += `<circle cx="${px(b)}" cy="${py(b)}" r="4.5" fill="#F59E0B" />`;
  }
  svg += "</svg>";
  return svg;
}

/* 1. DASHBOARD */
async function loadDashboard() {
  const data = await apiGet("/api/dashboard");
  state.exercises = data.exercises || [];
  state.language = data.language || "en";
  const prof = data.profile || {};
  const zh = state.language === "zh";

  document.body.setAttribute("data-accent", prof.theme_accent || "lime");
  document.getElementById("profilePill").textContent = `${prof.display_name || "Athlete"} • ${prof.fitness_goal || "General Fitness"}`;
  document.getElementById("dashWelcomeTitle").textContent = zh ? `欢迎回来，${prof.display_name || "Athlete"}` : `Welcome back, ${prof.display_name || "Athlete"}`;
  document.getElementById("dashWelcomeSub").textContent = zh
    ? `当前目标：${prof.fitness_goal} • 实时姿态追踪、自动计数与动作评估已就绪。`
    : `Current focus: ${prof.fitness_goal || "General Fitness"} • Real-time pose tracking, rep counting, and measurable posture feedback.`;

  const today = data.today || {};
  const dailyGoals = (data.goals && data.goals.daily) || {};
  const weeklyTarget = (data.goals && data.goals.weekly && data.goals.weekly.total_workouts) || 5;
  const daysWorked = (data.weekly && data.weekly.days_worked_out) || 0;
  const preferred = prof.preferred_exercises || [];
  const targetKeys = preferred.length ? preferred : Object.keys(dailyGoals);
  const targetSum = targetKeys.reduce((acc, k) => acc + Math.max(0, dailyGoals[k] || 0), 0);

  document.getElementById("kpiReps").textContent = today.total_reps || 0;
  document.getElementById("kpiRepsSub").textContent = targetSum > 0
    ? `${today.total_reps || 0} / ${targetSum} ${zh ? "次每日目标" : "daily target"}`
    : (zh ? "今日实时累计" : "Reps completed today");
  document.getElementById("kpiDuration").textContent = today.duration_seconds > 0 ? fmtTime(today.duration_seconds) : "--:--";
  document.getElementById("kpiDurationSub").textContent = `${today.session_count || 0} ${zh ? "组已记录" : "recorded session(s) today"}`;
  document.getElementById("kpiCalories").textContent = `~${Math.round(today.estimated_calories || 0)} kcal`;
  document.getElementById("kpiWeekly").textContent = `${daysWorked} / ${weeklyTarget}`;
  document.getElementById("kpiWeeklySub").textContent = `${daysWorked} ${zh ? "天已完成" : "active day(s) this week"}`;

  renderBarChart("dashWeeklyChart", data.series_7d || [], zh ? "近7天暂无训练记录" : "No workouts in last 7 days.");

  const exMap = Object.fromEntries(state.exercises.map((e) => [e.code, e.name]));
  const goalKeys = targetKeys.filter((k) => (dailyGoals[k] || 0) > 0).slice(0, 5);
  const goalsList = document.getElementById("dashGoalsList");
  goalsList.innerHTML = goalKeys.length
    ? goalKeys.map((code) => {
        const g = dailyGoals[code];
        const cur = (today.exercises && today.exercises[code]) || 0;
        const pct = Math.min(100, Math.round((cur / g) * 100));
        return `
          <div class="recessed-tile goal-row">
            <div class="goal-row-top">
              <strong>${exMap[code] || code}</strong>
              <span class="muted">${cur} / ${g}</span>
              <button class="btn btn-small btn-secondary" onclick="launchTraining('${code}')">${zh ? "训练" : "Train"}</button>
            </div>
            <div class="progress-track"><div class="progress-fill" style="width:${pct}%"></div></div>
          </div>`;
      }).join("")
    : `<div class="muted">${zh ? "暂未设定每日目标" : "No daily goals configured yet."}</div>`;

  const recentEl = document.getElementById("dashRecentList");
  const recent = data.recent_history || [];
  recentEl.innerHTML = recent.length
    ? recent.slice(0, 6).map((item) => {
        const dur = item.duration_seconds != null ? fmtTime(item.duration_seconds) : "—";
        const cons = item.form_consistency_score != null ? `${item.form_consistency_score}% form` : (zh ? "历史汇总" : "Logged total");
        return `
          <div class="recessed-tile history-item-row">
            <span class="muted">${item.timestamp}</span>
            <strong>${exMap[item.exercise_type] || item.exercise_type}</strong>
            <span style="color:var(--accent);font-weight:800;">${item.reps} ${zh ? "次" : "reps"}</span>
            <span class="muted">${dur}</span>
            <span class="muted">~${item.estimated_calories.toFixed(1)} kcal (est.)</span>
            <span class="pill-badge">${cons}</span>
          </div>`;
      }).join("")
    : `<div class="muted">${zh ? "尚无训练记录" : "No workouts logged yet."}</div>`;
}

/* 2. LIVE TRAINING */
async function initTrainingPage() {
  if (!state.exercises.length) {
    const res = await apiGet("/api/exercises");
    state.exercises = res.exercises || [];
  }
  populateTrainingExerciseSelect();
  const st = await apiGet("/api/state");
  syncTrainingControls(st);
  if (!st.camera_running && st.source_mode === "idle") {
    connectHostCamera();
  }
  startStatePolling();
}

function populateTrainingExerciseSelect() {
  const sel = document.getElementById("trainExerciseSelect");
  sel.innerHTML = state.exercises.map((e) => `<option value="${e.code}">${e.name}</option>`).join("");
  sel.value = state.selectedExCode;
}

function syncTrainingControls(st) {
  if (!st) return;
  state.soundEffects = Boolean(st.sound_effects);
  if (st.exercise_type) {
    state.selectedExCode = st.exercise_type;
    const sel = document.getElementById("trainExerciseSelect");
    if (sel.value !== st.exercise_type) sel.value = st.exercise_type;
    const found = state.exercises.find((e) => e.code === st.exercise_type);
    document.getElementById("activeExerciseBadge").textContent = found ? found.name : st.exercise_type;
  }

  document.getElementById("trainModelSelect").value = st.model_mode || "balanced";
  document.getElementById("trainCameraSelect").value = String(st.camera_id ?? 0);
  document.getElementById("toggleSkeleton").checked = Boolean(st.show_skeleton);
  document.getElementById("toggleMirror").checked = Boolean(st.mirror_mode);
  document.getElementById("toggleRotate").checked = Boolean(st.rotation_mode);
  document.getElementById("toggleVoice").checked = Boolean(st.voice_guidance);
  const gpuChk = document.getElementById("toggleGpu");
  gpuChk.disabled = !st.gpu_available;
  gpuChk.checked = Boolean(st.gpu_available && st.device === "cuda");
  document.getElementById("engineBadge").textContent = `RTMPose • ${(st.model_mode || "balanced").toUpperCase()} • ${(st.device || "cpu").toUpperCase()}`;

  renderLiveState(st);
}

function renderLiveState(st) {
  const zh = state.language === "zh";
  document.getElementById("repCounter").textContent = st.reps ?? 0;
  const incEl = document.getElementById("incompleteNote");
  if ((st.incomplete_reps || 0) > 0) {
    incEl.textContent = zh ? `未达标幅度: ${st.incomplete_reps}` : `Incomplete attempts: ${st.incomplete_reps}`;
    incEl.hidden = false;
  } else {
    incEl.hidden = true;
  }

  document.getElementById("sessionTimer").textContent = fmtTime(st.elapsed_seconds);
  document.getElementById("angleReadout").textContent = st.angle != null ? `${Math.round(st.angle)}°` : "--°";
  document.getElementById("fpsBadge").textContent = `CAM ${(st.cam_fps || 0).toFixed(1)} • AI ${st.ai_fps ? st.ai_fps.toFixed(1) : "--"}`;

  const phaseMap = {
    up: zh ? "上升 / 伸展" : "Up / Extended",
    down: zh ? "下降 / 收缩" : "Down / Flexed",
  };
  document.getElementById("movementStatus").textContent = phaseMap[st.stage] || (zh ? "准备中" : "Ready");

  const fb = st.coaching || {};
  document.getElementById("coachStatusBadge").textContent = fb.status_label || "Ready";
  document.getElementById("coachObservation").textContent = fb.observation || "";
  const cueEl = document.getElementById("coachSuggestion");
  cueEl.textContent = fb.suggestion || "";
  cueEl.classList.toggle("caution", fb.quality === "caution");

  // Session buttons
  const ss = st.session_state || "ready";
  const pill = document.getElementById("sessionStatePill");
  const startBtn = document.getElementById("startSessionBtn");
  const pauseBtn = document.getElementById("pauseSessionBtn");
  const stopBtn = document.getElementById("stopSessionBtn");
  const exSel = document.getElementById("trainExerciseSelect");

  if (ss === "active") {
    pill.textContent = zh ? "训练中" : "LIVE";
    startBtn.disabled = true;
    pauseBtn.disabled = false;
    pauseBtn.textContent = t("pause_btn");
    stopBtn.disabled = false;
    exSel.disabled = true;
  } else if (ss === "paused") {
    pill.textContent = zh ? "已暂停" : "PAUSED";
    startBtn.disabled = true;
    pauseBtn.disabled = false;
    pauseBtn.textContent = t("resume_btn");
    stopBtn.disabled = false;
    exSel.disabled = true;
  } else {
    pill.textContent = zh ? "就绪" : "READY";
    startBtn.disabled = false;
    pauseBtn.disabled = true;
    pauseBtn.textContent = t("pause_btn");
    stopBtn.disabled = true;
    exSel.disabled = false;
  }

  // Rep sound feedback
  if (st.rep_event_id && st.rep_event_id > state.lastRepEventId) {
    state.lastRepEventId = st.rep_event_id;
    if (state.soundEffects) {
      const snd = (st.reps > 0 && st.reps % 10 === 0) ? sounds.milestone : sounds.count;
      snd.currentTime = 0;
      snd.play().catch(() => {});
    }
  }

  // Camera error banner handling
  const mjpeg = document.getElementById("mjpegStream");
  const browserImg = document.getElementById("browserAnnotatedImg");
  const placeholder = document.getElementById("videoPlaceholder");
  if (st.camera_error && st.source_mode !== "browser") {
    mjpeg.hidden = true;
    browserImg.hidden = true;
    placeholder.style.display = "flex";
    document.getElementById("placeholderBadge").textContent = "CAMERA UNAVAILABLE";
    document.getElementById("placeholderTitle").textContent = "Camera Access Issue";
    document.getElementById("placeholderDetail").textContent = st.camera_error;
  }
}

async function connectHostCamera() {
  stopBrowserCamera();
  const camId = Number(document.getElementById("trainCameraSelect").value || 0);
  const res = await apiPost("/api/camera/start", { camera_id: camId });
  if (res.ok) {
    const mjpeg = document.getElementById("mjpegStream");
    document.getElementById("browserAnnotatedImg").hidden = true;
    document.getElementById("videoPlaceholder").style.display = "none";
    mjpeg.src = `/video_feed?t=${Date.now()}`;
    mjpeg.hidden = false;
  }
}

async function startBrowserCamera() {
  await apiPost("/api/camera/stop").catch(() => {});
  document.getElementById("mjpegStream").hidden = true;
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    document.getElementById("placeholderBadge").textContent = "UNSUPPORTED";
    document.getElementById("placeholderTitle").textContent = "Browser Camera Unavailable";
    document.getElementById("placeholderDetail").textContent = "This browser does not expose WebRTC camera access. Use Connect Camera or Open Video.";
    return;
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 }, audio: false });
    state.browserStream = stream;
    const vid = document.getElementById("browserVideoEl");
    vid.srcObject = stream;
    await vid.play();
    document.getElementById("videoPlaceholder").style.display = "none";
    document.getElementById("browserAnnotatedImg").hidden = false;

    const canvas = document.getElementById("browserCaptureCanvas");
    const ctx = canvas.getContext("2d");
    let busy = false;
    state.browserTimer = setInterval(async () => {
      if (busy || !state.browserStream || state.page !== "training") return;
      if (!vid.videoWidth) return;
      busy = true;
      try {
        canvas.width = vid.videoWidth;
        canvas.height = vid.videoHeight;
        ctx.drawImage(vid, 0, 0);
        const dataUrl = canvas.toDataURL("image/jpeg", 0.78);
        const resp = await apiPost("/api/process_frame", { image: dataUrl });
        if (resp.image) document.getElementById("browserAnnotatedImg").src = resp.image;
        if (resp.state) renderLiveState(resp.state);
      } catch (e) {
      } finally {
        busy = false;
      }
    }, 85);
  } catch (err) {
    document.getElementById("videoPlaceholder").style.display = "flex";
    document.getElementById("placeholderBadge").textContent = "PERMISSION NEEDED";
    document.getElementById("placeholderTitle").textContent = "Camera Permission Denied or Unavailable";
    document.getElementById("placeholderDetail").textContent = err.message || "Allow camera permission or upload a workout video file.";
  }
}

function stopBrowserCamera() {
  if (state.browserTimer) {
    clearInterval(state.browserTimer);
    state.browserTimer = null;
  }
  if (state.browserStream) {
    state.browserStream.getTracks().forEach((tr) => tr.stop());
    state.browserStream = null;
  }
}

function startStatePolling() {
  if (state.pollTimer) clearInterval(state.pollTimer);
  state.pollTimer = setInterval(async () => {
    if (state.page !== "training") return;
    try {
      const st = await apiGet("/api/state");
      renderLiveState(st);
    } catch (e) {}
  }, 350);
}

function launchTraining(code) {
  if (code) {
    state.selectedExCode = code;
    apiPost("/api/camera/settings", { exercise_type: code }).then(() => navigateTo("training"));
  } else {
    navigateTo("training");
  }
}

function openSummaryModal(summary) {
  state.pendingSummary = summary;
  document.getElementById("sumExerciseName").textContent = summary.exercise_name;
  document.getElementById("sumPrBanner").hidden = !(summary.is_new_session_pr || summary.is_new_daily_pr);

  const metrics = [
    ["Valid Repetitions", summary.reps, true],
    ["Incomplete Attempts", summary.incomplete_reps || 0, false],
    ["Duration", fmtTime(summary.duration_seconds), false],
    ["Avg Speed", summary.avg_rep_seconds != null ? `${summary.avg_rep_seconds.toFixed(1)} s/rep` : "N/A", false],
    ["Form Consistency", summary.form_consistency_score != null ? `${summary.form_consistency_score}%` : "Need 2+ reps", summary.form_consistency_score >= 80],
    ["Calories (Est.)", `~${(summary.estimated_calories || 0).toFixed(1)} kcal`, false],
  ];

  document.getElementById("sumKpiGrid").innerHTML = metrics.map(([lbl, val, hi]) => `
    <div class="recessed-tile">
      <div class="rail-label">${lbl}</div>
      <div style="font-size:1.25rem;font-weight:800;color:${hi ? "var(--accent)" : "var(--text-primary)"}">${val}</div>
    </div>`).join("");

  const strengths = (summary.strengths || []).map((s) => `<div style="color:var(--accent);">+ ${s}</div>`).join("");
  const imps = (summary.improvements || []).map((s) => `<div class="muted">- ${s}</div>`).join("");
  document.getElementById("sumInsights").innerHTML = `<strong>Measured Performance &amp; Areas for Improvement</strong>${strengths}${imps}`;
  document.getElementById("sumSaveBtn").disabled = !(summary.reps > 0 || summary.duration_seconds >= 3);
  document.getElementById("summaryModal").hidden = false;
}

/* 3. EXERCISE LIBRARY */
async function loadLibrary() {
  const res = await apiGet("/api/exercises");
  state.exercises = res.exercises || [];
  if (state.exercises.length && !state.exercises.some((e) => e.code === state.selectedExCode)) {
    state.selectedExCode = state.exercises[0].code;
  }
  renderLibraryGrid();
  renderLibraryDetail();
}

function renderLibraryGrid() {
  const query = (document.getElementById("librarySearch").value || "").trim().toLowerCase();
  const list = state.exercises.filter((ex) => {
    if (state.selectedCategory === "Custom" && ex.is_builtin) return false;
    if (!["All", "Custom"].includes(state.selectedCategory) && ex.category_en !== state.selectedCategory) return false;
    if (query) {
      const hay = [ex.name, ex.name_en, ex.name_zh, ...(ex.muscles || [])].join(" ").toLowerCase();
      if (!hay.includes(query)) return false;
    }
    return true;
  });

  const grid = document.getElementById("exerciseGrid");
  if (!list.length) {
    grid.innerHTML = `<div class="muted">No exercises match your filter.</div>`;
    return;
  }

  grid.innerHTML = list.map((ex) => `
    <div class="card ex-card ${ex.code === state.selectedExCode ? "selected" : ""}" onclick="selectLibraryExercise('${ex.code}')">
      <div class="card-header">
        <strong>${ex.name}</strong>
        <span class="pill-badge">${ex.difficulty}</span>
      </div>
      <div class="pose-svg-row">
        <div class="pose-svg-box">${renderPoseFigureSvg(ex.poses.start, ex.angle_point, false)}</div>
        <div style="text-align:center;color:var(--accent);font-weight:800;">→</div>
        <div class="pose-svg-box">${renderPoseFigureSvg(ex.poses.peak, ex.angle_point, true)}</div>
      </div>
      <div class="muted" style="font-size:0.8rem;">${(ex.muscles || []).slice(0, 3).join(" • ")}</div>
      <div class="card-header">
        <span style="color:var(--accent);font-size:0.8rem;font-weight:700;">${ex.category}</span>
        <div style="display:flex;gap:6px;">
          <button class="btn btn-small btn-secondary" onclick="event.stopPropagation();selectLibraryExercise('${ex.code}')">Details</button>
          <button class="btn btn-small btn-primary" onclick="event.stopPropagation();launchTraining('${ex.code}')">Train</button>
        </div>
      </div>
    </div>`).join("");
}

function selectLibraryExercise(code) {
  state.selectedExCode = code;
  renderLibraryGrid();
  renderLibraryDetail();
}

function renderLibraryDetail() {
  const ex = state.exercises.find((e) => e.code === state.selectedExCode);
  const card = document.getElementById("exerciseDetailCard");
  if (!ex) {
    card.innerHTML = "";
    return;
  }
  card.innerHTML = `
    <div class="eyebrow">${ex.category}</div>
    <h2 class="page-title">${ex.name}</h2>
    <div class="chip-row">
      <span class="pill-accent">${ex.difficulty}</span>
      <span class="pill-badge">${ex.down_angle}° – ${ex.up_angle}°</span>
      <span class="pill-badge">~${ex.kcal_per_rep.toFixed(2)} kcal (est.)</span>
    </div>
    <div class="pose-svg-row">
      <div class="pose-svg-box"><div class="pose-svg-tag">START</div>${renderPoseFigureSvg(ex.poses.start, ex.angle_point, false)}</div>
      <div style="text-align:center;color:var(--accent);font-weight:800;">→</div>
      <div class="pose-svg-box"><div class="pose-svg-tag target">TARGET</div>${renderPoseFigureSvg(ex.poses.peak, ex.angle_point, true)}</div>
    </div>
    <h3 class="section-title">Targeted Muscles</h3>
    <p class="muted">${(ex.muscles || []).join(", ")}</p>
    <h3 class="section-title">Execution Instructions</h3>
    <ol style="margin:0;padding-left:18px;display:flex;flex-direction:column;gap:4px;">
      ${(ex.instructions || []).map((s) => `<li>${s}</li>`).join("")}
    </ol>
    <h3 class="section-title">Form &amp; Camera Tips</h3>
    <ul style="margin:0;padding-left:18px;color:var(--text-secondary);">
      ${(ex.cues || []).map((c) => `<li>${c}</li>`).join("")}
      <li>Camera Tip: ${ex.camera_tip}</li>
    </ul>
    <button class="btn btn-primary full-width" onclick="launchTraining('${ex.code}')">Train This Exercise</button>
  `;
}

/* 4. WORKOUT HISTORY */
async function loadHistory() {
  const filterEx = document.getElementById("historyExerciseFilter").value || "";
  const data = await apiGet(`/api/history?range=${state.historyRange}&exercise=${encodeURIComponent(filterEx)}`);
  state.exercises = data.exercises || state.exercises;
  const exMap = Object.fromEntries(state.exercises.map((e) => [e.code, e.name]));

  const life = data.lifetime || {};
  document.getElementById("histTotalReps").textContent = (life.total_reps || 0).toLocaleString();
  document.getElementById("histActiveDays").textContent = life.active_days || 0;
  document.getElementById("histSessions").textContent = life.total_sessions || 0;
  document.getElementById("histDuration").textContent = life.total_duration_seconds > 0 ? fmtTime(life.total_duration_seconds) : "—";

  renderBarChart("historyTrendChart", data.trend || [], "No workout data in this window.");

  const sel = document.getElementById("historyExerciseFilter");
  const cur = sel.value;
  sel.innerHTML = `<option value="">All Exercises</option>` + state.exercises.map((e) => `<option value="${e.code}">${e.name}</option>`).join("");
  sel.value = cur;

  const tbody = document.getElementById("historyTableBody");
  tbody.innerHTML = (data.entries || []).map((item) => `
    <tr>
      <td>${item.timestamp}</td>
      <td><strong>${exMap[item.exercise_type] || item.exercise_type}</strong></td>
      <td style="color:var(--accent);font-weight:800;">${item.reps}</td>
      <td>${item.duration_seconds != null ? fmtTime(item.duration_seconds) : "—"}</td>
      <td>${item.avg_rep_seconds != null ? `${item.avg_rep_seconds.toFixed(1)} s/rep` : "—"}</td>
      <td>${item.form_consistency_score != null ? `${item.form_consistency_score}%` : "—"}</td>
      <td>~${item.estimated_calories.toFixed(1)} kcal</td>
    </tr>`).join("");

  const prs = data.personal_records || {};
  const prKeys = Object.keys(prs).sort((a, b) => (prs[b].total_reps || 0) - (prs[a].total_reps || 0));
  document.getElementById("prGrid").innerHTML = prKeys.map((code) => {
    const p = prs[code];
    return `
      <div class="card">
        <strong style="color:var(--accent);font-size:1.05rem;">${exMap[code] || code}</strong>
        <div>Total Volume: <strong>${(p.total_reps || 0).toLocaleString()} reps</strong> (${p.active_days} days)</div>
        <div style="color:var(--accent);font-weight:700;">Best Day: ${p.best_day_reps} reps ${p.best_day_date ? `(${p.best_day_date})` : ""}</div>
        <div class="muted">Best Session: ${p.best_session_reps > 0 ? `${p.best_session_reps} reps` : "—"} • Best Form: ${p.best_consistency != null ? `${p.best_consistency}%` : "—"}</div>
      </div>`;
  }).join("");

  // Monthly calendar
  const now = new Date();
  const y = now.getFullYear(), m = now.getMonth();
  const daysInMonth = new Date(y, m + 1, 0).getDate();
  const firstWd = (new Date(y, m, 1).getDay() + 6) % 7; // Mon=0
  const monthlyProgress = (data.monthly && data.monthly.daily_progress) || {};
  const activeDayNums = new Set(Object.keys(monthlyProgress).map((d) => Number(d.split("-")[2])));
  document.getElementById("calendarMonthTitle").textContent = now.toLocaleString("en-US", { month: "long", year: "numeric" });
  document.getElementById("calendarActiveDays").textContent = `${(data.monthly && data.monthly.days_worked_out) || 0} active days`;

  const wdLabels = state.language === "zh" ? ["一", "二", "三", "四", "五", "六", "日"] : ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  let calHtml = wdLabels.map((d) => `<div class="cal-head">${d}</div>`).join("");
  for (let i = 0; i < firstWd; i++) calHtml += `<div></div>`;
  for (let d = 1; d <= daysInMonth; d++) {
    calHtml += `<div class="cal-cell ${activeDayNums.has(d) ? "active" : ""}">${d}</div>`;
  }
  document.getElementById("monthCalendarGrid").innerHTML = calHtml;

  const totals = data.exercise_totals || {};
  document.getElementById("exerciseTotalsList").innerHTML = Object.keys(totals)
    .sort((a, b) => totals[b].total_reps - totals[a].total_reps)
    .map((code) => {
      const it = totals[code];
      return `
        <div class="recessed-tile history-item-row">
          <strong>${exMap[code] || code}</strong>
          <span style="color:var(--accent);font-weight:800;">${it.total_reps.toLocaleString()} reps</span>
          <span class="muted">${it.active_days} days</span>
          <span class="muted">${it.avg_consistency != null ? `${it.avg_consistency}% avg form` : "—"}</span>
        </div>`;
    }).join("");
}

/* 5. PROFILE & SETTINGS */
async function loadSettings() {
  const data = await apiGet("/api/profile");
  const p = data.profile || {};
  const goals = (data.goals && data.goals.daily) || {};
  const weekly = (data.goals && data.goals.weekly && data.goals.weekly.total_workouts) || 5;
  state.exercises = data.exercises || state.exercises;

  document.getElementById("setDisplayName").value = p.display_name || "Athlete";
  document.getElementById("setFitnessGoal").value = p.fitness_goal || "General Fitness";
  document.getElementById("setUnits").value = p.units || "metric";
  const kg = Number(p.body_weight_kg || 70);
  document.getElementById("setBodyWeight").value = p.units === "imperial" ? (kg * 2.20462).toFixed(1) : kg.toFixed(1);
  document.getElementById("setWeeklyDays").value = p.training_frequency_days || weekly;
  document.getElementById("setThemeAccent").value = p.theme_accent || "lime";
  document.getElementById("setLanguage").value = p.language || state.language;
  document.getElementById("setSoundEffects").checked = Boolean(p.sound_effects ?? true);
  document.getElementById("setVoiceGuidance").checked = Boolean(p.voice_guidance ?? true);
  document.getElementById("setCameraId").value = String(p.camera_id ?? 0);
  document.getElementById("setModelMode").value = p.model_mode || "balanced";
  document.getElementById("setMirrorMode").checked = Boolean(p.mirror_mode ?? true);
  document.getElementById("setShowSkeleton").checked = Boolean(p.show_skeleton ?? true);
  document.getElementById("setRotationMode").checked = Boolean(p.rotation_mode ?? false);
  const gpuEl = document.getElementById("setGpuMode");
  gpuEl.disabled = !data.gpu_available;
  gpuEl.checked = Boolean(data.gpu_available && p.device === "cuda");

  const prefSet = new Set(p.preferred_exercises || []);
  document.getElementById("setPreferredExercises").innerHTML = state.exercises.map((e) => `
    <label class="switch-row"><input type="checkbox" class="pref-ex-chk" value="${e.code}" ${prefSet.has(e.code) ? "checked" : ""} /> <span>${e.name}</span></label>
  `).join("");

  document.getElementById("setDailyGoalsGrid").innerHTML = state.exercises.map((e) => `
    <label>${e.name} <input type="number" class="daily-goal-input" data-code="${e.code}" min="0" max="500" step="5" value="${goals[e.code] ?? 0}" /></label>
  `).join("");
}

async function saveSettings() {
  const units = document.getElementById("setUnits").value;
  const rawWeight = Number(document.getElementById("setBodyWeight").value || 70);
  const body_weight_kg = units === "imperial" ? Number((rawWeight / 2.20462).toFixed(1)) : Number(rawWeight.toFixed(1));
  const preferred_exercises = Array.from(document.querySelectorAll(".pref-ex-chk:checked")).map((c) => c.value);
  const daily_goals = {};
  document.querySelectorAll(".daily-goal-input").forEach((inp) => {
    daily_goals[inp.dataset.code] = Number(inp.value || 0);
  });

  const profile = {
    display_name: document.getElementById("setDisplayName").value.trim() || "Athlete",
    fitness_goal: document.getElementById("setFitnessGoal").value,
    units,
    body_weight_kg,
    training_frequency_days: Number(document.getElementById("setWeeklyDays").value || 5),
    preferred_exercises,
    theme_accent: document.getElementById("setThemeAccent").value,
    language: document.getElementById("setLanguage").value,
    sound_effects: document.getElementById("setSoundEffects").checked,
    voice_guidance: document.getElementById("setVoiceGuidance").checked,
    camera_id: Number(document.getElementById("setCameraId").value || 0),
    model_mode: document.getElementById("setModelMode").value,
    mirror_mode: document.getElementById("setMirrorMode").checked,
    show_skeleton: document.getElementById("setShowSkeleton").checked,
    rotation_mode: document.getElementById("setRotationMode").checked,
    device: document.getElementById("setGpuMode").checked ? "cuda" : "cpu",
  };

  const res = await apiPost("/api/profile", {
    profile,
    daily_goals,
    weekly_days: profile.training_frequency_days,
  });
  state.language = res.language || profile.language;
  document.body.setAttribute("data-accent", profile.theme_accent);
  document.getElementById("settingsSavedNote").textContent = state.language === "zh" ? "已保存" : "Saved";
  setTimeout(() => { document.getElementById("settingsSavedNote").textContent = ""; }, 2200);
  applyTranslations();
  await loadDashboard();
}

/* Event Bindings */
document.addEventListener("DOMContentLoaded", async () => {
  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => navigateTo(btn.dataset.page));
  });
  document.querySelectorAll("[data-nav]").forEach((btn) => {
    btn.addEventListener("click", () => navigateTo(btn.dataset.nav));
  });
  document.getElementById("dashStartBtn").addEventListener("click", () => launchTraining(""));

  document.getElementById("langToggleBtn").addEventListener("click", async () => {
    const next = state.language === "en" ? "zh" : "en";
    await apiPost("/api/profile", { profile: { language: next } });
    state.language = next;
    applyTranslations();
    navigateTo(state.page);
  });

  // Modals
  document.getElementById("aboutBtn").addEventListener("click", () => { document.getElementById("aboutModal").hidden = false; });
  document.getElementById("aboutCloseBtn").addEventListener("click", () => { document.getElementById("aboutModal").hidden = true; });

  // Live training controls
  document.getElementById("connectCamBtn").addEventListener("click", connectHostCamera);
  document.getElementById("placeholderRetryBtn").addEventListener("click", connectHostCamera);
  document.getElementById("browserCamBtn").addEventListener("click", startBrowserCamera);
  document.getElementById("placeholderBrowserBtn").addEventListener("click", startBrowserCamera);

  document.getElementById("videoFileInput").addEventListener("change", async (ev) => {
    const file = ev.target.files[0];
    if (!file) return;
    stopBrowserCamera();
    const res = await fetch("/api/camera/upload_video", {
      method: "POST",
      headers: { "X-Filename": file.name },
      body: file,
    });
    const out = await res.json();
    if (out.ok) {
      document.getElementById("videoPlaceholder").style.display = "none";
      document.getElementById("browserAnnotatedImg").hidden = true;
      const mjpeg = document.getElementById("mjpegStream");
      mjpeg.src = `/video_feed?t=${Date.now()}`;
      mjpeg.hidden = false;
    }
  });

  document.getElementById("startSessionBtn").addEventListener("click", async () => renderLiveState(await apiPost("/api/session/start")));
  document.getElementById("pauseSessionBtn").addEventListener("click", async () => renderLiveState(await apiPost("/api/session/pause")));
  document.getElementById("stopSessionBtn").addEventListener("click", async () => {
    const sum = await apiPost("/api/session/stop");
    openSummaryModal(sum);
  });
  document.getElementById("incRepBtn").addEventListener("click", async () => renderLiveState(await apiPost("/api/session/adjust", { delta: 1 })));
  document.getElementById("decRepBtn").addEventListener("click", async () => renderLiveState(await apiPost("/api/session/adjust", { delta: -1 })));
  document.getElementById("resetRepBtn").addEventListener("click", async () => renderLiveState(await apiPost("/api/session/reset")));
  document.getElementById("saveSetBtn").addEventListener("click", async () => {
    const res = await apiPost("/api/session/save");
    if (res.state) renderLiveState(res.state);
    if (state.soundEffects) sounds.succeed.play().catch(() => {});
  });

  document.getElementById("sumDiscardBtn").addEventListener("click", async () => {
    document.getElementById("summaryModal").hidden = true;
    renderLiveState(await apiPost("/api/session/reset"));
  });
  document.getElementById("sumSaveBtn").addEventListener("click", async () => {
    const res = await apiPost("/api/session/save", state.pendingSummary);
    document.getElementById("summaryModal").hidden = true;
    if (res.state) renderLiveState(res.state);
    if (state.soundEffects) sounds.succeed.play().catch(() => {});
  });

  const pushCamSetting = async (patch) => syncTrainingControls(await apiPost("/api/camera/settings", patch));
  document.getElementById("trainExerciseSelect").addEventListener("change", (e) => pushCamSetting({ exercise_type: e.target.value }));
  document.getElementById("trainModelSelect").addEventListener("change", (e) => pushCamSetting({ model_mode: e.target.value }));
  document.getElementById("trainCameraSelect").addEventListener("change", (e) => pushCamSetting({ camera_id: Number(e.target.value) }));
  document.getElementById("toggleSkeleton").addEventListener("change", (e) => pushCamSetting({ show_skeleton: e.target.checked }));
  document.getElementById("toggleMirror").addEventListener("change", (e) => pushCamSetting({ mirror_mode: e.target.checked }));
  document.getElementById("toggleRotate").addEventListener("change", (e) => pushCamSetting({ rotation_mode: e.target.checked }));
  document.getElementById("toggleVoice").addEventListener("change", (e) => pushCamSetting({ voice_guidance: e.target.checked }));
  document.getElementById("toggleGpu").addEventListener("change", (e) => pushCamSetting({ device: e.target.checked ? "cuda" : "cpu" }));

  // Library filters & Custom exercise modal
  document.getElementById("librarySearch").addEventListener("input", renderLibraryGrid);
  document.querySelectorAll("#categoryChips .chip").forEach((ch) => {
    ch.addEventListener("click", () => {
      state.selectedCategory = ch.dataset.cat;
      document.querySelectorAll("#categoryChips .chip").forEach((c) => c.classList.toggle("active", c === ch));
      renderLibraryGrid();
    });
  });
  document.getElementById("openCustomModalBtn").addEventListener("click", () => { document.getElementById("customExModal").hidden = false; });
  document.getElementById("custCancelBtn").addEventListener("click", () => { document.getElementById("customExModal").hidden = true; });
  document.getElementById("custSaveBtn").addEventListener("click", async () => {
    const presetMap = {
      arm: [[5, 7, 9], [6, 8, 10]],
      shoulder: [[11, 5, 7], [12, 6, 8]],
      leg: [[11, 13, 15], [12, 14, 16]],
      torso: [[5, 11, 15], [6, 12, 16]],
    };
    const [left_keypoints, right_keypoints] = presetMap[document.getElementById("custJointPreset").value] || presetMap.arm;
    const res = await apiPost("/api/exercises/custom", {
      code: document.getElementById("custCode").value,
      name_en: document.getElementById("custNameEn").value,
      name_zh: document.getElementById("custNameZh").value,
      down_angle: Number(document.getElementById("custDown").value),
      up_angle: Number(document.getElementById("custUp").value),
      left_keypoints,
      right_keypoints,
      is_leg_exercise: document.getElementById("custIsLeg").checked,
    });
    if (res.ok) {
      document.getElementById("customExModal").hidden = true;
      state.selectedExCode = res.code;
      await loadLibrary();
    } else {
      alert(res.error || "Failed to save exercise");
    }
  });

  // History tabs & filters
  document.querySelectorAll(".tab-btn").forEach((tb) => {
    tb.addEventListener("click", () => {
      const target = tb.dataset.tab;
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.toggle("active", b === tb));
      document.querySelectorAll(".tab-pane").forEach((p) => p.classList.toggle("active", p.id === `tab-${target}`));
    });
  });
  document.querySelectorAll("#historyRangeChips .chip").forEach((ch) => {
    ch.addEventListener("click", () => {
      state.historyRange = ch.dataset.range;
      document.querySelectorAll("#historyRangeChips .chip").forEach((c) => c.classList.toggle("active", c === ch));
      loadHistory();
    });
  });
  document.getElementById("historyExerciseFilter").addEventListener("change", loadHistory);

  // Settings
  document.getElementById("saveSettingsBtn").addEventListener("click", saveSettings);
  document.getElementById("testVoiceBtn").addEventListener("click", () => apiPost("/api/voice/test"));

  // Initial load
  await loadDashboard();
  applyTranslations();
});

