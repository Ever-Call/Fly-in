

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
        self.drones: list[Drone] = []
        self.connections: list[Connection] = []
        self.distance = -1


class Connection:
    def __init__(self) -> None:
        self.zone_a: Zone
        self.zone_b: Zone
        self.drones: list[Drone] = []
        # self.hover: list[Drone] = []
        # self.flying: list[Drone] = []
        self.max_link_capacity: int = 1

    def other_end(self, current: Zone) -> Zone:
        return self.zone_b if current is self.zone_a else self.zone_a


class Graph:
    def __init__(self) -> None:
        self.zones: dict[str, Zone] = {}
        self.connections: list[Connection] = [] # talvez isto não seja necessario 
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
    
    # def bfs(self):
    #     self.zones


class FlowEdge():
    def __init__(self, to_zone: FlowNode, capacity: int, is_residual: bool, conn: Connection | None) -> None:
        self.to_zone = to_zone
        self.flow = 0
        self.is_residual = is_residual
        self.reverse_edge: FlowEdge
        self.capacity = capacity
        self.conn: Connection | None = conn


class FlowNode():
    def __init__(self, zone: Zone) -> None:
        self.zone = zone
        self.is_in_or_out: bool

# class ReverseFlowEdge():
#     def __init__(self, to_zone: str, capacity: int, is_residual: bool) -> None:
#         self.to_zone = to_zone
#         self.is_residual = is_residual
#         self.reverse_edge: FlowEdge
#         self.capacity = capacity

# class ResidualZone():
#     def __init__(self) -> None:
#         self.zone: Zone


class FlowNetwork():
    def __init__(self, start_hub: Zone, end_hub: Zone) -> None:
        self.adj: dict[FlowNode, list[FlowEdge]] = {}
        self.out_flow_nodes: dict[Zone, FlowNode] = {}
        self.in_flow_nodes: dict[Zone, FlowNode] = {}
        self.start_hub: Zone = start_hub
        self.end_hub: Zone = end_hub
        self.start_flow_node: FlowNode
        self.end_flow_node: FlowNode

    def create_adj(self) -> None:
        visited: list[Connection] = []
        queue = [self.start_hub]
        while queue:
            curr = queue.pop(0)
            for conn in curr.connections:
                if not visited or conn not in visited:
                    neighbor = conn.zone_a if conn.zone_a != curr else conn.zone_b
                    queue.append(neighbor)
                    self.add_edge(curr, neighbor, conn)
                    visited.append(conn)

    def add_edge(self, u: Zone, v: Zone, conn: Connection) -> None:
        # aqui assumimos que u -> v
        # temos que pensar que na maior parte do tempo as zonas u e v são zonas intermediarias, então
        # quase sempre u_out -> v_in
        # outra coisa, o in e out de u sempre vão existir, o que não existe é o in e out de v
        # dicionarios: flow_node_out[zona]     flow_node_in[zona]
        source = None
        dest = None
        if u.zone_type == "blocked" or v.zone_type == "blocked":
            return
        if u != self.start_hub:
            # flow_node_u_in = FlowNode(u)
            # flow_node_u_out = FlowNode(u)
            # self.in_flow_nodes[u] = flow_node_u_in
            # self.out_flow_nodes[u] = flow_node_u_out
            # flow_edge_u_in_to_u_out = FlowEdge(flow_node_u_out, u.max_drones, False, conn)
            # flow_edge_u_out_to_u_in = FlowEdge(flow_node_u_in, 0, True, conn)
            #
            # flow_edge_u_in_to_u_out.reverse_edge = flow_edge_u_out_to_u_in
            # flow_edge_u_out_to_u_in.reverse_edge = flow_edge_u_in_to_u_out
            #
            # self.adj.setdefault(flow_node_u_in, []).append(flow_edge_u_in_to_u_out)
            # self.adj.setdefault(flow_node_u_out, []).append(flow_edge_u_out_to_u_in)

            # source = flow_node_u_out

            source = self.out_flow_nodes[u]
        else:
            source = FlowNode(u)
            self.start_flow_node = source
        if v != self.end_hub:
            flow_node_v_in = FlowNode(v)
            flow_node_v_out = FlowNode(v)
            flow_edge_v_in_to_v_out = FlowEdge(flow_node_v_out, v.max_drones, False, None)
            flow_edge_v_out_to_v_in = FlowEdge(flow_node_v_in, 0, True, None)
            self.in_flow_nodes[v] = flow_node_v_in
            self.out_flow_nodes[v] = flow_node_v_out

            flow_edge_v_in_to_v_out.reverse_edge = flow_edge_v_out_to_v_in
            flow_edge_v_out_to_v_in.reverse_edge = flow_edge_v_in_to_v_out

            self.adj.setdefault(flow_node_v_in, []).append(flow_edge_v_in_to_v_out)
            self.adj.setdefault(flow_node_v_out, []).append(flow_edge_v_out_to_v_in)

            dest = self.in_flow_nodes[v]
        else:
            dest = FlowNode(v)
            self.end_flow_node = dest

        edge_source_to_dest = FlowEdge(source, conn.max_link_capacity, False, conn)
        edge_dest_to_source = FlowEdge(dest, 0, True, conn)
        edge_source_to_dest.reverse_edge = edge_dest_to_source
        edge_dest_to_source.reverse_edge = edge_source_to_dest
        self.adj.setdefault(source, []).append(edge_source_to_dest)
        self.adj.setdefault(dest, []).append(edge_dest_to_source)

    def max_flow(self) -> None:
        total_flow = 0
        while True:
            # A cada loop a bfs encontra o menor caminho da end_hub ate start_hub
            parent: dict[FlowNode, tuple[FlowNode, FlowEdge]] = {}
            queue: list[FlowNode] = [self.start_flow_node]
            visited: list[FlowNode] = [self.start_flow_node]
            while queue and self.end_flow_node not in visited:
                u = queue.pop(0)
                for edge in self.adj[u]:
                    if edge.to_zone not in visited and edge.capacity > 0:
                        visited.append(edge.to_zone)
                        parent[edge.to_zone] = (u, edge)
                        queue.append(edge.to_zone)

            if self.end_flow_node not in visited:
                # raise GraphLogic(Not exist a valid path of self.start_hub)
                break

            # buscamos o menor gargalo do menor caminho encontrado pela bfs
            bottleneck = parent[self.end_flow_node][1].capacity
            curr = self.end_flow_node
            while curr != self.start_hub:
                prev_zone, edge = parent[curr]
                curr = prev_zone
                if edge.capacity < bottleneck:
                    bottleneck = edge.capacity

            curr = self.end_flow_node
            while curr != self.start_hub:
                prev_zone, edge = parent[curr]
                curr = prev_zone
                if not edge.is_residual:
                    edge.capacity -= bottleneck
                    edge.flow += bottleneck
                    edge.reverse_edge.capacity += bottleneck
                else:
                    edge.capacity -= bottleneck
                    edge.reverse_edge.capacity += bottleneck
                    edge.reverse_edge.flow -= bottleneck
            total_flow += bottleneck



# Proximos passos:
# criar um classe Drone
# De alguma maneira preciso que os drones se movam de forma paralela, quase como se soubessem se movimentar sozinhas
# cada movimento do drone é 1 turno, se todos os drones se movimentares uma unica vez ao mesmo tempo o custo é 1 turno
# tenho que levar em conta os limites da arestas e nós que podemos suportar um maximo de drones
# os drones não podem colidir
# Os drones por principio devem seguir onde o fluxo é maior? isso não implica que eese seja o ideal para o menor numero de turno
# - fluxo me diz quantos drones posso enviar para todos os lados sem ter medo que os drones estejam indo para um caminnho sem saida
# podemos pensar que o fluxo significa o maximo de drones que podem passar naquele caminho, e psso usar outro algoritmos que encontre um menor caminho,
# respeitando assim o fluxo, qual algoritmo olharia para o fluxo? posso pensar fluxo sendo como peso, então
# ------------
# Cria a estrutura do drone e as functions dele, uma function move
# De alguma maneira os drones tem que ser representado no grafo
# Os drones tem que obedecer, alem das regras do grafo, o fluxo
# -------------
# De alguma maneira todos os movimentos tem que aparecer em ordem no final gerando o texto o terminal
# De alguma maneira cada drone deve saber o caminho ate o end_hub 

# A primeira coisa a se fazer agora é criar um estrtura para que os drones possam passar pelas zones e conncetions,
# alem disso tbm é necessario que um drone saiba que esta indo pelo menor caminho possivel o fluxo permite
#
# o que seria uma função mover o drone?
# temos a opção onde mover seria um metodo de drone e a outra opção é a função mover receber como parametro um drone
# se mover for um metodo direto:
# - cada drone terá que ter acesso do grafo como aresta e zona
# - cada drone vai ter cacular o proprio caminho até a end_zone
# - a parada vai ser decidida quando todos os drones chegarem na end_zone


class Drone:
    def __init__(self, name: str, id: int) -> None:
        self.name = f"name{id}"
        self.id = id
        self.wait_turns = 0
        self.position: Zone | FlowEdge
        self.short_path: list[Zone] | None = None
        self.dest: Zone


