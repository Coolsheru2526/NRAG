import hashlib


def summarize_messages(messages: list[str], maximum_chars: int = 2000) -> dict:
    content = "\n".join(message.strip() for message in messages if message.strip())
    summary = content[-maximum_chars:]
    return {
        "text": summary,
        "source_range": f"0:{len(messages)}",
        "content_hash": hashlib.sha256(content.encode()).hexdigest(),
    }
