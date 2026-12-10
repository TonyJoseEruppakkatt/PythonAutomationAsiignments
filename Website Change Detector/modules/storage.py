import json
from pathlib import Path


def load_previous_data(file_path):

    file_path = Path(file_path)

    if not file_path.exists():

        return {}

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    return data


def save_previous_data(file_path, data):

    file_path = Path(file_path)

    file_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        file_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )


def append_history(file_path, change):

    file_path = Path(file_path)

    file_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    history = []

    if file_path.exists():

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            history = json.load(file)

    history.append(change)

    with open(
        file_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            history,
            file,
            indent=4,
            ensure_ascii=False
        )