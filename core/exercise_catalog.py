"""Exercise catalog combining data/exercises.json with FormFit AI metadata."""

import json
import os
import sys


def get_exercises_file_path():
    """Return path to data/exercises.json in development or frozen builds."""
    if getattr(sys, "frozen", False):
        exe_dir = os.path.dirname(sys.executable)
        external_file = os.path.join(exe_dir, "data", "exercises.json")
        if os.path.exists(external_file):
            return external_file
        base_path = getattr(sys, "_MEIPASS", exe_dir)
        return os.path.join(base_path, "data", "exercises.json")
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, "data", "exercises.json")


# Compact normalized COCO-17 pose templates for crisp vector anatomical previews
# Coordinates are (x, y) in [0.0..1.0], only primary body joints 0..16 needed.
def _make_pose(nose, l_sh, r_sh, l_el, r_el, l_wr, r_wr, l_hip, r_hip, l_kn, r_kn, l_an, r_an):
    pts = [(0.5, 0.2)] * 17
    pts[0] = nose
    pts[1] = (nose[0] - 0.02, nose[1] - 0.015)
    pts[2] = (nose[0] + 0.02, nose[1] - 0.015)
    pts[3] = (nose[0] - 0.035, nose[1])
    pts[4] = (nose[0] + 0.035, nose[1])
    pts[5], pts[6] = l_sh, r_sh
    pts[7], pts[8] = l_el, r_el
    pts[9], pts[10] = l_wr, r_wr
    pts[11], pts[12] = l_hip, r_hip
    pts[13], pts[14] = l_kn, r_kn
    pts[15], pts[16] = l_an, r_an
    return pts


DEFAULT_METADATA = {
    "squat": {
        "category": "Lower Body",
        "category_zh": "下肢训练",
        "difficulty": "Beginner",
        "difficulty_zh": "初级",
        "muscles_en": ["Quadriceps", "Glutes", "Hamstrings", "Core"],
        "muscles_zh": ["股四头肌", "臀大肌", "腘绳肌", "核心"],
        "kcal_per_rep": 0.35,
        "met": 5.0,
        "camera_tip_en": "Stand front-45° or side-on so hips, knees, and ankles remain visible.",
        "camera_tip_zh": "建议侧身45°或正对镜头，确保髋、膝、踝关节完整入镜。",
        "instructions_en": [
            "Stand with feet shoulder-width apart and chest tall.",
            "Brace your core and send your hips back while bending knees.",
            "Lower until knee angle drops below 110°, keeping knees tracking over toes.",
            "Drive through mid-foot and heels to return to a tall standing position."
        ],
        "instructions_zh": [
            "双脚与肩同宽站立，挺胸收腹。",
            "屈髋向后坐并顺势屈膝下蹲。",
            "下蹲至膝角低于110°，保持膝盖与脚尖方向一致。",
            "双脚发力蹬地起身，回到直立姿态。"
        ],
        "cues_en": [
            "Avoid letting knees collapse inward.",
            "Keep your torso stable and heels planted."
        ],
        "cues_zh": [
            "避免膝盖内扣。",
            "保持躯干稳定，脚跟踩实地面。"
        ],
        "poses": {
            "start": _make_pose((0.50, 0.14), (0.41, 0.28), (0.59, 0.28), (0.37, 0.42), (0.63, 0.42), (0.37, 0.54), (0.63, 0.54), (0.43, 0.52), (0.57, 0.52), (0.42, 0.72), (0.58, 0.72), (0.42, 0.90), (0.58, 0.90)),
            "peak": _make_pose((0.46, 0.32), (0.40, 0.44), (0.55, 0.44), (0.32, 0.48), (0.48, 0.48), (0.24, 0.46), (0.40, 0.46), (0.53, 0.66), (0.63, 0.66), (0.37, 0.70), (0.46, 0.70), (0.42, 0.90), (0.58, 0.90)),
        },
    },
    "pushup": {
        "category": "Upper Body",
        "category_zh": "上肢训练",
        "difficulty": "Intermediate",
        "difficulty_zh": "中级",
        "muscles_en": ["Chest", "Triceps", "Front Deltoids", "Core"],
        "muscles_zh": ["胸大肌", "肱三头肌", "三角肌前束", "核心"],
        "kcal_per_rep": 0.38,
        "met": 4.8,
        "camera_tip_en": "Place camera to your side at floor level so shoulder, elbow, wrist, and hip align clearly.",
        "camera_tip_zh": "将摄像头置于侧面低位，清晰捕捉肩、肘、腕与髋部连线。",
        "instructions_en": [
            "Start in a high plank with hands slightly wider than shoulders.",
            "Keep your body in a straight line from shoulders through ankles.",
            "Lower your chest smoothly until elbow angle reaches below 130°.",
            "Press through your palms to fully extend arms without sagging hips."
        ],
        "instructions_zh": [
            "俯卧撑准备姿势，双手略宽于肩支撑地面。",
            "保持肩、髋、踝呈一条直线。",
            "屈肘控制身体下降，肘角小于130°。",
            "发力推起至双臂伸直，避免塌腰。"
        ],
        "cues_en": [
            "Keep hips level; avoid sagging or piking.",
            "Keep elbows angled ~45° back rather than flared wide."
        ],
        "cues_zh": [
            "核心收紧，避免塌腰或撅臀。",
            "大臂与躯干呈约45°夹角，不要过度外展。"
        ],
        "poses": {
            "start": _make_pose((0.20, 0.35), (0.29, 0.42), (0.32, 0.42), (0.28, 0.58), (0.32, 0.58), (0.27, 0.75), (0.31, 0.75), (0.54, 0.55), (0.56, 0.55), (0.70, 0.66), (0.72, 0.66), (0.86, 0.76), (0.87, 0.76)),
            "peak": _make_pose((0.18, 0.58), (0.27, 0.62), (0.31, 0.62), (0.35, 0.56), (0.38, 0.56), (0.28, 0.76), (0.32, 0.76), (0.54, 0.67), (0.56, 0.67), (0.70, 0.72), (0.72, 0.72), (0.86, 0.77), (0.87, 0.77)),
        },
    },
    "situp": {
        "category": "Core",
        "category_zh": "核心训练",
        "difficulty": "Beginner",
        "difficulty_zh": "初级",
        "muscles_en": ["Rectus Abdominis", "Hip Flexors", "Core"],
        "muscles_zh": ["腹直肌", "髂腰肌", "核心"],
        "kcal_per_rep": 0.26,
        "met": 3.8,
        "camera_tip_en": "Position camera to your side showing head, shoulders, hips, knees, and ankles.",
        "camera_tip_zh": "侧面拍摄，确保头、肩、髋、膝、踝全部在画面中。",
        "instructions_en": [
            "Lie on your back with knees bent and feet anchored flat.",
            "Cross arms over chest or place fingertips lightly beside ears.",
            "Curl torso upward smoothly toward your knees.",
            "Lower under control back to the mat between repetitions."
        ],
        "instructions_zh": [
            "仰卧屈膝，双脚平放踩稳地面。",
            "双手交叉置于胸前或轻扶耳侧。",
            "腹部发力卷起上半身靠近膝盖。",
            "有控制地回落至地面，避免借力猛甩。"
        ],
        "cues_en": [
            "Lead with your chest rather than pulling your neck.",
            "Control the lowering phase smoothly."
        ],
        "cues_zh": [
            "用腹部发力带动胸腔起身，不要拉扯颈部。",
            "慢速控制回落过程。"
        ],
        "poses": {
            "start": _make_pose((0.18, 0.72), (0.28, 0.74), (0.30, 0.74), (0.30, 0.66), (0.33, 0.66), (0.26, 0.64), (0.28, 0.64), (0.52, 0.76), (0.54, 0.76), (0.68, 0.55), (0.70, 0.55), (0.82, 0.78), (0.84, 0.78)),
            "peak": _make_pose((0.46, 0.36), (0.43, 0.48), (0.46, 0.48), (0.52, 0.46), (0.55, 0.46), (0.48, 0.40), (0.50, 0.40), (0.53, 0.75), (0.55, 0.75), (0.68, 0.55), (0.70, 0.55), (0.82, 0.78), (0.84, 0.78)),
        },
    },
    "bicep_curl": {
        "category": "Upper Body",
        "category_zh": "上肢训练",
        "difficulty": "Beginner",
        "difficulty_zh": "初级",
        "muscles_en": ["Biceps", "Brachialis", "Forearms"],
        "muscles_zh": ["肱二头肌", "肱肌", "前臂"],
        "kcal_per_rep": 0.18,
        "met": 3.5,
        "camera_tip_en": "Face camera directly or at 30° so shoulders, elbows, and wrists stay unobstructed.",
        "camera_tip_zh": "正面或斜30°面对镜头，保证肩、肘、腕全程无遮挡。",
        "instructions_en": [
            "Stand upright holding dumbbells with arms extended (>160°).",
            "Keep upper arms pinned close to your sides.",
            "Curl weights smoothly until elbow angle goes below 60°.",
            "Lower steadily back to full arm extension."
        ],
        "instructions_zh": [
            "直立手持哑铃，双臂自然下垂伸展（>160°）。",
            "大臂贴紧躯干两侧保持固定。",
            "向上弯举至肘角小于60°，感受肱二头肌收缩。",
            "有控制地缓慢下放回到起始位置。"
        ],
        "cues_en": [
            "Keep your torso still without swinging your back.",
            "Complete full extension at the bottom."
        ],
        "cues_zh": [
            "保持躯干稳定，不要借助腰部晃动甩起。",
            "每次动作底部充分伸展手臂。"
        ],
        "poses": {
            "start": _make_pose((0.50, 0.14), (0.39, 0.28), (0.61, 0.28), (0.36, 0.44), (0.64, 0.44), (0.35, 0.58), (0.65, 0.58), (0.43, 0.52), (0.57, 0.52), (0.43, 0.72), (0.57, 0.72), (0.43, 0.90), (0.57, 0.90)),
            "peak": _make_pose((0.50, 0.14), (0.39, 0.28), (0.61, 0.28), (0.37, 0.44), (0.63, 0.44), (0.40, 0.30), (0.60, 0.30), (0.43, 0.52), (0.57, 0.52), (0.43, 0.72), (0.57, 0.72), (0.43, 0.90), (0.57, 0.90)),
        },
    },
    "lateral_raise": {
        "category": "Upper Body",
        "category_zh": "上肢训练",
        "difficulty": "Beginner",
        "difficulty_zh": "初级",
        "muscles_en": ["Lateral Deltoids", "Upper Traps", "Core"],
        "muscles_zh": ["三角肌中束", "斜方肌上束", "核心"],
        "kcal_per_rep": 0.18,
        "met": 3.5,
        "camera_tip_en": "Face camera directly with space on both sides for full arm span.",
        "camera_tip_zh": "正对镜头站立，左右预留充足空间以容纳双臂侧平举轨迹。",
        "instructions_en": [
            "Stand tall with arms resting at your sides (<30° shoulder angle).",
            "Maintain a slight soft bend in the elbows.",
            "Raise both arms laterally to shoulder height (>80°).",
            "Lower smoothly under control without dropping weight."
        ],
        "instructions_zh": [
            "直立准备，双臂自然垂于身体两侧（肩角<30°）。",
            "肘关节保持微屈固定。",
            "向两侧平举手臂至与肩同高（>80°）。",
            "慢速控制下放回到体侧。"
        ],
        "cues_en": [
            "Avoid shrugging shoulders toward your ears.",
            "Raise both arms symmetrically."
        ],
        "cues_zh": [
            "避免耸肩借力，沉肩发力。",
            "保持左右手臂举起高度对称。"
        ],
        "poses": {
            "start": _make_pose((0.50, 0.14), (0.39, 0.28), (0.61, 0.28), (0.36, 0.43), (0.64, 0.43), (0.35, 0.57), (0.65, 0.57), (0.43, 0.52), (0.57, 0.52), (0.43, 0.72), (0.57, 0.72), (0.43, 0.90), (0.57, 0.90)),
            "peak": _make_pose((0.50, 0.14), (0.39, 0.28), (0.61, 0.28), (0.24, 0.27), (0.76, 0.27), (0.12, 0.27), (0.88, 0.27), (0.43, 0.52), (0.57, 0.52), (0.43, 0.72), (0.57, 0.72), (0.43, 0.90), (0.57, 0.90)),
        },
    },
    "overhead_press": {
        "category": "Upper Body",
        "category_zh": "上肢训练",
        "difficulty": "Intermediate",
        "difficulty_zh": "中级",
        "muscles_en": ["Shoulders", "Triceps", "Upper Chest", "Core"],
        "muscles_zh": ["三角肌", "肱三头肌", "上胸", "核心"],
        "kcal_per_rep": 0.28,
        "met": 4.2,
        "camera_tip_en": "Face camera straight on with room above your head for full overhead lockout.",
        "camera_tip_zh": "正对镜头，头顶上方留出充足空间以追踪举过头顶的全程轨迹。",
        "instructions_en": [
            "Start with weights at shoulder level and elbows below wrists.",
            "Brace core and glutes to keep your spine neutral.",
            "Press evenly overhead past 150° shoulder angle.",
            "Lower smoothly back down below 100° to complete the rep."
        ],
        "instructions_zh": [
            "起始位将器械置于肩部高度，肘部位于腕部下方。",
            "收紧核心与臀部，保持脊柱中立。",
            "双臂均匀发力向上推举过头顶（肩角>150°）。",
            "有控制地回落至肩角低于100°完成一次动作。"
        ],
        "cues_en": [
            "Keep ribs down and avoid leaning your torso backward.",
            "Press both arms at the same tempo."
        ],
        "cues_zh": [
            "核心稳定，避免过度仰腰借力。",
            "保持双臂同步上升与回落。"
        ],
        "poses": {
            "start": _make_pose((0.50, 0.16), (0.39, 0.29), (0.61, 0.29), (0.30, 0.36), (0.70, 0.36), (0.31, 0.22), (0.69, 0.22), (0.43, 0.54), (0.57, 0.54), (0.43, 0.73), (0.57, 0.73), (0.43, 0.90), (0.57, 0.90)),
            "peak": _make_pose((0.50, 0.16), (0.40, 0.29), (0.60, 0.29), (0.37, 0.17), (0.63, 0.17), (0.39, 0.06), (0.61, 0.06), (0.43, 0.54), (0.57, 0.54), (0.43, 0.73), (0.57, 0.73), (0.43, 0.90), (0.57, 0.90)),
        },
    },
    "leg_raise": {
        "category": "Lower Body",
        "category_zh": "下肢训练",
        "difficulty": "Beginner",
        "difficulty_zh": "初级",
        "muscles_en": ["Hip Flexors", "Lower Abs", "Quads"],
        "muscles_zh": ["髂腰肌", "下腹", "股四头肌"],
        "kcal_per_rep": 0.20,
        "met": 3.5,
        "camera_tip_en": "Capture from side or 45° so shoulder, hip, and ankle angles stay clearly separated.",
        "camera_tip_zh": "建议侧面或45°机位拍摄，清晰追踪肩、髋、踝夹角变化。",
        "instructions_en": [
            "Stand or lie tall with legs straight (>160° hip angle).",
            "Engage your core to stabilize your pelvis.",
            "Lift one straight leg forward/up until hip angle drops below 130°.",
            "Lower back smoothly under control; repeat per leg."
        ],
        "instructions_zh": [
            "准备姿势保持双腿伸直（髋角>160°）。",
            "收紧核心稳定骨盆。",
            "伸直单腿向上抬起至髋角低于130°。",
            "缓慢下放回位，双腿交替或单侧完成。"
        ],
        "cues_en": [
            "Avoid swinging your upper torso back for momentum.",
            "Control both the lift and descent."
        ],
        "cues_zh": [
            "避免上半身大幅后仰甩腿借力。",
            "抬起与下放全程保持控制。"
        ],
        "poses": {
            "start": _make_pose((0.50, 0.14), (0.41, 0.28), (0.59, 0.28), (0.37, 0.42), (0.63, 0.42), (0.37, 0.54), (0.63, 0.54), (0.44, 0.52), (0.56, 0.52), (0.44, 0.72), (0.56, 0.72), (0.44, 0.90), (0.56, 0.90)),
            "peak": _make_pose((0.50, 0.14), (0.41, 0.28), (0.59, 0.28), (0.37, 0.42), (0.63, 0.42), (0.37, 0.54), (0.63, 0.54), (0.44, 0.52), (0.56, 0.52), (0.44, 0.72), (0.71, 0.56), (0.44, 0.90), (0.86, 0.56)),
        },
    },
    "knee_raise": {
        "category": "Core",
        "category_zh": "核心训练",
        "difficulty": "Beginner",
        "difficulty_zh": "初级",
        "muscles_en": ["Lower Abs", "Hip Flexors", "Balance"],
        "muscles_zh": ["下腹", "髂腰肌", "平衡稳定性"],
        "kcal_per_rep": 0.22,
        "met": 3.8,
        "camera_tip_en": "Front-45° or side angle gives clearest knee-bend detection.",
        "camera_tip_zh": "侧面或前侧45°视角最易识别抬膝弯角变化。",
        "instructions_en": [
            "Stand tall with feet hip-width apart and posture upright.",
            "Brace your core and drive one knee up past hip crease.",
            "Fold knee past 110° while staying tall on the standing leg.",
            "Place foot down softly and alternate or repeat."
        ],
        "instructions_zh": [
            "直立站好，双脚与髋同宽，保持抬头挺胸。",
            "收紧核心，单侧屈膝上抬至髋部高度。",
            "膝关节弯曲小于110°，支撑腿保持稳定。",
            "轻稳落地回位，左右交替进行。"
        ],
        "cues_en": [
            "Stay upright—don't round forward to meet your knee.",
            "Keep your standing knee slightly soft."
        ],
        "cues_zh": [
            "保持上身直立，不要弯腰去凑膝盖。",
            "支撑腿微屈保持稳定。"
        ],
        "poses": {
            "start": _make_pose((0.50, 0.14), (0.41, 0.28), (0.59, 0.28), (0.37, 0.42), (0.63, 0.42), (0.37, 0.54), (0.63, 0.54), (0.44, 0.52), (0.56, 0.52), (0.44, 0.72), (0.56, 0.72), (0.44, 0.90), (0.56, 0.90)),
            "peak": _make_pose((0.50, 0.14), (0.41, 0.28), (0.59, 0.28), (0.37, 0.42), (0.63, 0.42), (0.37, 0.54), (0.63, 0.54), (0.44, 0.52), (0.56, 0.52), (0.44, 0.72), (0.68, 0.50), (0.44, 0.90), (0.64, 0.70)),
        },
    },
    "knee_press": {
        "category": "Lower Body",
        "category_zh": "下肢训练",
        "difficulty": "Beginner",
        "difficulty_zh": "初级",
        "muscles_en": ["Quadriceps", "Hip Stabilizers", "Glutes"],
        "muscles_zh": ["股四头肌", "髋关节稳定肌", "臀肌"],
        "kcal_per_rep": 0.18,
        "met": 3.2,
        "camera_tip_en": "Side or 45° framing works best to monitor knee flexion and extension.",
        "camera_tip_zh": "建议使用侧面或45°角机位以清晰测量膝角屈伸。",
        "instructions_en": [
            "Set your stance comfortably with knee straight (>160°).",
            "Bend and press the target knee deliberately past 110°.",
            "Hold briefly at the bottom with steady balance.",
            "Extend back smoothly to complete the repetition."
        ],
        "instructions_zh": [
            "稳定站姿或支撑姿，起始腿部保持伸直（>160°）。",
            "有控制地屈膝下压至膝角小于110°。",
            "在底部短暂停顿保持平衡。",
            "平稳伸直腿部完成一次动作。"
        ],
        "cues_en": [
            "Move smoothly without locking out forcefully.",
            "Keep hip and knee aligned."
        ],
        "cues_zh": [
            "动作平稳连贯，避免膝关节猛烈锁死。",
            "保持髋膝在一条力线上。"
        ],
        "poses": {
            "start": _make_pose((0.50, 0.14), (0.41, 0.28), (0.59, 0.28), (0.37, 0.42), (0.63, 0.42), (0.37, 0.54), (0.63, 0.54), (0.44, 0.52), (0.56, 0.52), (0.44, 0.72), (0.56, 0.72), (0.44, 0.90), (0.56, 0.90)),
            "peak": _make_pose((0.50, 0.19), (0.41, 0.32), (0.59, 0.32), (0.37, 0.45), (0.63, 0.45), (0.37, 0.56), (0.63, 0.56), (0.44, 0.55), (0.56, 0.55), (0.34, 0.68), (0.57, 0.72), (0.42, 0.90), (0.57, 0.90)),
        },
    },
    "crunch": {
        "category": "Core",
        "category_zh": "核心训练",
        "difficulty": "Beginner",
        "difficulty_zh": "初级",
        "muscles_en": ["Upper Abs", "Rectus Abdominis"],
        "muscles_zh": ["上腹肌", "腹直肌"],
        "kcal_per_rep": 0.20,
        "met": 3.5,
        "camera_tip_en": "Side-view mat placement gives clearest torso flexion tracking.",
        "camera_tip_zh": "垫上动作请采用侧面机位，确保肩-髋-踝角度可识别。",
        "instructions_en": [
            "Lie back with knees bent and lower back pressed into the mat.",
            "Engage your upper abs to lift shoulder blades off the floor.",
            "Flex torso angle below 150° with a controlled pause.",
            "Lower back smoothly past 170° without resting completely."
        ],
        "instructions_zh": [
            "仰卧屈膝，下背部轻贴垫面。",
            "腹肌收缩带动肩胛骨离开地面。",
            "躯干前屈至角度小于150°并短暂顶峰收缩。",
            "有控制地回落至170°以上。"
        ],
        "cues_en": [
            "Focus on curling ribs toward hips rather than lifting neck.",
            "Keep tempo slow and controlled."
        ],
        "cues_zh": [
            "注重肋骨向骨盆卷曲，不要用脖子借力。",
            "保持慢速且有节奏的呼吸。"
        ],
        "poses": {
            "start": _make_pose((0.18, 0.74), (0.28, 0.76), (0.30, 0.76), (0.26, 0.67), (0.28, 0.67), (0.22, 0.65), (0.24, 0.65), (0.52, 0.77), (0.54, 0.77), (0.68, 0.56), (0.70, 0.56), (0.82, 0.78), (0.84, 0.78)),
            "peak": _make_pose((0.30, 0.54), (0.35, 0.63), (0.37, 0.63), (0.43, 0.58), (0.45, 0.58), (0.38, 0.53), (0.40, 0.53), (0.52, 0.77), (0.54, 0.77), (0.68, 0.56), (0.70, 0.56), (0.82, 0.78), (0.84, 0.78)),
        },
    },
    "pullup": {
        "category": "Upper Body",
        "category_zh": "上肢训练",
        "difficulty": "Advanced",
        "difficulty_zh": "高级",
        "muscles_en": ["Latissimus Dorsi", "Biceps", "Upper Back", "Core"],
        "muscles_zh": ["背阔肌", "肱二头肌", "上背部", "核心"],
        "kcal_per_rep": 0.75,
        "met": 6.0,
        "camera_tip_en": "Frame from directly behind or front so arms and elbows remain clear from top to bottom.",
        "camera_tip_zh": "正后方或正前方机位，保证悬挂与拉起全程手臂清晰可见。",
        "instructions_en": [
            "Hang from the bar with overhand grip and extended arms (>140°).",
            "Depress shoulders and pull elbows down toward your ribs.",
            "Pull until chin clears bar height (elbow angle <70°).",
            "Lower smoothly under full control back to dead hang."
        ],
        "instructions_zh": [
            "正握单杠悬挂，双臂充分伸展（肘角>140°）。",
            "沉肩启动，带动双肘向下往肋骨方向拉起。",
            "拉起至下巴过杠（肘角<70°）。",
            "有控制地慢速下放回到悬垂位。"
        ],
        "cues_en": [
            "Avoid kipping or swinging your legs for momentum.",
            "Keep shoulders pulled down away from ears."
        ],
        "cues_zh": [
            "避免大幅甩腿借力。",
            "全程保持沉肩发力，避免耸肩。"
        ],
        "poses": {
            "start": _make_pose((0.50, 0.25), (0.40, 0.36), (0.60, 0.36), (0.36, 0.22), (0.64, 0.22), (0.36, 0.08), (0.64, 0.08), (0.44, 0.58), (0.56, 0.58), (0.44, 0.75), (0.56, 0.75), (0.44, 0.91), (0.56, 0.91)),
            "peak": _make_pose((0.50, 0.08), (0.40, 0.18), (0.60, 0.18), (0.31, 0.23), (0.69, 0.23), (0.36, 0.08), (0.64, 0.08), (0.44, 0.42), (0.56, 0.42), (0.44, 0.60), (0.56, 0.60), (0.44, 0.77), (0.56, 0.77)),
        },
    },
}


class ExerciseCatalog:
    """Loads exercises from data/exercises.json and merges rich coaching/library metadata."""

    @staticmethod
    def load_raw_json():
        path = get_exercises_file_path()
        if not os.path.exists(path):
            return {"exercises": {}}
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and "exercises" in data:
                    return data
        except Exception as e:
            print(f"ExerciseCatalog failed reading {path}: {e}")
        return {"exercises": {}}

    @classmethod
    def get_all_exercises(cls, language="en"):
        """Return ordered dict-like list of enriched exercise dicts."""
        raw = cls.load_raw_json().get("exercises", {})
        items = []
        for code, cfg in raw.items():
            meta = DEFAULT_METADATA.get(code, {})
            name_en = cfg.get("name_en") or code.replace("_", " ").title()
            name_zh = cfg.get("name_zh") or name_en
            display_name = name_zh if language == "zh" else name_en

            # Optional inline overrides inside data/exercises.json remain supported
            category = cfg.get("category_zh" if language == "zh" else "category") or meta.get(
                "category_zh" if language == "zh" else "category",
                "自定义动作" if language == "zh" else "Custom",
            )
            difficulty = cfg.get("difficulty_zh" if language == "zh" else "difficulty") or meta.get(
                "difficulty_zh" if language == "zh" else "difficulty",
                "标准" if language == "zh" else "Intermediate",
            )
            muscles = cfg.get("muscles_zh" if language == "zh" else "muscles_en") or meta.get(
                "muscles_zh" if language == "zh" else "muscles_en",
                ["全身协调"] if language == "zh" else ["Full Body / Custom"],
            )
            instructions = cfg.get("instructions_zh" if language == "zh" else "instructions_en") or meta.get(
                "instructions_zh" if language == "zh" else "instructions_en",
                [
                    f"起始角度阈值: {cfg.get('up_angle', 160)}°，目标角度阈值: {cfg.get('down_angle', 100)}°。"
                    if language == "zh"
                    else f"Start at {cfg.get('up_angle', 160)}° and move smoothly past {cfg.get('down_angle', 100)}°."
                ],
            )
            cues = cfg.get("cues_zh" if language == "zh" else "cues_en") or meta.get(
                "cues_zh" if language == "zh" else "cues_en",
                ["保持核心收紧与动作匀速。"] if language == "zh" else ["Maintain controlled tempo and steady alignment."],
            )
            camera_tip = cfg.get("camera_tip_zh" if language == "zh" else "camera_tip_en") or meta.get(
                "camera_tip_zh" if language == "zh" else "camera_tip_en",
                "确保跟踪关节完整入镜。" if language == "zh" else "Keep all tracked joints fully inside the camera frame.",
            )

            items.append({
                "code": code,
                "name": display_name,
                "name_en": name_en,
                "name_zh": name_zh,
                "down_angle": cfg.get("down_angle", 100),
                "up_angle": cfg.get("up_angle", 160),
                "angle_direction": cfg.get("angle_direction") or (
                    "decreasing" if cfg.get("up_angle", 160) < cfg.get("down_angle", 100) else "increasing"
                ),
                "keypoints": cfg.get("keypoints", {}),
                "angle_point": cfg.get("angle_point", []),
                "is_leg_exercise": bool(cfg.get("is_leg_exercise", False)),
                "category": category,
                "category_en": cfg.get("category") or meta.get("category", "Custom"),
                "difficulty": difficulty,
                "difficulty_en": cfg.get("difficulty") or meta.get("difficulty", "Intermediate"),
                "muscles": muscles,
                "kcal_per_rep": float(cfg.get("kcal_per_rep", meta.get("kcal_per_rep", 0.25))),
                "met": float(cfg.get("met", meta.get("met", 4.0))),
                "instructions": instructions,
                "cues": cues,
                "camera_tip": camera_tip,
                "poses": meta.get("poses", DEFAULT_METADATA["squat"]["poses"]),
                "is_builtin": code in DEFAULT_METADATA,
            })
        return items

    @classmethod
    def get_exercise(cls, code, language="en"):
        for item in cls.get_all_exercises(language=language):
            if item["code"] == code:
                return item
        return None

    @classmethod
    def estimate_calories(cls, exercise_type, reps=0, duration_seconds=0, weight_kg=70.0):
        """Transparently estimate calories burned using duration MET when present, else rep factor."""
        weight_factor = max(35.0, float(weight_kg or 70.0)) / 70.0
        item = cls.get_exercise(exercise_type) or {}
        met = float(item.get("met", 4.0))
        kcal_per_rep = float(item.get("kcal_per_rep", 0.25))

        if duration_seconds and duration_seconds >= 10 and reps > 0:
            hours = float(duration_seconds) / 3600.0
            # Blend active MET burn with rep work so idle standing does not inflate calories
            met_est = met * (70.0 * weight_factor) * hours
            rep_est = reps * kcal_per_rep * weight_factor
            return round(max(rep_est * 0.7, min(met_est * 1.15, (met_est + rep_est) * 0.55)), 1)
        if reps > 0:
            return round(reps * kcal_per_rep * weight_factor, 1)
        return 0.0

    @classmethod
    def save_custom_exercise(cls, code, config_dict):
        """Persist a new or updated custom exercise into data/exercises.json."""
        clean_code = "".join(c if c.isalnum() or c == "_" else "_" for c in code.strip().lower()).strip("_")
        if not clean_code:
            raise ValueError("Exercise identifier cannot be empty.")

        path = get_exercises_file_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        raw = cls.load_raw_json()
        raw.setdefault("exercises", {})[clean_code] = config_dict
        with open(path, "w", encoding="utf-8") as f:
            json.dump(raw, f, ensure_ascii=False, indent=2)
        return clean_code

