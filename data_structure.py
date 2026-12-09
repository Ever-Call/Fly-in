class GraphLogic(Exception):
    """Serve para lançar exception que se relacionam com erros na estrutura do grafo com duplicatas de zona e aresta"""


class Zone:
    def __init__(
            self, name: str, x: int, y: int) -> None:
        self.name: str = name
        self.x = x
        self.y = y
        self.zone_type = "normal"
        self.color: None | str = None
        self.is_start = False
        self.is_end = False
        self.max_drones = 1
        self.connections: list[Connection] = []


class Connection:
    def __init__(self) -> None:
        self.zone_a: Zone
        self.zone_b: Zone
        self.max_link_capacity: int = 1

    def other_end(self, current: Zone) -> Zone:
        return self.zone_b if current is self.zone_a else self.zone_a


class Graph:
    def __init__(self,) -> None:
        self.zones: dict[str, Zone] = {}
        self.connections: list[Connection] = []
        self.nb_drones: int | None = None
        self.start_zone: Zone | None = None
        self.end_zone: Zone | None = None

    def add_zone(self, zone: Zone, line_num: int) -> None:
        if zone.name in self.zones:
            raise GraphLogic(f"Error on line {line_num}: Duplicate zone name '{zone.name}'")
        if any(zone.x == z.x and zone.y == z.y for z in self.zones.values()):
            raise GraphLogic(
                f"Error on line {line_num}: Duplicate coordinates ({zone.x}, {zone.y}) "
                f"for zone '{zone.name}'"
            )
        self.zones[zone.name] = zone
        if zone.is_start and self.start_zone is None:
            self.start_zone = zone
        elif zone.is_start and self.start_zone is not None:
            raise GraphLogic(f"Error on line {line_num}: attempted to add more than 1 start_hub zone")
        if zone.is_end and self.end_zone is None:
            self.end_zone = zone
        elif zone.is_end and self.end_zone is not None:
            raise GraphLogic(f"Error on line {line_num}: attempted to add more than 1 end_hub zone")

    def add_connection(self, conn: Connection, line_num: int, zone_a: str, zone_b: str) -> None:
        a = self.zones.get(zone_a)
        b = self.zones.get(zone_b)
        if a is None or b is None:
            raise GraphLogic(f"Error on line {line_num}: zones '{zone_a}' {'exist' if a else 'not exists'} and '{zone_b}' {'exist' if b else 'not exists'}")
        conn.zone_a = a
        conn.zone_b = b
        if conn.zone_a is conn.zone_b:
            raise GraphLogic(f"Error on line {line_num}: Self loop not allowed on zone '{conn.zone_a.name}'")
        for existing in conn.zone_a.connections:
            if existing.other_end(conn.zone_a) is conn.zone_b:
                raise GraphLogic(f"Error on line {line_num}: Duplicate connection {conn.zone_a.name}-{conn.zone_b.name}")

        self.connections.append(conn)
        conn.zone_a.connections.append(conn)
        conn.zone_b.connections.append(conn)
