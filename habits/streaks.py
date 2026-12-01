from datetime import timedelta


def compute_streaks(days, today):
    """Return (current_streak, longest_streak) for an iterable of check-in dates.

    A streak is a run of consecutive days. The current streak is still alive when
    the latest check-in is today or yesterday (today's check-in may not be done yet).
    """
    ordered = sorted(set(days))
    longest = run = 0
    previous = None
    for day in ordered:
        run = run + 1 if previous and day - previous == timedelta(days=1) else 1
        longest = max(longest, run)
        previous = day
    current = run if ordered and (today - ordered[-1]).days in (0, 1) else 0
    return current, longest
