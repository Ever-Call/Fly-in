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


class FlowEdge():
    def __init__(self, to_zone: str, capacity: int) -> None:
        self.to_zone = to_zone
        self.flow = 0
        self.reverse_edge: FlowEdge
        self.capacity = capacity


class FlowNetwork():
    def __init__(self, ) -> None:
        self.adj: dict[str, list[FlowEdge]] = {}

    def add_edge(self, conn: Connection):
        a: Zone = conn.zone_a
        b: Zone = conn.zone_b
        edge_a_to_b = FlowEdge(a.name, a.max_drones)
        edge_b_to_a = FlowEdge(b.name, 0)
        edge_a_to_b.reverse_edge = edge_b_to_a
        edge_b_to_a.reverse_edge = edge_a_to_b
        self.adj.setdefault(a.name, []).append(edge_a_to_b)
        self.adj.setdefault(b.name, []).append(edge_b_to_a)

    def max_flow(self) -> None:
        total_flow = 0
        while True:
            parent: dict[str, tuple[str, FlowEdge]] = {}
            queue: list[str] = ["start_hub"]
            visited: list[str] = []
            while queue and "end_hub" not in visited:
                u = queue.pop(0)
                for edge in self.adj[u]:
                    if edge.to_zone not in visited and edge.capacity > 0:
                        visited.append(edge.to_zone)
                        parent[edge.to_zone] = (u, edge)
                        queue.append(edge.to_zone)

            if "end_hub" not in visited:
                raise GraphLogic("Not exist a valid path of start_hub to end_hub")

            bottleneck = parent["end_hub"][1].capacity
            curr = "end_hub"
            while curr != "start_hub":
                prev_zone, edge = parent[curr]
                curr = prev_zone
                if edge.capacity < bottleneck:
                    bottleneck = edge.capacity

            curr = "end_hub"
            while curr != "start_hub":
                # tem coisas erradas ainda
                prev_zone, edge = parent[curr]
                edge.flow += bottleneck
                edge.capacity -= bottleneck
                edge.reverse_edge.capacity += bottleneck
            total_flow += bottleneck
