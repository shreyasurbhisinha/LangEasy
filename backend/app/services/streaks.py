from datetime import date, timedelta


def qualifying_dates(
    activity: dict[date, tuple[int, int]],
    daily_goal_minutes: int,
) -> set[date]:
    return {
        activity_date
        for activity_date, (minutes_spent, lessons_completed) in activity.items()
        if minutes_spent >= daily_goal_minutes or lessons_completed >= 1
    }


def current_streak(qualified: set[date], today: date) -> int:
    if today in qualified:
        cursor = today
    elif (today - timedelta(days=1)) in qualified:
        cursor = today - timedelta(days=1)
    else:
        return 0

    streak = 0
    while cursor in qualified:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def longest_streak(qualified: set[date]) -> int:
    if not qualified:
        return 0
    longest = 1
    run = 1
    ordered = sorted(qualified)
    for previous, current in zip(ordered, ordered[1:], strict=False):
        if current == previous + timedelta(days=1):
            run += 1
            longest = max(longest, run)
        else:
            run = 1
    return longest
