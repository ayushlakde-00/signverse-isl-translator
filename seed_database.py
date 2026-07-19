from backend.app import create_app
from backend.app.extensions import db
from backend.app.models import AnimationClip, SignDictionaryEntry


app = create_app()

with app.app_context():

    # ----------------------------
    # Animation Clips
    # ----------------------------
    clips = {
        "CLIP_HELLO": 900,
        "CLIP_THANK_YOU": 900,
        "CLIP_PLEASE": 800,
        "CLIP_YES": 600,
        "CLIP_NO": 600,
        "CLIP_HOSPITAL": 1000,
        "CLIP_DOCTOR": 900,
        "CLIP_HELP": 800,
        "CLIP_EMERGENCY": 1000,
        "CLIP_SCHOOL": 900,
        "CLIP_WHERE": 700,
        "CLIP_WHAT": 700,
        "CLIP_YOU": 500,
        "CLIP_I_ME": 500,
        "CLIP_WANT": 700,
        "CLIP_FOOD": 700,
        "CLIP_WATER": 600,
        "CLIP_BUS": 800,
        "CLIP_STOP": 600,
        "CLIP_IDLE": 2000,
        "CLIP_ALPHA_A": 400,
        "CLIP_ALPHA_B": 400,
        "CLIP_ALPHA_C": 400,
    }

    for name, duration in clips.items():
        if not AnimationClip.query.filter_by(name=name).first():
            db.session.add(
                AnimationClip(
                    name=name,
                    duration_ms=duration,
                    keyframe_data={"bones": {}},
                )
            )

    db.session.commit()

    clip_map = {
        clip.name: clip.id
        for clip in AnimationClip.query.all()
    }

    # ----------------------------
    # Dictionary Entries
    # ----------------------------
    entries = [
        ("HELLO", "greeting", "CLIP_HELLO", ["hi", "hey"]),
        ("THANK-YOU", "greeting", "CLIP_THANK_YOU", ["thanks", "thank you"]),
        ("PLEASE", "greeting", "CLIP_PLEASE", []),
        ("YES", "daily_conversation", "CLIP_YES", ["yeah", "yep"]),
        ("NO", "daily_conversation", "CLIP_NO", ["nope"]),
        ("HOSPITAL", "healthcare", "CLIP_HOSPITAL", ["clinic"]),
        ("DOCTOR", "healthcare", "CLIP_DOCTOR", ["physician"]),
        ("HELP", "emergency", "CLIP_HELP", ["assist"]),
        ("EMERGENCY", "emergency", "CLIP_EMERGENCY", ["urgent"]),
        ("SCHOOL", "education", "CLIP_SCHOOL", ["college"]),
        ("WHERE", "question", "CLIP_WHERE", []),
        ("WHAT", "question", "CLIP_WHAT", []),
        ("YOU", "daily_conversation", "CLIP_YOU", ["your"]),
        ("I-ME", "daily_conversation", "CLIP_I_ME", ["i", "me", "my"]),
        ("WANT", "daily_conversation", "CLIP_WANT", ["need"]),
        ("FOOD", "food", "CLIP_FOOD", ["meal", "eat"]),
        ("WATER", "food", "CLIP_WATER", ["drink"]),
        ("BUS", "transportation", "CLIP_BUS", []),
        ("STOP", "command", "CLIP_STOP", ["halt"]),
        ("A", "alphabet", "CLIP_ALPHA_A", []),
        ("B", "alphabet", "CLIP_ALPHA_B", []),
        ("C", "alphabet", "CLIP_ALPHA_C", []),
    ]

    for token, category, clip_name, synonyms in entries:

        if SignDictionaryEntry.query.filter_by(gloss_token=token).first():
            continue

        db.session.add(
            SignDictionaryEntry(
                gloss_token=token,
                category=category,
                animation_clip_id=clip_map[clip_name],
                synonyms=synonyms,
            )
        )

    db.session.commit()

    print("=" * 40)
    print("Database seeded successfully!")
    print("Animation Clips :", AnimationClip.query.count())
    print("Dictionary Rows :", SignDictionaryEntry.query.count())
    print("=" * 40)