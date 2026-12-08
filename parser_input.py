import re

from data_structure import Connection, Graph, Zone

NB_DRONES: re.Pattern[str] = re.compile(r"\s*nb_drones:\s+(\d+)")
KEYWORD: re.Pattern[str] = re.compile(r"\s*(start_hub|end_hub|hub|connection):")
# KEYWORD_CONN: re.Pattern[str] = re.compile(r"\s*connection:")
NAME_HUB: re.Pattern[str] = re.compile(r"\s+([^\s-]+)(?=\s)")
COORD_HUB: re.Pattern[str] = re.compile(r"\s+(-?\d+)")
METADATA: re.Pattern[str] = re.compile(r"\s+\[([^\[\]]*)\]\s*$")
METADATA_FORMAT: re.Pattern[str] = re.compile(r"\s*([^=\s-]+=[^\s-]+)+")
# METADATA_HUB_0: re.Pattern[str] = re.compile(r"(\s*zone=(normal|blocked|priority|restricted))?")
# METADATA_HUB_1: re.Pattern[str] = re.compile(r"(\s*color=)?")
METADATA_CONN: re.Pattern[str] = re.compile(r"\s*max_link_capacity=(-?\d+)\s*$")
# META_CON: re.Pattern[str] = re.compile(r"\s+\[([^\[\]]*)\]\s*$")
EDGE: re.Pattern[str] = re.compile(r"\s+([^-\s]+)-([^-\s]+)")
IS_END: re.Pattern[str] = re.compile(r"\s*$")


class MapSyntaxError(Exception):
    """Raised when a line violates syntax rules."""


class LineScanner:
    """Sequential regex reader that tracks cursor position on a line."""

    def __init__(self, line_num: int, line: str) -> None:
        """Initialize scanner at index 0 of the given line."""
        self.line_num = line_num + 1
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

    def is_at_end(self) -> bool:
        return True if IS_END.match(self.line, self.line_pos) else False


def init_parser(graph: Graph):
    i = 0
    lines: list[str] = []
    with open("test.txt") as f:
        lines = f.read().splitlines()
    while True:
        clean_line = lines[i].split("#", 1)[0]
        if not clean_line.strip():
            i += 1
            continue
        line_scanner = LineScanner(i, clean_line)
        nb_drones = line_scanner.consume(NB_DRONES, "Keyword 'nb_drones' not found").group(1)
        graph.nb_drones = int(nb_drones)
        break
    i += 1
    while i < len(lines):
        clean_line = lines[i].split("#", 1)[0]
        if not clean_line.strip():
            i += 1
            continue
        line_scanner = LineScanner(i, clean_line)
        keyword = line_scanner.consume(KEYWORD, "The keyword must be one of (start_hub, hub, end_hub, connection)")
        if keyword.group(1) in ("start_hub", "hub", "end_hub"):
            name = line_scanner.consume(NAME_HUB, "The name must not have '-'").group(1)
            x = line_scanner.consume(COORD_HUB, "The coordinates of x must be positive integers").group(1)
            y = line_scanner.consume(COORD_HUB, "The coordinates of y must be positive integers")
            zone = Zone(name, int(x), int(y.group(1)))
            if keyword.group(1) == "start_hub":
                zone.is_start = True
            elif keyword.group(1) == "end_hub":
                zone.is_end = True
            # zone.is_start = True if keyword.group(1) == "start_hub" else False
            # print(line_scanner.is_at_end())
            if not line_scanner.is_at_end():
                metadata = line_scanner.consume(METADATA, "Metada not well defined").group(1)
                # print(metadata)
                # dict_metadata = {key: value for item in metadata.split() for key, value in [item.split("=")]}
                for item in metadata.split():
                    line_scanner.line = item
                    line_scanner.line_pos = 0
                    line_scanner.consume(METADATA_FORMAT, "Metadata not in format <parameter=value>")
                    key, value = item.split("=")
                    if key == "zone" and ("normal, priority, restricted, blocked") in value:
                        zone.zone_type = value
                    elif key == "color":
                        zone.color = value
                    elif key == "max_drones" and int(value) >= 0:
                        zone.max_drones = int(value)
                    else:
                        raise Exception("Metadata incorrect")
            # line_scanner.consume(IS_END, "Line with too many parameters")
            # print(zone.name)
            graph.add_zone(zone)
            i += 1
        if keyword.group(1) == "connection":
            edge = line_scanner.consume(EDGE, "The connection must be 'zone1-zone2'")
            zone_a = edge.group(1)
            zone_b = edge.group(2)
            conn = Connection(graph.zones[zone_a], graph.zones[zone_b])
            # print(line_scanner.is_at_end())
            if not line_scanner.is_at_end():
                metadata = line_scanner.consume(METADATA, "Metadata not well defined").group(1)
                max_link_capacity = line_scanner.consume(METADATA_CONN, "Metadata not well defined part 2").group(1)
                conn.max_link_capacity = int(max_link_capacity)
            # print(conn.zone_a.name, conn.zone_b.name)
            graph.add_connection(conn)
            i += 1
