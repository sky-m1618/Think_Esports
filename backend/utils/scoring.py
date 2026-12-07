"""
Scoring logic for BGMI tournaments.
All placement points, finish points, and tie-breaker sorting live exclusively here.
"""

# Standard BGMI placement points distribution
PLACEMENT_POINTS = {
    1: 15,   # Winner Winner Chicken Dinner
    2: 12,
    3: 10,
    4: 8,
    5: 6,
    6: 4,
    7: 2,
    8: 1,
}

# Points per finish/kill
FINISH_POINTS = 1  # 1 point per kill


def get_placement_points(placement: int) -> int:
    """
    Get placement points for a given rank.

    Args:
        placement: The team's placement in the match (1-based)

    Returns:
        Points awarded for that placement
    """
    return PLACEMENT_POINTS.get(placement, 0)


def calculate_total_points(placement: int, finishes: int) -> int:
    """
    Calculate total points for a match result.

    Args:
        placement: The team's placement in the match
        finishes: Number of kills/finishes by the team

    Returns:
        Total points (placement points + finish points)
    """
    return get_placement_points(placement) + (finishes * FINISH_POINTS)


def sort_standings(standings: list) -> list:
    """
    Sort standings according to tie-breaker rules.

    Tie-breaker order:
    1. total_points DESC
    2. wwcd_count DESC (Winner Winner Chicken Dinner count)
    3. placement_points DESC
    4. finish_points DESC
    5. last_match_rank ASC

    Args:
        standings: List of standing dictionaries with keys:
            - total_points
            - wwcd_count (or wwcd)
            - placement_pts (or placement_points)
            - finish_pts (or finish_points)
            - last_match_rank (optional)

    Returns:
        Sorted list with rank assigned
    """
    def sort_key(s):
        return (
            -s.get('total_points', 0) or 0,
            -s.get('wwcd_count', s.get('wwcd', 0)) or 0,
            -s.get('placement_pts', s.get('placement_points', 0)) or 0,
            -s.get('finish_pts', s.get('finish_points', 0)) or 0,
            s.get('last_match_rank', 999) or 999,
        )

    sorted_standings = sorted(standings, key=sort_key)

    # Assign ranks
    for i, standing in enumerate(sorted_standings):
        standing['rank'] = i + 1

    return sorted_standings


def calculate_wwcd(results: list) -> int:
    """
    Count the number of Winner Winner Chicken Dinner (1st place) finishes.

    Args:
        results: List of match results with 'placement' key

    Returns:
        Count of 1st place finishes
    """
    return sum(1 for r in results if r.get('placement') == 1)


def aggregate_tournament_points(match_results: list) -> dict:
    """
    Aggregate points across multiple matches for a team.

    Args:
        match_results: List of match result dictionaries

    Returns:
        Dictionary with aggregated stats
    """
    total_points = 0
    placement_points = 0
    finish_points = 0
    wwcd_count = 0
    matches_played = len(match_results)
    last_placement = None

    for result in match_results:
        placement = result.get('placement', 0)
        finishes = result.get('finishes', result.get('kills', 0))

        pp = get_placement_points(placement)
        fp = finishes * FINISH_POINTS

        placement_points += pp
        finish_points += fp
        total_points += pp + fp

        if placement == 1:
            wwcd_count += 1

        last_placement = placement

    return {
        'total_points': total_points,
        'placement_points': placement_points,
        'finish_points': finish_points,
        'wwcd_count': wwcd_count,
        'matches_played': matches_played,
        'last_match_rank': last_placement or 999,
    }
