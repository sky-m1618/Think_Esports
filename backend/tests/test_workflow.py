"""
Workflow tests for the Think Esports backend.
Tests all major user flows according to architecture.md.
"""

import pytest
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app import create_app
from app.extensions import db
from app.models import Admin, Player, Team, TeamMember, Tournament, Registration, Match, MatchResult


@pytest.fixture
def app():
    """Create test app with in-memory database."""
    app = create_app('testing')
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'JWT_SECRET_KEY': 'test-jwt-secret',
        'SECRET_KEY': 'test-secret',
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Test client."""
    return app.test_client()


@pytest.fixture
def admin_token(client):
    """Create admin and return token."""
    # Create admin
    response = client.post('/api/auth/admin/login', json={
        'username': 'skym1618',
        'password': 'skym1618'
    })
    # Admin is auto-seeded in create_app
    assert response.status_code == 200
    return response.get_json()['token']


@pytest.fixture
def player_token(client):
    """Register a player and return token."""
    response = client.post('/api/auth/player/register', json={
        'phone_number': '9999999999',
        'player_name': 'TestPlayer',
        'pin': '1234'
    })
    assert response.status_code == 201
    return response.get_json()['token']


class TestHealthCheck:
    def test_health(self, client):
        """Health endpoint returns ok."""
        response = client.get('/api/health')
        assert response.status_code == 200
        assert response.get_json()['status'] == 'ok'


class TestAdminAuth:
    def test_admin_login_success(self, client):
        """Admin login with correct credentials."""
        response = client.post('/api/auth/admin/login', json={
            'username': 'skym1618',
            'password': 'skym1618'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'token' in data
        assert data['admin']['username'] == 'skym1618'

    def test_admin_login_invalid(self, client):
        """Admin login fails with wrong password."""
        response = client.post('/api/auth/admin/login', json={
            'username': 'skym1618',
            'password': 'wrong'
        })
        assert response.status_code == 401


class TestPlayerAuth:
    def test_player_register(self, client):
        """New player can register with phone + PIN."""
        response = client.post('/api/auth/player/register', json={
            'phone_number': '8888888888',
            'player_name': 'NewPlayer',
            'pin': '1234'
        })
        assert response.status_code == 201
        data = response.get_json()
        assert 'token' in data
        assert data['player']['player_name'] == 'NewPlayer'

    def test_player_login(self, client, player_token):
        """Existing player can login with PIN."""
        response = client.post('/api/auth/player/login', json={
            'phone_number': '9999999999',
            'pin': '1234'
        })
        assert response.status_code == 200
        assert 'token' in response.get_json()

    def test_player_login_invalid_pin(self, client):
        """Login fails with wrong PIN."""
        response = client.post('/api/auth/player/login', json={
            'phone_number': '9999999999',
            'pin': '4321'
        })
        assert response.status_code == 401


class TestTournament:
    def test_create_tournament(self, client, admin_token):
        """Admin can create tournament."""
        from datetime import datetime, timedelta, timezone
        start_time = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()

        response = client.post('/api/tournaments/', json={
            'tournament_name': 'Test Tournament',
            'max_teams': 16,
            'start_date': start_time
        }, headers={'Authorization': f'Bearer {admin_token}'})

        assert response.status_code == 201
        data = response.get_json()
        assert data['tournament_name'] == 'Test Tournament'
        assert data['max_teams'] == 16

    def test_list_tournaments(self, client):
        """Public can list tournaments."""
        response = client.get('/api/tournaments/')
        assert response.status_code == 200
        assert isinstance(response.get_json(), list)

    def test_update_tournament_status(self, client, admin_token):
        """Admin can update tournament status."""
        from datetime import datetime, timedelta, timezone
        start_time = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()

        # Create
        t_resp = client.post('/api/tournaments/', json={
            'tournament_name': 'Status Test',
            'max_teams': 8,
            'start_date': start_time
        }, headers={'Authorization': f'Bearer {admin_token}'})
        tournament_id = t_resp.get_json()['id']

        # Update status
        response = client.put(f'/api/tournaments/{tournament_id}', json={
            'status': 'ongoing'
        }, headers={'Authorization': f'Bearer {admin_token}'})

        assert response.status_code == 200
        assert response.get_json()['status'] == 'ongoing'


class TestTeam:
    def test_create_team(self, client, player_token):
        """Player can create a team."""
        response = client.post('/api/teams/', json={
            'team_name': 'Test Team',
            'team_tag': 'TST',
            'members': [
                {'player_name': 'Player2', 'phone_number': '7777777777'},
                {'player_name': 'Player3', 'phone_number': '6666666666'},
                {'player_name': 'Player4', 'phone_number': '5555555555'}
            ]
        }, headers={'Authorization': f'Bearer {player_token}'})

        assert response.status_code == 201
        data = response.get_json()
        assert data['team_name'] == 'Test Team'
        assert data['team_tag'] == 'TST'
        assert len(data['members']) == 4  # Leader + 3 members

    def test_team_unique_name(self, client, player_token):
        """Team names must be unique."""
        team_data = {
            'team_name': 'Unique Team',
            'team_tag': 'UTM',
            'members': []
        }

        # First creation succeeds
        response = client.post('/api/teams/', json=team_data, headers={'Authorization': f'Bearer {player_token}'})
        assert response.status_code == 201

        # Second creation fails
        response = client.post('/api/teams/', json=team_data, headers={'Authorization': f'Bearer {player_token}'})
        assert response.status_code == 400
        assert 'already taken' in response.get_json()['errors'][0].lower()


class TestSlotBooking:
    def test_book_slot(self, client, admin_token, player_token):
        """Player can book slot for their team."""
        from datetime import datetime, timedelta, timezone
        start_time = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()

        # Create tournament
        t_resp = client.post('/api/tournaments/', json={
            'tournament_name': 'Slot Test',
            'max_teams': 16,
            'start_date': start_time
        }, headers={'Authorization': f'Bearer {admin_token}'})
        tournament_id = t_resp.get_json()['id']

        # Create team
        team_resp = client.post('/api/teams/', json={
            'team_name': 'Slot Team',
            'team_tag': 'SLT',
            'members': [
                {'player_name': 'M2', 'phone_number': '4444444444'},
                {'player_name': 'M3', 'phone_number': '3333333333'},
                {'player_name': 'M4', 'phone_number': '2222222222'}
            ]
        }, headers={'Authorization': f'Bearer {player_token}'})
        team_id = team_resp.get_json()['id']

        # Book slot
        response = client.post(f'/api/tournaments/{tournament_id}/register', json={
            'team_id': team_id
        }, headers={'Authorization': f'Bearer {player_token}'})

        assert response.status_code == 201
        data = response.get_json()
        assert data['team_id'] == team_id
        assert data['tournament_id'] == tournament_id

    def test_double_booking_prevented(self, client, admin_token, player_token):
        """Team cannot book same tournament twice."""
        from datetime import datetime, timedelta, timezone
        start_time = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()

        t_resp = client.post('/api/tournaments/', json={
            'tournament_name': 'Double Book Test',
            'max_teams': 16,
            'start_date': start_time
        }, headers={'Authorization': f'Bearer {admin_token}'})
        tournament_id = t_resp.get_json()['id']

        team_resp = client.post('/api/teams/', json={
            'team_name': 'Double Book Team',
            'team_tag': 'DBT',
            'members': [
                {'player_name': 'M2', 'phone_number': '1111111111'},
                {'player_name': 'M3', 'phone_number': '2222222222'},
                {'player_name': 'M4', 'phone_number': '3333333333'}
            ]
        }, headers={'Authorization': f'Bearer {player_token}'})
        team_id = team_resp.get_json()['id']

        # First booking succeeds
        client.post(f'/api/tournaments/{tournament_id}/register', json={
            'team_id': team_id
        }, headers={'Authorization': f'Bearer {player_token}'})

        # Second booking fails
        response = client.post(f'/api/tournaments/{tournament_id}/register', json={
            'team_id': team_id
        }, headers={'Authorization': f'Bearer {player_token}'})

        assert response.status_code == 409
        assert 'already registered' in response.get_json()['error'].lower()


class TestScoring:
    """Test scoring logic."""

    def test_placement_points(self):
        """Placement points are calculated correctly."""
        from utils.scoring import get_placement_points, calculate_total_points

        # 1st place: 15 points
        assert get_placement_points(1) == 15

        # 2nd place: 12 points
        assert get_placement_points(2) == 12

        # 8th place: 1 point
        assert get_placement_points(8) == 1

        # 9th+ place: 0 points
        assert get_placement_points(9) == 0

        # Total points: placement + kills
        assert calculate_total_points(1, 5) == 20  # 15 + 5
        assert calculate_total_points(3, 10) == 20  # 10 + 10

    def test_standings_sorting(self):
        """Standings are sorted by tie-breaker rules."""
        from utils.scoring import sort_standings

        standings = [
            {'team_name': 'Team A', 'total_points': 50, 'wwcd': 2, 'placement_pts': 30, 'finish_pts': 20},
            {'team_name': 'Team B', 'total_points': 50, 'wwcd': 1, 'placement_pts': 35, 'finish_pts': 15},
            {'team_name': 'Team C', 'total_points': 60, 'wwcd': 0, 'placement_pts': 40, 'finish_pts': 20},
        ]

        sorted_standings = sort_standings(standings)

        # Team C has most points, should be first
        assert sorted_standings[0]['team_name'] == 'Team C'

        # Team A and B tied on points, Team A has more WWCDs
        assert sorted_standings[1]['team_name'] == 'Team A'
        assert sorted_standings[2]['team_name'] == 'Team B'


class TestValidators:
    """Test validation utilities."""

    def test_phone_validation(self):
        """Phone number validation works."""
        from utils.validators import validate_phone_number

        valid, _ = validate_phone_number('9999999999')
        assert valid

        valid, _ = validate_phone_number('12345')
        assert not valid

    def test_team_tag_validation(self):
        """Team tag validation works."""
        from utils.validators import validate_team_tag

        valid, _ = validate_team_tag('ABC')
        assert valid

        valid, _ = validate_team_tag('ABCD')
        assert valid

        valid, _ = validate_team_tag('AB')
        assert not valid

        valid, _ = validate_team_tag('ABCDE')
        assert not valid

    def test_match_result_validation(self):
        """Match result validation works."""
        from utils.validators import validate_match_result

        valid, _ = validate_match_result(1, 5)
        assert valid

        valid, _ = validate_match_result(0, 5)
        assert not valid

        valid, _ = validate_match_result(1, -1)
        assert not valid


class TestRoomCredentials:
    """Test room credential access control."""

    def test_room_hidden_before_reveal_time(self, client, admin_token, player_token):
        """Room credentials hidden before 15-minute window."""
        from datetime import datetime, timedelta, timezone
        start_time = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()

        t_response = client.post('/api/tournaments/',
            json={
                'tournament_name': 'Room Test',
                'max_teams': 16,
                'start_date': start_time
            },
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        tournament_id = t_response.get_json()['id']

        # Set room credentials
        client.patch(f'/api/tournaments/{tournament_id}/room',
            json={'room_id': '12345678', 'room_password': 'secret'},
            headers={'Authorization': f'Bearer {admin_token}'}
        )

        # Unauthenticated request gets no room info
        response = client.get(f'/api/tournaments/{tournament_id}/lobby')
        data = response.get_json()
        assert data['room_id'] is None
        assert data['room_password'] is None

        # Player without confirmed registration gets no room info
        response = client.get(f'/api/tournaments/{tournament_id}/lobby',
            headers={'Authorization': f'Bearer {player_token}'}
        )
        data = response.get_json()
        assert data['room_id'] is None
        assert data['room_password'] is None

    def test_admin_sees_room(self, client, admin_token):
        """Admin can always see room credentials."""
        from datetime import datetime, timedelta, timezone
        start_time = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()

        t_response = client.post('/api/tournaments/',
            json={
                'tournament_name': 'Admin Room Test',
                'max_teams': 16,
                'start_date': start_time
            },
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        tournament_id = t_response.get_json()['id']

        # Set room credentials
        client.patch(f'/api/tournaments/{tournament_id}/room',
            json={'room_id': '87654321', 'room_password': 'adminpass'},
            headers={'Authorization': f'Bearer {admin_token}'}
        )

        # Admin should see room credentials
        response = client.get(f'/api/tournaments/{tournament_id}/lobby',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        data = response.get_json()
        assert data['room_id'] == '87654321'
        assert data['room_password'] == 'adminpass'