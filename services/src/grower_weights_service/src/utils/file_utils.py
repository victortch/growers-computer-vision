def parse_filename(stem: str) -> tuple[str, str]:
    parts = stem.split("_")
    date_part = parts[0] if parts else "unknown"
    image_name = "_".join(parts[2:]) if len(parts) >= 4 else stem
    return date_part, image_name
