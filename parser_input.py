import re

from data_structure import Graph

KEYWORD_NB_DRONES: re.Pattern[str] = re.compile(r"\s*nb_drones:")
KEYWORD: re.Pattern[str] = re.compile(r"\s*(start_hub|end_hub|hub|connection):")
# KEYWORD_CONN: re.Pattern[str] = re.compile(r"\s*connection:")
NAME_HUB: re.Pattern[str] = re.compile(r"\s+([^\s-]+)(?=\s|$)")
COORD_HUB: re.Pattern[str] = re.compile(r"\s+(-?\d+)")
METADATA: re.Pattern[str] = re.compile(r"\s+\[([^\[\]]*)\]\s*$")
# META_CON: re.Pattern[str] = re.compile(r"\s+\[([^\[\]]*)\]\s*$")
EDGE: re.Pattern[str] = re.compile(r"\s+([^-]+-[^-]+)")
END_: re.Pattern[str] = re.compile(r"\s*$")

class MapSyntaxError(Exception):
    """Raised when a line violates syntax rules."""


class LineScanner:
    """Sequential regex reader that tracks cursor position on a line."""

    def __init__(self, line_num: int, line: str) -> None:
        """Initialize scanner at index 0 of the given line."""
        self.line_num = line_num
        self.line = line
        self.line_pos = 0

    def consume(self, pattern: re.Pattern, error_msg: str) -> re.Match[str]:
        # if self.line.startswith("#"):
        #     return
        match = pattern.match(self.line, self.line_pos)
        if match is None:
            bad_part = self.line[self.line_pos:].strip() or "<end of line>"
            raise MapSyntaxError(
                f"Line {self.line_num}: {error_msg} "
                f"(near '{bad_part}')"
            )
        self.line_pos = match.end()
        return match


def init_parser(graph: Graph):
    try:
        i = 0
        text = ""
        with open("test.py") as f:
            text = f.read()
        lines = text.splitlines()
        while True:
            clean_line = lines[i].split("#", 1)[0]
            if not clean_line.strip():
                i += 1
                continue
            line_scanner = LineScanner(i, clean_line)
            keyword = line_scanner.consume(KEYWORD_NB_DRONES, "Keyword 'nb_drones' not found")
            # ainda não cosumi o numero dentro da string....
            break
        i += 1
        while True:
            if lines[i].startswith("#") or not lines[i].strip():
                i += 1
                continue
            line_scanner = LineScanner(i, lines[i])
            keyword = line_scanner.consume(KEYWORD, "The keyword must be one of (start_hub, hub, end_hub, connection)")
            if keyword.group(1) in ("start_hub", "hub", "end_hub"):
                name = line_scanner.consume(NAME_HUB, "The name must not have '-'")
                x = line_scanner.consume(COORD_HUB, "The coordinates of x must be positive integers")
                y = line_scanner.consume(COORD_HUB, "The coordinates of y must be positive integers")
                metadata = line_scanner.consume(METADATA, "Metada not well defined")
                i += 1
            if keyword.group(1) == "connection":
                edge = line_scanner.consume(EDGE, "The edge must be 'vertex1-vertex2'")
                metadata = line_scanner.consume(METADATA, "Metadata not well defined")
                i += 1
    except Exception as e:
        print(e)

