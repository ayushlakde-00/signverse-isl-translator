"""
Analytics API — powers the Translation Analytics Dashboard feature.

    GET /api/analytics/me      -> current user's personal stats
    GET /api/analytics/global  -> system-wide stats (admin only)
"""
from collections import Counter
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, current_user
from sqlalchemy import func

from backend.app.extensions import db
from backend.app.models import Translation, Feedback, User
from backend.app.utils.decorators import admin_required

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


def _language_breakdown(query):
    rows = query.with_entities(Translation.input_language, func.count(Translation.id)).group_by(
        Translation.input_language
    ).all()
    return {lang: count for lang, count in rows}


def _gloss_source_breakdown(query):
    rows = query.with_entities(Translation.gloss_source, func.count(Translation.id)).group_by(
        Translation.gloss_source
    ).all()
    return {source: count for source, count in rows}


def _most_common_gloss_tokens(translations, top_n=10):
    counter = Counter()
    for t in translations:
        counter.update(t.gloss_tokens or [])
    return [{"token": token, "count": count} for token, count in counter.most_common(top_n)]


@analytics_bp.route("/me", methods=["GET"])
@jwt_required()
def personal_analytics():
    """
    Personal analytics: translation count, average confidence, language
    breakdown, gloss-source breakdown, most-used gloss tokens, feedback
    approval rate.
    ---
    tags: [Analytics]
    """
    base_query = db.session.query(Translation).filter(Translation.user_id == current_user.id)
    translations = base_query.all()
    total = len(translations)

    avg_confidence = round(sum(t.confidence_score for t in translations) / total, 3) if total else 0.0

    feedback_query = db.session.query(Feedback).join(Translation).filter(
        Translation.user_id == current_user.id, Feedback.is_correct.isnot(None)
    )
    feedback_entries = feedback_query.all()
    approved = sum(1 for f in feedback_entries if f.is_correct)
    approval_rate = round(approved / len(feedback_entries), 3) if feedback_entries else None

    return jsonify({
        "total_translations": total,
        "average_confidence": avg_confidence,
        "language_breakdown": _language_breakdown(base_query),
        "gloss_source_breakdown": _gloss_source_breakdown(base_query),
        "most_common_gloss_tokens": _most_common_gloss_tokens(translations),
        "feedback_approval_rate": approval_rate,
        "feedback_count": len(feedback_entries),
    }), 200


@analytics_bp.route("/global", methods=["GET"])
@admin_required
def global_analytics():
    """
    System-wide analytics for the admin dashboard.
    ---
    tags: [Analytics, Admin]
    """
    base_query = db.session.query(Translation)
    translations = base_query.all()
    total = len(translations)

    avg_confidence = round(sum(t.confidence_score for t in translations) / total, 3) if total else 0.0

    all_feedback = db.session.query(Feedback).filter(Feedback.is_correct.isnot(None)).all()
    approved = sum(1 for f in all_feedback if f.is_correct)
    approval_rate = round(approved / len(all_feedback), 3) if all_feedback else None

    return jsonify({
        "total_translations": total,
        "total_users": db.session.query(func.count(User.id)).scalar(),
        "average_confidence": avg_confidence,
        "language_breakdown": _language_breakdown(base_query),
        "gloss_source_breakdown": _gloss_source_breakdown(base_query),
        "most_common_gloss_tokens": _most_common_gloss_tokens(translations, top_n=20),
        "feedback_approval_rate": approval_rate,
        "feedback_count": len(all_feedback),
        "unreviewed_feedback_count": db.session.query(func.count(Feedback.id)).filter(
            Feedback.reviewed.is_(False)
        ).scalar(),
    }), 200
