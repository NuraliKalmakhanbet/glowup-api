import math
from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

# The model file is downloaded separately (see setup steps)
MODEL_PATH = Path(__file__).parent / "models" / "face_landmarker.task"

# Create the landmarker once and reuse it, loading the model on every request is slow
_landmarker = None


def _get_landmarker() -> vision.FaceLandmarker:
    global _landmarker
    if _landmarker is None:
        options = vision.FaceLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=str(MODEL_PATH)),
            num_faces=1,
        )
        _landmarker = vision.FaceLandmarker.create_from_options(options)
    return _landmarker


def _angle(vertex, a, b) -> float:
    """Return the angle in degrees at `vertex` between the rays to `a` and `b`."""
    v1 = (a[0] - vertex[0], a[1] - vertex[1])
    v2 = (b[0] - vertex[0], b[1] - vertex[1])
    dot = v1[0] * v2[0] + v1[1] * v2[1]
    norm = math.hypot(*v1) * math.hypot(*v2)
    # Clamp to [-1, 1] to avoid math domain errors caused by rounding
    return math.degrees(math.acos(max(-1.0, min(1.0, dot / norm))))


def analyze_face(image_path: str) -> dict[str, float] | None:
    """Detect face landmarks and return a dict of metrics, or None if no face is found."""
    img = cv2.imread(image_path)
    if img is None:
        return None
    h, w = img.shape[:2]
    # OpenCV loads images as BGR, MediaPipe expects RGB
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    result = _get_landmarker().detect(mp_image)

    # An empty list means no face was detected
    if not result.face_landmarks:
        return None

    lm = result.face_landmarks[0]

    def p(i: int) -> tuple[float, float]:
        # Landmarks are normalized (0..1), so convert them to pixel coordinates
        return (lm[i].x * w, lm[i].y * h)

    # Face landmark indices (same numbering as the old Face Mesh)
    top, chin, nose = p(10), p(152), p(1)
    left_cheek, right_cheek = p(234), p(454)
    left_jaw, right_jaw = p(172), p(397)

    face_width = math.dist(left_cheek, right_cheek)
    face_height = math.dist(top, chin)

    # Distances from the nose to each cheek, used for the symmetry score
    left_dist = math.dist(nose, left_cheek)
    right_dist = math.dist(nose, right_cheek)

    return {
        "jaw_angle_left": round(_angle(left_jaw, left_cheek, chin), 1),
        "jaw_angle_right": round(_angle(right_jaw, right_cheek, chin), 1),
        "face_width_height_ratio": round(face_width / face_height, 3),
        # 1.0 means perfectly symmetric relative to the nose
        "symmetry": round(min(left_dist, right_dist) / max(left_dist, right_dist), 3),
    }