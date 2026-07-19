"""
Procedural ISL animation clip generator.

Rather than hand-authoring keyframes for every one of the ~23 signs in the
dictionary individually, this script defines reusable GESTURE PRIMITIVES
(wave, point, chin-touch, pull-in, etc.) parameterized by hand side and
duration, then maps each dictionary clip name to one primitive + params.
This mirrors how real animation systems share rigs/blend-shapes across many
clips instead of authoring each from scratch.

Output:
  - avatar/animations/<CLIP_NAME>.json               (one file per clip, source of truth)
  - frontend/src/assets/animations/clip_library.json  (consolidated, what the frontend imports)

Run: python3 avatar/generate_clips.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RIG_PATH = os.path.join(HERE, "rig", "rig_definition.json")
CLIPS_OUT_DIR = os.path.join(HERE, "animations")
FRONTEND_OUT_PATH = os.path.join(
    HERE, "..", "frontend", "src", "assets", "animations", "clip_library.json"
)

with open(RIG_PATH) as f:
    RIG = json.load(f)
VALID_BONES = set(RIG["bones"].keys())


def kf(t, rot=None):
    entry = {"t": t}
    if rot is not None:
        entry["rot"] = list(rot)
    return entry


def merge(*bone_dicts):
    result = {}
    for d in bone_dicts:
        for bone, frames in d.items():
            result.setdefault(bone, []).extend(frames)
    return result


def _side(hand_side):
    return "left" if hand_side == "left" else "right"


def curl_fingers(hand_side, duration, curl_deg=70, t_start=0, t_end=None):
    t_end = duration if t_end is None else t_end
    s = _side(hand_side)
    out = {}
    for finger in ("index", "middle", "ring", "pinky"):
        out[f"{s}_{finger}1"] = [kf(t_start, [0, 0, 0]), kf(t_end, [curl_deg, 0, 0])]
        out[f"{s}_{finger}2"] = [kf(t_start, [0, 0, 0]), kf(t_end, [curl_deg * 0.8, 0, 0])]
    out[f"{s}_thumb1"] = [kf(t_start, [0, 0, 0]), kf(t_end, [curl_deg * 0.5, 0, 0])]
    return out


def open_palm(hand_side, duration, t_start=0, t_end=None):
    t_end = duration if t_end is None else t_end
    s = _side(hand_side)
    out = {}
    for finger in ("index", "middle", "ring", "pinky", "thumb"):
        out[f"{s}_{finger}1"] = [kf(t_start, [0, 0, 0]), kf(t_end, [0, 0, 0])]
    return out


def wave(hand_side, duration):
    s = _side(hand_side)
    sign = 1 if s == "right" else -1
    third = duration // 3
    return merge(
        {
            f"{s}_shoulder": [kf(0, [0, 0, 0]), kf(third, [0, 0, sign * -20])],
            f"{s}_upper_arm": [
                kf(0, [0, 0, 0]), kf(third, [-90, 0, sign * -10]), kf(duration, [-90, 0, sign * -10]),
            ],
            f"{s}_forearm": [
                kf(third, [0, 0, 0]), kf(third + third // 2, [0, sign * 35, 0]),
                kf(duration, [0, sign * -35, 0]),
            ],
        },
        open_palm(hand_side, duration, t_start=third, t_end=third),
    )


def chin_touch_out(hand_side, duration):
    s = _side(hand_side)
    sign = 1 if s == "right" else -1
    half = duration // 2
    return merge(
        {
            f"{s}_shoulder": [kf(0, [0, 0, 0])],
            f"{s}_upper_arm": [kf(0, [0, 0, 0]), kf(half, [-110, 0, sign * 10]), kf(duration, [-60, 0, sign * 30])],
            f"{s}_forearm": [kf(0, [0, 0, 0]), kf(half, [-40, 0, 0]), kf(duration, [-10, 0, 0])],
            f"{s}_hand": [kf(0, [0, 0, 0]), kf(half, [10, 0, 0]), kf(duration, [-20, 0, 0])],
        },
        open_palm(hand_side, duration),
    )


def circular_chest_rub(hand_side, duration):
    s = _side(hand_side)
    sign = 1 if s == "right" else -1
    quarters = [0, duration // 4, duration // 2, 3 * duration // 4, duration]
    rotations = [[-70, 0, 0], [-70, sign * 15, 0], [-75, 0, 0], [-70, sign * -15, 0], [-70, 0, 0]]
    return merge(
        {
            f"{s}_upper_arm": [kf(0, [0, 0, 0]), kf(quarters[1], [-70, 0, sign * 20]), kf(duration, [-70, 0, sign * 20])],
            f"{s}_forearm": [kf(t, r) for t, r in zip(quarters, rotations)],
        },
        open_palm(hand_side, duration),
    )


def thumbs_up(hand_side, duration):
    s = _side(hand_side)
    sign = 1 if s == "right" else -1
    half = duration // 2
    return merge(
        {
            f"{s}_upper_arm": [kf(0, [0, 0, 0]), kf(half, [-50, 0, sign * 15])],
            f"{s}_forearm": [kf(0, [0, 0, 0]), kf(half, [-20, 0, 0]), kf(duration, [-35, 0, 0])],
            f"{s}_hand": [kf(0, [0, 0, 0]), kf(half, [15, 0, 0]), kf(duration, [-10, 0, 0])],
        },
        curl_fingers(hand_side, duration, curl_deg=80),
    )


def index_shake(hand_side, duration):
    s = _side(hand_side)
    sign = 1 if s == "right" else -1
    quarters = [0, duration // 4, duration // 2, 3 * duration // 4, duration]
    hand_rot = [[0, 0, 0], [0, sign * 20, 0], [0, sign * -20, 0], [0, sign * 20, 0], [0, 0, 0]]
    return merge(
        {
            f"{s}_upper_arm": [kf(0, [0, 0, 0]), kf(quarters[1], [-55, 0, sign * 10])],
            f"{s}_forearm": [kf(0, [0, 0, 0]), kf(quarters[1], [-15, 0, 0])],
            f"{s}_hand": [kf(t, r) for t, r in zip(quarters, hand_rot)],
        },
        curl_fingers(hand_side, duration, curl_deg=75, t_start=quarters[1], t_end=quarters[1]),
    )


def two_hand_raise(duration, spread_deg=25):
    result = {}
    for side in ("left", "right"):
        sign = 1 if side == "right" else -1
        result.update(merge(
            {
                f"{side}_shoulder": [kf(0, [0, 0, 0]), kf(duration // 2, [0, 0, sign * -10])],
                f"{side}_upper_arm": [kf(0, [0, 0, 0]), kf(duration // 2, [-80, 0, sign * spread_deg]), kf(duration, [-80, 0, sign * spread_deg])],
                f"{side}_forearm": [kf(0, [0, 0, 0]), kf(duration // 2, [-10, 0, 0])],
            },
            open_palm(side, duration),
        ))
    return result


def point_forward(hand_side, duration):
    s = _side(hand_side)
    sign = 1 if s == "right" else -1
    half = duration // 2
    return merge(
        {
            f"{s}_upper_arm": [kf(0, [0, 0, 0]), kf(half, [-75, 0, sign * 5]), kf(duration, [-75, 0, sign * 5])],
            f"{s}_forearm": [kf(0, [0, 0, 0]), kf(half, [-5, 0, 0])],
        },
        curl_fingers(hand_side, duration, curl_deg=70, t_start=half, t_end=half),
        {f"{s}_index1": [kf(half, [0, 0, 0])], f"{s}_index2": [kf(half, [0, 0, 0])]},
    )


def self_point(duration):
    s = "right"
    half = duration // 2
    return merge(
        {
            f"{s}_upper_arm": [kf(0, [0, 0, 0]), kf(half, [-40, 20, 0]), kf(duration, [-40, 20, 0])],
            f"{s}_forearm": [kf(0, [0, 0, 0]), kf(half, [-100, 0, 0])],
        },
        curl_fingers("right", duration, curl_deg=70, t_start=half, t_end=half),
        {f"{s}_index1": [kf(half, [0, 0, 0])], f"{s}_index2": [kf(half, [0, 0, 0])]},
    )


def pull_in(hand_side, duration):
    s = _side(hand_side)
    sign = 1 if s == "right" else -1
    half = duration // 2
    return merge(
        {
            f"{s}_upper_arm": [kf(0, [0, 0, 0]), kf(half, [-60, 0, sign * 15]), kf(duration, [-60, 0, sign * 25])],
            f"{s}_forearm": [kf(0, [0, 0, 0]), kf(half, [-30, 0, 0]), kf(duration, [-70, 0, 0])],
        },
        curl_fingers(hand_side, duration, curl_deg=35),
    )


def hand_to_mouth(duration):
    s = "right"
    quarters = [0, duration // 3, 2 * duration // 3, duration]
    return merge(
        {
            f"{s}_upper_arm": [kf(0, [0, 0, 0]), kf(quarters[1], [-95, 0, 10])],
            f"{s}_forearm": [
                kf(0, [0, 0, 0]), kf(quarters[1], [-60, 0, 0]),
                kf(quarters[2], [-50, 0, 0]), kf(duration, [-60, 0, 0]),
            ],
        },
        curl_fingers("right", duration, curl_deg=40),
    )


def cup_to_mouth(duration):
    s = "right"
    half = duration // 2
    return merge(
        {
            f"{s}_upper_arm": [kf(0, [0, 0, 0]), kf(half, [-100, 0, 5])],
            f"{s}_forearm": [kf(0, [0, 0, 0]), kf(half, [-55, 0, 0]), kf(duration, [-50, 0, 0])],
        },
        curl_fingers("right", duration, curl_deg=30),
    )


def steering_motion(duration):
    result = {}
    for side in ("left", "right"):
        sign = 1 if side == "right" else -1
        result.update(merge(
            {
                f"{side}_upper_arm": [kf(0, [0, 0, 0]), kf(duration // 2, [-70, 0, sign * 20]), kf(duration, [-70, 0, sign * 30])],
                f"{side}_forearm": [kf(0, [0, 0, 0]), kf(duration // 2, [-40, 0, 0]), kf(duration, [-25, 0, 0])],
            },
            curl_fingers(side, duration, curl_deg=45),
        ))
    return result


def flat_chop_stop(hand_side, duration):
    s = _side(hand_side)
    sign = 1 if s == "right" else -1
    half = duration // 2
    return merge(
        {
            f"{s}_upper_arm": [kf(0, [0, 0, 0]), kf(half, [-70, 0, sign * 10])],
            f"{s}_forearm": [kf(0, [0, 0, 0]), kf(int(half * 0.7), [-90, 0, 0]), kf(duration, [-40, 0, 0])],
        },
        open_palm(hand_side, duration),
    )


def idle_breathing(duration):
    half = duration // 2
    return {
        "chest": [kf(0, [0, 0, 0]), kf(half, [2, 0, 0]), kf(duration, [0, 0, 0])],
        "head": [kf(0, [0, 0, 0]), kf(half, [-1, 3, 0]), kf(duration, [0, 0, 0])],
        "left_upper_arm": [kf(0, [5, 0, -3]), kf(half, [4, 0, -2]), kf(duration, [5, 0, -3])],
        "right_upper_arm": [kf(0, [5, 0, 3]), kf(half, [4, 0, 2]), kf(duration, [5, 0, 3])],
    }


def fingerspell_shape(letter, duration):
    LETTER_SHAPES = {
        "A": (20, 85, 85, 85, 85),
        "B": (75, 0, 0, 0, 0),
        "C": (35, 35, 35, 35, 35),
    }
    thumb, index, middle, ring, pinky = LETTER_SHAPES.get(letter, (45, 45, 45, 45, 45))
    s = "right"
    return {
        f"{s}_thumb1": [kf(0, [thumb, 0, 0])],
        f"{s}_index1": [kf(0, [index, 0, 0])], f"{s}_index2": [kf(0, [index * 0.8, 0, 0])],
        f"{s}_middle1": [kf(0, [middle, 0, 0])], f"{s}_middle2": [kf(0, [middle * 0.8, 0, 0])],
        f"{s}_ring1": [kf(0, [ring, 0, 0])], f"{s}_ring2": [kf(0, [ring * 0.8, 0, 0])],
        f"{s}_pinky1": [kf(0, [pinky, 0, 0])], f"{s}_pinky2": [kf(0, [pinky * 0.8, 0, 0])],
        f"{s}_upper_arm": [kf(0, [-70, 0, 10])],
        f"{s}_forearm": [kf(0, [-40, 0, 0])],
    }


CLIP_SPECS = {
    "CLIP_HELLO":     {"duration_ms": 900,  "loopable": False, "bones": wave("right", 900)},
    "CLIP_THANK_YOU": {"duration_ms": 900,  "loopable": False, "bones": chin_touch_out("right", 900)},
    "CLIP_PLEASE":    {"duration_ms": 800,  "loopable": False, "bones": circular_chest_rub("right", 800)},
    "CLIP_YES":       {"duration_ms": 600,  "loopable": False, "bones": thumbs_up("right", 600)},
    "CLIP_NO":        {"duration_ms": 600,  "loopable": False, "bones": index_shake("right", 600)},
    "CLIP_HOSPITAL":  {"duration_ms": 1000, "loopable": False, "bones": two_hand_raise(1000, spread_deg=15)},
    "CLIP_DOCTOR":    {"duration_ms": 900,  "loopable": False, "bones": point_forward("right", 900)},
    "CLIP_HELP":      {"duration_ms": 800,  "loopable": False, "bones": pull_in("left", 800)},
    "CLIP_EMERGENCY": {"duration_ms": 1000, "loopable": False, "bones": two_hand_raise(1000, spread_deg=35)},
    "CLIP_SCHOOL":    {"duration_ms": 900,  "loopable": False, "bones": two_hand_raise(900, spread_deg=10)},
    "CLIP_WHERE":     {"duration_ms": 700,  "loopable": False, "bones": point_forward("right", 700)},
    "CLIP_WHAT":      {"duration_ms": 700,  "loopable": False, "bones": point_forward("right", 700)},
    "CLIP_YOU":       {"duration_ms": 500,  "loopable": False, "bones": point_forward("right", 500)},
    "CLIP_I_ME":      {"duration_ms": 500,  "loopable": False, "bones": self_point(500)},
    "CLIP_WANT":      {"duration_ms": 700,  "loopable": False, "bones": pull_in("right", 700)},
    "CLIP_FOOD":      {"duration_ms": 700,  "loopable": False, "bones": hand_to_mouth(700)},
    "CLIP_WATER":     {"duration_ms": 600,  "loopable": False, "bones": cup_to_mouth(600)},
    "CLIP_BUS":       {"duration_ms": 800,  "loopable": False, "bones": steering_motion(800)},
    "CLIP_STOP":      {"duration_ms": 600,  "loopable": False, "bones": flat_chop_stop("right", 600)},
    "CLIP_IDLE":      {"duration_ms": 2000, "loopable": True,  "bones": idle_breathing(2000)},
    "CLIP_ALPHA_A":   {"duration_ms": 400,  "loopable": False, "bones": fingerspell_shape("A", 400)},
    "CLIP_ALPHA_B":   {"duration_ms": 400,  "loopable": False, "bones": fingerspell_shape("B", 400)},
    "CLIP_ALPHA_C":   {"duration_ms": 400,  "loopable": False, "bones": fingerspell_shape("C", 400)},
}


def validate_bones(clip_name, bones_dict):
    invalid = [b for b in bones_dict if b not in VALID_BONES]
    if invalid:
        raise ValueError(f"{clip_name} references unknown bone(s): {invalid}")


def generate():
    os.makedirs(CLIPS_OUT_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(FRONTEND_OUT_PATH), exist_ok=True)

    consolidated = {}
    for clip_name, spec in CLIP_SPECS.items():
        validate_bones(clip_name, spec["bones"])
        clip_data = {
            "name": clip_name,
            "duration_ms": spec["duration_ms"],
            "loopable": spec["loopable"],
            "bones": spec["bones"],
        }
        with open(os.path.join(CLIPS_OUT_DIR, f"{clip_name}.json"), "w") as f:
            json.dump(clip_data, f, indent=2)
        consolidated[clip_name] = clip_data

    with open(FRONTEND_OUT_PATH, "w") as f:
        json.dump(consolidated, f, indent=2)

    print(f"Generated {len(consolidated)} clips.")
    print(f"  Per-clip files: {CLIPS_OUT_DIR}")
    print(f"  Consolidated frontend asset: {FRONTEND_OUT_PATH}")
    return consolidated


if __name__ == "__main__":
    generate()
