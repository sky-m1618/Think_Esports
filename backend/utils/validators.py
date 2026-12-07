"""
Validation logic for BGMI-specific data.
BGMI UID format checks and roster validation.
"""

import re

# BGMI UID: 9-12 numeric digits
BGMI_UID_PATTERN = re.compile(r'^\d{9,12}$')

# Phone number: 10-15 digits
PHONE_PATTERN = re.compile(r'^\d{10,15}$')

# Team tag: 3-4 alphanumeric characters
TEAM_TAG_PATTERN = re.compile(r'^[A-Za-z0-9]{3,4}$')

# PIN: exactly 4 digits
PIN_PATTERN = re.compile(r'^\d{4}$')


def validate_bgmi_uid(uid: str) -> tuple[bool, str]:
    """
    Validate a BGMI UID format.

    Args:
        uid: The BGMI UID to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not uid:
        return False, "BGMI UID is required"

    uid = uid.strip()

    if not BGMI_UID_PATTERN.match(uid):
        return False, "BGMI UID must be 9-12 numeric digits"

    return True, ""


def validate_phone_number(phone: str) -> tuple[bool, str]:
    """
    Validate a phone number format.

    Args:
        phone: The phone number to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not phone:
        return False, "Phone number is required"

    phone = phone.strip()

    if not PHONE_PATTERN.match(phone):
        return False, "Phone number must be 10-15 digits"

    return True, ""


def validate_team_tag(tag: str) -> tuple[bool, str]:
    """
    Validate a team tag format.

    Args:
        tag: The team tag to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not tag:
        return False, "Team tag is required"

    tag = tag.strip()

    if not TEAM_TAG_PATTERN.match(tag):
        return False, "Team tag must be 3-4 alphanumeric characters"

    return True, ""


def validate_pin(pin: str) -> tuple[bool, str]:
    """
    Validate a PIN format.

    Args:
        pin: The PIN to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not pin:
        return False, "PIN is required"

    pin = pin.strip()

    if not PIN_PATTERN.match(pin):
        return False, "PIN must be exactly 4 digits"

    return True, ""


def validate_roster(members: list, min_players: int = 4, max_players: int = 5) -> tuple[bool, str]:
    """
    Validate a team roster.

    Args:
        members: List of member dictionaries with 'player_phone' and 'player_name'
        min_players: Minimum number of players required
        max_players: Maximum number of players allowed

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not members:
        return False, "At least one team member is required"

    if len(members) < min_players:
        return False, f"Team must have at least {min_players} players"

    if len(members) > max_players:
        return False, f"Team can have at most {max_players} players"

    # Check for duplicate phone numbers
    phones = [m.get('player_phone', m.get('phone_number', '')) for m in members]
    if len(phones) != len(set(phones)):
        return False, "Duplicate phone numbers in roster"

    # Validate each member
    for i, member in enumerate(members):
        name = member.get('player_name', member.get('name', ''))
        phone = member.get('player_phone', member.get('phone_number', ''))

        if not name or not name.strip():
            return False, f"Member #{i+1}: name is required"

        is_valid, error = validate_phone_number(phone)
        if not is_valid:
            return False, f"Member #{i+1}: {error}"

    return True, ""


def validate_tournament_status(status: str, valid_statuses: set = None) -> tuple[bool, str]:
    """
    Validate tournament/scrim status.

    Args:
        status: The status to validate
        valid_statuses: Set of valid statuses (default: scrim lifecycle states)

    Returns:
        Tuple of (is_valid, error_message)
    """
    if valid_statuses is None:
        valid_statuses = {
            'DRAFT',
            'OPEN_REGISTRATION',
            'LOCKED',
            'LIVE_MATCH',
            'PENDING_AUDIT',
            'COMPLETED',
            'upcoming',
            'ongoing',
            'completed',
        }

    if not status:
        return False, "Status is required"

    if status not in valid_statuses:
        return False, f"Invalid status. Must be one of: {', '.join(valid_statuses)}"

    return True, ""


def validate_screenshot_url(url: str) -> tuple[bool, str]:
    """
    Validate a screenshot URL.

    Args:
        url: The screenshot URL to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not url:
        return True, ""  # Optional field

    url = url.strip()

    # Basic URL validation
    if not url.startswith(('http://', 'https://')):
        return False, "Screenshot URL must start with http:// or https://"

    # Check for common image extensions or known hosts
    valid_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.webp')
    valid_hosts = ('imgur.com', 'discord.com', 'discordapp.com', 'i.imgur.com')

    is_valid_extension = any(url.lower().endswith(ext) for ext in valid_extensions)
    is_valid_host = any(host in url.lower() for host in valid_hosts)

    if not is_valid_extension and not is_valid_host:
        # Still allow it, but it's a warning case
        pass

    return True, ""


def validate_match_result(placement: int, finishes: int) -> tuple[bool, str]:
    """
    Validate match result inputs.

    Args:
        placement: Team's placement in the match
        finishes: Number of kills/finishes

    Returns:
        Tuple of (is_valid, error_message)
    """
    if placement is None:
        return False, "Placement is required"

    if not isinstance(placement, int) or placement < 1:
        return False, "Placement must be a positive integer"

    if finishes is None:
        return False, "Finishes/kills is required"

    if not isinstance(finishes, int) or finishes < 0:
        return False, "Finishes must be a non-negative integer"

    # Reasonable limits
    if placement > 100:
        return False, "Placement seems unreasonably high"

    if finishes > 50:
        return False, "Finishes seem unreasonably high"

    return True, ""
