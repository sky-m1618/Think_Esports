"""
Standings API - Result submission and leaderboard.
Per architecture.md:
- POST /api/standings/submit -> Submit match result
- PATCH /api/standings/<result_id>/approve -> Admin approve result
- GET /api/standings/<tournament_id> -> Public standings
"""

from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from sqlalchemy import func

from app.extensions import db
from app.models import Match, MatchResult, Tournament, Team, TeamMember, Registration
from app.security import player_required, current_player_phone, admin_required
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from utils.scoring import calculate_total_points, sort_standings, get_placement_points

standings_bp = Blueprint("standings", __name__)


@standings_bp.post("/submit")
@player_required
def submit_result():
    """
    Submit match result by team captain.

    Body:
    - tournament_id: Tournament ID
    - match_number: Match number (optional, for multi-match tournaments)
    - placement_rank: Team's placement
    - finishes: Number of kills
    - screenshot_url: Proof screenshot URL (optional)
    """
    phone = current_player_phone()
    data = request.get_json(force=True) or {}

    tournament_id = data.get("tournament_id")
    match_id = data.get("match_id")
    match_number = data.get("match_number")
    placement_rank = data.get("placement_rank") or data.get("placement")
    finishes = data.get("finishes") or data.get("kills", 0)
    screenshot_url = data.get("screenshot_url")

    if not tournament_id:
        return jsonify({"error": "tournament_id is required"}), 400

    # Get tournament
    tournament = Tournament.query.get_or_404(tournament_id)

    # Check tournament is in correct state for result submission
    valid_statuses = {'PENDING_AUDIT', 'LIVE_MATCH', 'ongoing'}
    if tournament.status not in valid_statuses:
        return jsonify({"error": "Tournament is not accepting result submissions"}), 400

    # Find the match
    if match_id:
        match = Match.query.get_or_404(match_id)
    elif match_number:
        # Find match by number/order
        matches = Match.query.filter_by(tournament_id=tournament_id).order_by(Match.match_date).all()
        if match_number <= 0 or match_number > len(matches):
            return jsonify({"error": "Invalid match number"}), 400
        match = matches[match_number - 1]
    else:
        # Get the most recent match
        match = Match.query.filter_by(tournament_id=tournament_id).order_by(Match.match_date.desc()).first()
        if not match:
            return jsonify({"error": "No matches found for tournament"}), 400

    # Verify user is a team leader with a confirmed registration
    member_rows = TeamMember.query.filter_by(player_phone=phone, role="leader").all()
    team_ids = [m.team_id for m in member_rows]

    if not team_ids:
        return jsonify({"error": "You are not a team leader"}), 403

    # Find confirmed registration
    registration = Registration.query.filter(
        Registration.tournament_id == tournament_id,
        Registration.team_id.in_(team_ids),
        Registration.payment_status == "confirmed"
    ).first()

    if not registration:
        return jsonify({"error": "Your team does not have a confirmed registration for this tournament"}), 403

    team_id = registration.team_id

    # Validate placement
    if placement_rank is None:
        return jsonify({"error": "placement_rank is required"}), 400

    try:
        placement_rank = int(placement_rank)
        if placement_rank < 1:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({"error": "placement_rank must be a positive integer"}), 400

    # Validate finishes
    try:
        finishes = int(finishes)
        if finishes < 0:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({"error": "finishes must be a non-negative integer"}), 400

    # Calculate points
    points = calculate_total_points(placement_rank, finishes)

    # Check if result already exists
    existing = MatchResult.query.filter_by(match_id=match.id, team_id=team_id).first()

    if existing:
        # Update existing result
        existing.placement = placement_rank
        existing.kills = finishes
        existing.finishes = finishes
        existing.points = points
        existing.screenshot_url = screenshot_url
        existing.is_approved = False  # Requires re-approval
        existing.updated_at = datetime.now(timezone.utc)
        result = existing
    else:
        # Create new result
        result = MatchResult(
            match_id=match.id,
            team_id=team_id,
            placement=placement_rank,
            kills=finishes,
            finishes=finishes,
            points=points,
            screenshot_url=screenshot_url,
            is_approved=False,
            submitted_by=Player.query.filter_by(phone_number=phone).first().id if Player.query.filter_by(phone_number=phone).first() else None
        )
        db.session.add(result)

    db.session.commit()

    return jsonify(result.to_dict()), 201


@standings_bp.patch("/<result_id>/approve")
@admin_required
def approve_result(result_id):
    """
    Admin approve a match result.

    Can also update the placement and finishes values.
    """
    result = MatchResult.query.get_or_404(result_id)
    data = request.get_json(force=True) or {}

    # Optionally update values before approval
    if "placement_rank" in data or "placement" in data:
        placement = data.get("placement_rank") or data.get("placement")
        try:
            result.placement = int(placement)
        except (ValueError, TypeError):
            return jsonify({"error": "placement must be an integer"}), 400

    if "finishes" in data or "kills" in data:
        finishes = data.get("finishes") or data.get("kills")
        try:
            result.finishes = int(finishes)
            result.kills = result.finishes
        except (ValueError, TypeError):
            return jsonify({"error": "finishes must be an integer"}), 400

    # Recalculate points
    result.points = calculate_total_points(result.placement, result.finishes)

    # Approve
    result.is_approved = True
    result.updated_at = datetime.now(timezone.utc)

    db.session.commit()

    return jsonify(result.to_dict())


@standings_bp.get("/<tournament_id>")
def tournament_standings(tournament_id):
    """
    Public endpoint: Get tournament standings.

    Aggregates approved results across all matches and sorts by tie-breaker rules.
    """
    tournament = Tournament.query.get_or_404(tournament_id)

    # Get all matches for this tournament
    matches = Match.query.filter_by(tournament_id=tournament_id).all()
    match_ids = [m.id for m in matches]

    if not match_ids:
        return jsonify({
            "tournament_title": tournament.tournament_name,
            "standings": []
        })

    # Aggregate results by team
    rows = (
        db.session.query(
            MatchResult.team_id,
            func.sum(MatchResult.points).label("total_points"),
            func.sum(MatchResult.kills).label("total_kills"),
            func.sum(MatchResult.finishes).label("total_finishes"),
            func.count(MatchResult.id).label("matches_played"),
        )
        .filter(MatchResult.match_id.in_(match_ids))
        .filter(MatchResult.is_approved == True)  # Only approved results
        .group_by(MatchResult.team_id)
        .all()
    )

    # Get team info
    team_ids = [r.team_id for r in rows]
    teams = {t.id: t for t in Team.query.filter(Team.id.in_(team_ids)).all()}

    # Get WWCD count per team
    wwcd_rows = (
        db.session.query(
            MatchResult.team_id,
            func.count(MatchResult.id).label("wwcd_count")
        )
        .filter(MatchResult.match_id.in_(match_ids))
        .filter(MatchResult.is_approved == True)
        .filter(MatchResult.placement == 1)
        .group_by(MatchResult.team_id)
        .all()
    )
    wwcd_counts = {r.team_id: r.wwcd_count for r in wwcd_rows}

    # Get placement points per team
    placement_pts_rows = (
        db.session.query(
            MatchResult.team_id,
            func.sum(get_placement_points(MatchResult.placement)).label("placement_pts")
        )
        .filter(MatchResult.match_id.in_(match_ids))
        .filter(MatchResult.is_approved == True)
        .group_by(MatchResult.team_id)
        .all()
    )
    placement_pts = {r.team_id: r.placement_pts for r in placement_pts_rows}

    # Build standings list
    standings = []
    for r in rows:
        team = teams.get(r.team_id)
        standings.append({
            "team_id": r.team_id,
            "team_name": team.team_name if team else "Unknown",
            "team_tag": team.team_tag if team else "",
            "matches_played": r.matches_played,
            "wwcd": wwcd_counts.get(r.team_id, 0),
            "placement_pts": int(placement_pts.get(r.team_id, 0) or 0),
            "finish_pts": int(r.total_finishes or 0),
            "total_pts": int(r.total_points or 0),
        })

    # Sort using tie-breaker rules
    standings = sort_standings(standings)

    return jsonify({
        "tournament_title": tournament.tournament_name,
        "standings": standings
    })


@standings_bp.get("/match/<match_id>")
def match_results(match_id):
    """Get all results for a specific match."""
    results = MatchResult.query.filter_by(match_id=match_id).all()
    return jsonify([r.to_dict() for r in results])


@standings_bp.delete("/<result_id>")
@admin_required
def delete_result(result_id):
    """Admin delete a result."""
    result = MatchResult.query.get_or_404(result_id)
    db.session.delete(result)
    db.session.commit()
    return jsonify({"message": "Result deleted"})
