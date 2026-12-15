import os
import questionary
from pathlib import Path
# FILEHANDLER

from dotenv import load_dotenv
import os
from pathlib import Path



def searchMatch(PATH, file_ending=None, prompt="Search", directories=False):
    PATH = Path(PATH)

    if not PATH.is_dir():
        print(f"Folder does not exist: {PATH}")
        return None

    search = input(f"{prompt}: ").strip().lower()

    matches = [
        item
        for item in PATH.iterdir()
        if (
            item.is_dir() if directories
            else (
                item.is_file()
                and (
                    file_ending is None
                    or item.suffix.lower() == file_ending.lower()
                )
            )
        )
        and search in item.name.lower()
    ]

    matches.sort(key=lambda item: item.name.lower())

    if not matches:
        print("No matches found.")
        return None

    if len(matches) > 100:
        print(f"Found {len(matches)} matches. Showing first 100.")

    selected = questionary.select(
        "Select:",
        choices=[item.name for item in matches[:100]]
    ).ask()

    if selected is None:
        return None

    return PATH / selected


def selectWithRetry(
    PATH,
    file_ending=None,
    prompt="Search",
    directories=False,
    attempts=3
):
    for attempt in range(1, attempts + 1):
        print(f"\nAttempt {attempt}/{attempts}")

        selected = searchMatch(
            PATH,
            file_ending=file_ending,
            prompt=prompt,
            directories=directories
        )

        if selected is not None:
            return selected

    print(f"{attempts} unsuccessful attempts. Aborting.")
    return None
    
    
def initMarkdown(MK_FOLDER):
    print(
        f"Markdown Base-path: {MK_FOLDER}\n"
        "Select Markdown file:"
    )

    return selectWithRetry(
        MK_FOLDER,
        file_ending=".md",
        prompt="Search Markdown"
    )

    # USAGE:
    # base_path = Path(_opt_or_none("file") or require_env("MD_FILE_PATH"))
    #     path = initMarkdown(base_path)
    #     if path is None:
    #         return



def require_env(name: str) -> str:



    # Build absolute path relative to this script
    load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")
    print(os.getenv("AUTHOR_NAME"))  # prints value or None

    value = os.environ.get(name, "").strip()
    if not value:
        raise OSError(f"Missing {name}: set it in .env (see .env.example) or as an environment variable.")
    return value