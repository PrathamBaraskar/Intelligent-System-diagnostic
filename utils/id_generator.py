from uuid import uuid4

def generate_id(prefix : str) -> str:
    """
    Generate a unique ID with a specified prefix.

    Examples:
        generate_id("CMD") -> CMD-A82F19D3
        generate_id("EV")  -> EV-72AB18C4
    """
    # check if prefix is valid 

    if not prefix or not prefix.strip():
        raise ValueError("ID prefix cannot be empty")

    # Normalize 

    prefix = prefix.strip().upper()

    # Generate a random uuid and take first 8 hhexadecimeal characters.

    unique_part = uuid4().hex[:8].upper()

    return f"{prefix}-{unique_part}"


