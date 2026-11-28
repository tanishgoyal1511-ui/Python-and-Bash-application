"""Central input validation. Every user-facing input passes through here."""


class InputError(ValueError):
    """Raised when user/file input is invalid. Messages are safe to show to users."""


def to_int(value, name, lo=None, hi=None):
    """Convert value to int and enforce optional inclusive bounds."""
    if isinstance(value, bool):
        raise InputError(f"{name} must be an integer, got {value!r}")
    try:
        number = int(str(value).strip())
    except (TypeError, ValueError):
        raise InputError(f"{name} must be an integer, got {value!r}") from None
    if lo is not None and number < lo:
        raise InputError(f"{name} must be >= {lo}, got {number}")
    if hi is not None and number > hi:
        raise InputError(f"{name} must be <= {hi}, got {number}")
    return number


def parse_int_list(text, name, lo=0, hi=None, min_len=1, max_len=10_000):
    """Parse '1, 2 3' style text into a list of bounded ints."""
    if text is None:
        raise InputError(f"{name} must not be empty")
    tokens = str(text).replace(",", " ").split()
    if len(tokens) < min_len:
        raise InputError(f"{name} needs at least {min_len} value(s), got {len(tokens)}")
    if len(tokens) > max_len:
        raise InputError(f"{name} may contain at most {max_len} values, got {len(tokens)}")
    return [to_int(t, name, lo, hi) for t in tokens]
