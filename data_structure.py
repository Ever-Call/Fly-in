class Zone:
    def __init__(
            self, name: str, x: int, y: int, zone_type: str = "normal",
            color: str | None = None, is_start: bool = False,
            is_end: bool = False, max_drones: int | None = 1) -> None:
        self.name: str = name
        self.x = x
        self.y = y
        self.zone_type = zone_type
        self.color = color
        self.is_start = is_start
        self.is_end = is_end
        self.max_drones = max_drones
        self.connections: list[Connection] = []


class Connection:
    def __init__(self, zone_a: Zone, zone_b: Zone,
                 max_link_capacity: int = 1) -> None:
        self.zone_a = zone_a
        self.zone_b = zone_b
        self.max_link_capacity = max_link_capacity

    def other_end(self, current: Zone):
        return self.zone_b if current is self.zone_a else self.zone_a


class Graph:
    def __init__(self,) -> None:
        self.zones: dict[str, Zone] = {}
        self.connections: list[Connection] = []
        self.nb_drones: int | None = None
        self.start_zone: Zone | None = None
        self.end_zone: Zone | None = None

    def add_zone(self, zone: Zone):
        self.zones[zone.name] = zone
        if zone.is_start:
            self.start_zone = zone
        elif zone.is_end:
            self.end_zone = zone

    def add_connection(self, conn: Connection):
        self.connections.append(conn)
        conn.zone_a.connections.append(conn)
        conn.zone_b.connections.append(conn)
