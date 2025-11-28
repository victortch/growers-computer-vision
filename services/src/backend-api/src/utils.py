"""Utilities to reuse."""


def filtered_log_dict(d: dict, exclude_keys: list[str]) -> dict:
    """Returns a copy of a dict without specified keys for logging.

    :param d: dictionary
    :param exclude_keys: keys to exclude
    :return: dictionary without keys to exclude
    """
    return {k: v for k, v in d.items() if k not in exclude_keys}
