"""
Slots API - Slot booking with race condition handling.
Per architecture.md:
- POST /api/slots/book -> Book a slot for a tournament
- DELETE /api/slots/<booking_id> -> Cancel a booking
"""

from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from sqlalchemy import select, func

from app.extensions import db
from app.models import Tournament, Registration, Team, TeamMember, Player
from app.security import player_required, current_player_phone, admin_required

slots_bp = Blueprint("slots", __name__)

# Cancellation deadline: 30 minutes before start time
CANCELLATION_BUFFER_MINUTES = 30


@slots_bp.post("/book")
@player_required
def book_slot():
    """
    Book a slot for a tournament.

    Rules:
    - User must be the team leader
    - Team must have at least 4 registered players
    - Tournament must have available slots
    - Team must not already be registered
    - Race condition handling via DB transaction

    Returns 201 on success, 409 Conflict on race condition.
    """
    phone = current_player_phone()
    data = request.get_json(force=True) or {}
    tournament_id = data.get("tournament_id")
    team_id = data.get("team_id")

    if not tournament_id:
        return jsonify({"error": "tournament_id is required"}), 400
    if not team_id:
        return jsonify({"error": "team_id is required"}), 400

    # Verify team exists and user is the leader
    team = Team.query.get_or_404(team_id)
    if team.leader_phone != phone:
        return jsonify({"error": "Only the team leader can book slots"}), 403

    # Verify tournament exists and is open for registration
    tournament = Tournament.query.get_or_404(tournament_id)

    # Check tournament status allows registration
    valid_statuses = {'OPEN_REGISTRATION', 'upcoming'}
    if tournament.status not in valid_statuses:
        return jsonify({"error": "Tournament is not open for registration"}), 400

    # Check team has minimum required players (4)
    active_members = [m for m in team.members if m.role in ('leader', 'member')]
    if len(active_members) < 4:
        return jsonify({"error": "Team must have at least 4 players to register"}), 400

    # Verify all team members are registered players
    member_phones = [m.player_phone for m in active_members]
    registered_count = Player.query.filter(Player.phone_number.in_(member_phones)).count()
    if registered_count != len(member_phones):
        return jsonify({"error": "All team members must be registered players"}), 400

    # Race condition prevention: use atomic check-and-increment
    try:
        # Lock the tournament row for update
        tournament = db.session.query(Tournament).filter_by(id=tournament_id).with_for_update().first()

        if not tournament:
            return jsonify({"error": "Tournament not found"}), 404

        # Double-check available slots within the lock
        if tournament.registered_teams >= tournament.max_teams:
            return jsonify({"error": "Tournament is full", "code": "TOURNAMENT_FULL"}), 409

        # Check if team already registered
        existing = Registration.query.filter_by(
            tournament_id=tournament_id, team_id=team_id
        ).first()
        if existing:
            return jsonify({"error": "Team is already registered for this tournament", "code": "ALREADY_REGISTERED"}), 409

        # Calculate slot number
        slot_number = tournament.registered_teams + 1

        # Create registration
        registration = Registration(
            tournament_id=tournament_id,
            team_id=team_id,
            slot_number=slot_number,
            payment_status="pending"
        )

        # Increment registered_teams atomically
        tournament.registered_teams += 1

        db.session.add(registration)
        db.session.commit()

        return jsonify(registration.to_dict()), 201

    except Exception as e:
        db.session.rollback()
        # Check for unique constraint violation (race condition)
        if "uq_tournament_team_registration" in str(e):
            return jsonify({"error": "Team is already registered for this tournament", "code": "ALREADY_REGISTERED"}), 409
        raise


@slots_bp.delete("/<booking_id>")
@player_required
def cancel_booking(booking_id):
    """
    Cancel a slot booking.

    Rules:
    - Only the team leader can cancel
    - Cancellation allowed only before start_time - 30 minutes
    """
    phone = current_player_phone()

    registration = Registration.query.get_or_404(booking_id)
    tournament = Tournament.query.get(registration.tournament_id)
    team = Team.query.get(registration.team_id)

    if not tournament:
        return jsonify({"error": "Tournament not found"}), 404

    # Verify user is team leader
    if team.leader_phone != phone:
        return jsonify({"error": "Only the team leader can cancel the booking"}), 403

    # Check cancellation deadline
    now_utc = datetime.now(timezone.utc)
    start_time = tournament.start_date

    if start_time.tzinfo is None:
        start_time = start_time.replace(tzinfo=timezone.utc)

    deadline = start_time.replace(tzinfo=timezone.utc) if start_time.tzinfo is None else start_time
    from datetime import timedelta
    deadline = deadline - timedelta(minutes=CANCELLATION_BUFFER_MINUTES)

    if now_utc >= deadline:
        return jsonify({"error": f"Cancellation not allowed within {CANCELLATION_BUFFER_MINUTES} minutes of start time"}), 400

    # Decrement registered_teams
    if tournament.registered_teams > 0:
        tournament.registered_teams -= 1

    db.session.delete(registration)
    db.session.commit()

    return jsonify({"message": "Booking cancelled successfully"})


# ---------------------------------------------------------------------------
# Admin endpoints
# ---------------------------------------------------------------------------

@slots_bp.get("/tournament/<tournament_id>")
def list_bookings(tournament_id):
    """List all bookings for a tournament."""
    registrations = Registration.query.filter_by(tournament_id=tournament_id).order_by(Registration.slot_number).all()
    return jsonify([r.to_dict() for r in registrations])


@slots_bp.get("/my")
@player_required
def my_bookings():
    """Get all bookings for the current player's teams."""
    phone = current_player_phone()

    # Find all teams where this player is a member
    member_rows = TeamMember.query.filter_by(player_phone=phone).all()
    team_ids = [m.team_id for m in member_rows]

    if not team_ids:
        return jsonify([])

    registrations = Registration.query.filter(Registration.team_id.in_(team_ids)).all()
    return jsonify([r.to_dict() for r in registrations])
