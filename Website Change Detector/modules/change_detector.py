import hashlib
import re


def normalize_content(content):

    cleaned_content = []

    for item in content:

        text = re.sub(
            r"\s+",
            " ",
            str(item)
        ).strip()

        if text:
            cleaned_content.append(text)

    return cleaned_content


def generate_hash(content):

    normalized_content = normalize_content(
        content
    )

    combined_text = "\n".join(
        normalized_content
    )

    hash_value = hashlib.sha256(
        combined_text.encode("utf-8")
    ).hexdigest()

    return hash_value


def has_changed(old_hash, new_hash):

    if old_hash != new_hash:

        return True

    return False