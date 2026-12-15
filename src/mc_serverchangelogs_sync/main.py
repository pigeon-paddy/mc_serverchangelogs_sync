#!/usr/bin/env python3

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Type

import yaml


from parser.file_handler import initMarkdown, require_env


# ---------------------------------------------------------------------------
# Text components
# ---------------------------------------------------------------------------

def component(text="", **kwargs):
    result = {"text": text}
    result.update(kwargs)
    return result


def serialize(component_data):
    """
    Convert a Minecraft component into the JSON string that
    Server Changelogs expects.

    IMPORTANT:
    This returns:
        {"text":"Hello"}

    NOT:
        "{\"text\":\"Hello\"}"
    """

    return json.dumps(
        component_data,
        ensure_ascii=False,
        separators=(",", ":")
    )


def parse_inline(text):
    """
    Convert basic Markdown inline formatting into Minecraft
    JSON components.

    Supported:
      **bold**
      __bold__
      *italic*
      _italic_
      `code`
      ~~strikethrough~~
    """

    parts = []

    pattern = re.compile(
        r"""
        (\*\*(.+?)\*\*) |
        (__([^\n]+?)__) |
        (\*(.+?)\*) |
        (_([^\n]+?)_) |
        (`(.+?)`) |
        (~~(.+?)~~)
        """,
        re.VERBOSE
    )

    pos = 0

    for match in pattern.finditer(text):

        if match.start() > pos:
            parts.append(
                component(text[pos:match.start()])
            )

        if match.group(1):
            parts.append(
                component(
                    match.group(2),
                    bold=True
                )
            )

        elif match.group(3):
            parts.append(
                component(
                    match.group(4),
                    bold=True
                )
            )

        elif match.group(5):
            parts.append(
                component(
                    match.group(6),
                    italic=True
                )
            )

        elif match.group(7):
            parts.append(
                component(
                    match.group(8),
                    italic=True
                )
            )

        elif match.group(9):
            parts.append(
                component(
                    match.group(10),
                    color="gray"
                )
            )

        elif match.group(11):
            parts.append(
                component(
                    match.group(12),
                    strikethrough=True
                )
            )

        pos = match.end()

    if pos < len(text):
        parts.append(
            component(text[pos:])
        )

    if not parts:
        parts.append(
            component(text)
        )

    if len(parts) == 1:
        return serialize(parts[0])

    return serialize({
        "extra": parts,
        "text": ""
    })


# ---------------------------------------------------------------------------
# Markdown line conversion
# ---------------------------------------------------------------------------

def markdown_line_to_component(line):
    line = line.rstrip()

    # Empty line
    if not line.strip():
        return serialize(
            component("")
        )

    # Horizontal rule
    if re.fullmatch(
        r"\s*([-*_])(?:\s*\1){2,}\s*",
        line
    ):
        return serialize(
            component(
                "━━━━━━━━━━━━━━━━━━━━",
                color="dark_gray"
            )
        )

    # Heading
    heading = re.match(
        r"^(#{1,6})\s+(.+)$",
        line
    )

    if heading:
        level = len(heading.group(1))
        text = heading.group(2)

        colors = {
            1: "gold",
            2: "aqua",
            3: "yellow",
            4: "white",
            5: "white",
            6: "white",
        }

        return serialize(
            component(
                text,
                bold=True,
                color=colors[level]
            )
        )

    # Block quote
    quote = re.match(
        r"^\s*>\s?(.*)$",
        line
    )

    if quote:
        return serialize(
            component(
                f"│ {quote.group(1)}",
                color="gray",
                italic=True
            )
        )

    # Unordered list
    bullet = re.match(
        r"^\s*[-*+]\s+(.+)$",
        line
    )

    if bullet:
        parsed = json.loads(
            parse_inline(bullet.group(1))
        )

        if "extra" in parsed:
            parsed["extra"].insert(
                0,
                component(
                    "• ",
                    color="gray"
                )
            )

            return serialize(parsed)

        return serialize({
            "extra": [
                component(
                    "• ",
                    color="gray"
                ),
                parsed
            ],
            "text": ""
        })

    # Ordered list
    numbered = re.match(
        r"^\s*(\d+)\.\s+(.+)$",
        line
    )

    if numbered:
        parsed = json.loads(
            parse_inline(numbered.group(2))
        )

        prefix = component(
            f"{numbered.group(1)}. ",
            color="gray"
        )

        if "extra" in parsed:
            parsed["extra"].insert(
                0,
                prefix
            )

            return serialize(parsed)

        return serialize({
            "extra": [
                prefix,
                parsed
            ],
            "text": ""
        })

    # Normal line
    return parse_inline(line)


# ---------------------------------------------------------------------------
# Date parsing
# ---------------------------------------------------------------------------

def parse_entry_date(date_text):
    """
    Supported:

        1.10.2026
        01.10.2026
        1.10.2026 18:30
        1.10.2026 18:30:45

    Missing time = 00:00:00 UTC.
    """

    date_text = date_text.strip()

    formats = [
        "%d.%m.%Y %H:%M:%S",
        "%d.%m.%Y %H:%M",
        "%d.%m.%Y",
    ]

    for fmt in formats:
        try:
            dt = datetime.strptime(
                date_text,
                fmt
            )

            dt = dt.replace(
                tzinfo=timezone.utc
            )

            return (
                dt.isoformat(
                    timespec="microseconds"
                ).replace(
                    "+00:00",
                    "Z"
                )
            )

        except ValueError:
            pass

    raise ValueError(
        f"Invalid date '{date_text}'. "
        "Use DD.MM.YYYY, DD.MM.YYYY HH:MM, "
        "or DD.MM.YYYY HH:MM:SS."
    )


# ---------------------------------------------------------------------------
# Parse Markdown entries
# ---------------------------------------------------------------------------

def parse_entries(markdown):
    """
    A new changelog entry starts with:

        # Title (DD.MM.YYYY)

    or:

        # Title (DD.MM.YYYY HH:MM)

    or:

        # Title (DD.MM.YYYY HH:MM:SS)
    """

    lines = (
        markdown
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .split("\n")
    )

    heading_pattern = re.compile(
        r"""
        ^#\s+
        (.+?)
        \s*
        \(
            (
                \d{1,2}\.\d{1,2}\.\d{4}
                (?:
                    \s+
                    \d{1,2}:\d{2}
                    (?::\d{2})?
                )?
            )
        \)
        \s*$
        """,
        re.VERBOSE
    )

    entries = []
    current = None

    for line in lines:

        match = heading_pattern.match(line)

        if match:

            if current is not None:
                entries.append(current)

            current = {
                "title": match.group(1).strip(),
                "date": match.group(2).strip(),
                "content": []
            }

            continue

        # Ignore anything before first dated heading.
        if current is None:
            continue

        current["content"].append(line)

    if current is not None:
        entries.append(current)

    return entries


# ---------------------------------------------------------------------------
# Generate Server Changelogs YAML
# ---------------------------------------------------------------------------

def generate_yaml(markdown, author):

    entries = parse_entries(markdown)

    if not entries:
        raise ValueError(
            "No changelog entries found.\n\n"
            "Example:\n\n"
            "# MC bot (1.10.2026)\n"
            "adding new bot"
        )

    output_entries = []

    for entry in entries:

        recorded_at = parse_entry_date(
            entry["date"]
        )

        serialized_lines = []

        # ---------------------------------------------------------------
        # Heading
        # ---------------------------------------------------------------
        #
        # Important:
        # The heading itself becomes the first serialized line.
        #
        # Example:
        #
        # # MC bot (1.10.2026)
        #
        # becomes:
        #
        # {"text":"MC bot","bold":true,"color":"gold"}
        #
        # ---------------------------------------------------------------

        serialized_lines.append(
            serialize(
                component(
                    entry["title"],
                    bold=True,
                    color="gold"
                )
            )
        )

        # ---------------------------------------------------------------
        # Body
        # ---------------------------------------------------------------

        for line in entry["content"]:

            serialized_lines.append(
                markdown_line_to_component(
                    line
                )
            )

        # Remove trailing empty lines
        empty_component = serialize(
            component("")
        )

        while (
            serialized_lines
            and serialized_lines[-1] == empty_component
        ):
            serialized_lines.pop()

        output_entries.append({
            "recordedAt": recorded_at,
            "author": f'"{author}"',
            "playersRead": [],
            "serializedLines": serialized_lines
        })

    return yaml.safe_dump(
        {
            "entries": output_entries
        },
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
        width=10_000
    )



    
# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description=(
            "Convert Markdown changelogs into "
            "Server Changelogs YAML."
        )
    )

    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        help="Input Markdown file"
    )

    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output YAML file"
    )

    args = parser.parse_args()

    author_name = require_env("AUTHOR_NAME")
    
    # --------------------------------------------------
    # Input path
    # --------------------------------------------------
    
    if not args.input:
        base_path = require_env("MD_BASE_PATH")
        input_path = initMarkdown(base_path)
    
        if input_path is None:
            return 1
    
        print("Using .env input base path", input_path)
    
    else:
        input_path = args.input
    
    # Always ensure pathlib.Path
    input_path = Path(input_path)
    
    # --------------------------------------------------
    # Output path
    # --------------------------------------------------
    
    if not args.output:
        output_path = input_path.with_name(
            input_path.stem + "_converted.yml"
        )
    
        print("Saving at same directory", output_path)
    
    else:
        output_path = Path(args.output)
    
    # --------------------------------------------------
    # Read Markdown
    # --------------------------------------------------
    
    markdown = input_path.read_text(
        encoding="utf-8"
    )
    
    # --------------------------------------------------
    # Generate YAML
    # --------------------------------------------------
    
    try:
        result = generate_yaml(
            markdown,
            author_name
        )
    
    except ValueError as exc:
        print(
            f"Error: {exc}",
            file=sys.stderr
        )
        return 1
    
    # --------------------------------------------------
    # Write output
    # --------------------------------------------------
    
    output_path.write_text(
        result,
        encoding="utf-8"
    )
    
    print(f"Generated: {output_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())