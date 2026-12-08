"""Shared OpenCV skeleton and angle overlay rendering for FormFit AI desktop and web feeds."""

import cv2


def draw_skeleton_on_frame(frame, keypoints):
    """Draw crisp FormFit AI COCO-17 pose skeleton overlay onto a BGR frame."""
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
                cv2.line(
                    frame,
                    (int(pt1[0]), int(pt1[1])),
                    (int(pt2[0]), int(pt2[1])),
                    color,
                    line_thickness,
                    cv2.LINE_AA,
                )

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


def draw_angle_lines(frame, angle_point, angle_value):
    """Render tracked joint angle lines and numeric readout onto a BGR frame."""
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

        angle_color = (11, 158, 245)  # Amber-gold in BGR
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

