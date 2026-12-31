from os import lchown

from data_structure import Drone, FlowEdge, FlowNetwork, Graph, Zone


class FlyIn:
    # IMPORTANTE: neste projeto, meu conceito de fluxo mudou, o que antes era:
    # - quantos drones podem chegar até a zona de destino
    # agora é:
    # - quantos drones podem atravessar pela aresta, sendo que o fluxo já calculou as capacidades tanto da aresta quanto da zona de destino
    # o que um fluxo quer dizer quando temos uma zona restricted?
    # R: uma coisa que podemos afirmar uma parte do fluxo foi comprometida, pois quando um ou varios dornes viajarem eles irão
    # estacionar na aresta, então posso afirmar que no minimo o fluxo me diz quantos drones podem estar na aresta e só serão liberados
    # quando sairem da aresta
    # O que um fluxo quer dizer quanto temos uma zona normal?
    # R: o fluxo me diz quantos drones podem chegar até a zona de destino ao mesmo tempo, então o fluxo é liberado no mesmo turno
    # LEMBRE-SE: o fluxo já calculou o maximo que drones que pode passar nas arestas e zonas, e temos verificadores quando estão cheios ou vazio tendo como limite o fluxo
    def __init__(self, drones, graph: Graph, flow_network: FlowNetwork) -> None:
        self.drones: list[Drone] = drones
        self.turn: int = 0
        self.graph: Graph = graph
        self.flow_network: FlowNetwork = flow_network

    def start(self):
        self.graph.zones["start_zone"].drones = self.drones
        # estes loops em ordem garantem que drones na frente não colidam com as detras eu acho, é necessario pensar.....
        while len(self.graph.zones["end_zone"].drones) < len(self.drones):
            for drone in self.drones:
                self.move(drone)


    def search_short_path(self, drone: Drone):


    def move(self, drone: Drone) -> None:
        # uma vez feita a linha de baixo, então signfica que já lidamos com casos de zonas com prioridade ou bloqueadas, zonas e conections sem espaço
        # todos os casos em que é necessário chamar self.search_short_path é:
        # - na primeira vez
        # - quando o destino seja uma zona normal ou restricted mas o numero de drones já esta no maximo que o fluxo permite
        # - quando o destino é uma flow_edge e o numero de drones já alcansou o numero maximo de drones que a connection permite
        if drone.short_path is None or (isinstance(drone.dest, Zone) and drone.dest.):
            # o numero de drones que podem atravesar ao mesmo tempo numa connection é definido pela connection.max_link mas
            # alem disso, cada drone precisa saber 
            # ==========
            # para resolver problemas do fluxo que só olha para as capacidades das zonas, eu posso
            # pegar o minimo entre fluxo do flow_edge e max_link_capacity da connection e assim ter um fluxo mais realista
            # ainda tem problemas em como ficaria com zona restricted que exigem 2 turnos, como o fluxo deveria se comportar nesse caso?
            # R: talvez pegar o minimo não afete nada, por causa que o edmons karp já garante de certa forma um minimo de fluxo possivel
            # verifique outros casos onde o drones vem para uma zona restrita de diferentes  formas
            # ==========
            self.search_short_path(drone)
        # drone.position.drones.remove(drone) provavelmente vou apagar esta linha!!!!!
        if isinstance(drone.position, Zone) and drone.short_path is not None:
            drone.dest = drone.short_path.pop(0)
        # por enquanto estou pensando nos casos onde tudo esta livre zonas ou connections, mas
        # quem deveria cuidar deveria ser self.move no caso incial, mas é sempre preciso fazer um teste se
        # as coisas estão livre
        # if isinstance(drone.position, Zone) and drone.dest.zone_type == "restricted" and drone.wait_turns == 0:
        if isinstance(drone.position, Zone) and drone.dest.zone_type == "restricted":
            # drone.wait_turns += 1
            flow_edge = next((flow_edge for flow_edge in self.flow_network.adj[drone.position] if flow_edge.to_zone == drone.dest))
            if len(flow_edge.conn.drones) < flow_edge.flow:
                flow_edge.conn.drones.append(drone)
                drone.position.drones.remove(drone)
                drone.position = flow_edge
            # aqui deveria ser algo como print(drone.position)
        if isinstance(drone.position, FlowEdge):
            # aqui em teoria não precisa de nenhuma verificação de que o dest tem capacidade para
            # receber um drone, pois já foi garantido anteriormente pelo fluxo ou seja no if de cima
            drone.position.to_zone.drones.append(drone)
            drone.position.conn.drones.remove(drone)
            # aqui deveria ser algo como print(drone.position)
        if isinstance(drone.position, Zone) and drone.dest.zone_type in ("normal", "priority"):
            
        self.flow_network.adj[]
        
# caso onde dest é restrict:
# - o destino tem zona restricted então o drone precisa esperar 1 turno na aresta antes de ir direto para o destino
# - O drone precisa se movimentar da aresta para o destino
# caso normal:
# - ir direto para destino de zona




