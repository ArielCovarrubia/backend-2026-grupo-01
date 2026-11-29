def normalizar_espacios(value: str) -> str:
    """Trim and collapse whitespace in user supplied names."""
    return " ".join(value.split())
