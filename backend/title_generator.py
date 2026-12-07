
import re


def generate_conversation_title(message: str) -> str:
    """
    Generate a short conversation title from the user's first message.
    """
    title = " ".join(message.strip().split())

    # Remove common punctuation at the end.
    title = title.rstrip(" .?!")

    # Keep titles concise.
    if len(title) > 55:
        title = title[:52].rsplit(" ", 1)[0] + "..."

    # Capitalize the first character.
    if title:
        title = title[0].upper() + title[1:]

    return title or "New Chat"
