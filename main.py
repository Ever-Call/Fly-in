#!/usr/bin/env python3
from data_structure import FlowNetwork, Graph
from parser_input import init_parser


def main():
    try:
        graph = Graph()
        flow_network = FlowNetwork(graph.start_zone.name, graph.end_zone.name)
        init_parser(graph)
        print_graph(graph)
    except Exception as e:
        print(f"[{type(e).__name__}] {e}")
        # print(type(e))
    # except ValueError as e:
    #     print("Metadata not in format expected")

def print_graph(graph: Graph):
        print("nb_drones:", graph.nb_drones)
        print("start_zone:", graph.start_zone.name)
        print("end_zone:", graph.end_zone.name)
        print("-------Zones-------")
        for key in graph.zones.keys():
            print(f"{graph.zones[key].name} [x={graph.zones[key].x} y={graph.zones[key].y} color={graph.zones[key].color} max_drones={graph.zones[key].max_drones}, zone_type={graph.zones[key].zone_type}]")
        print("-------connections-------")
        for conn in graph.connections:
            print(f"{conn.zone_a.name}-{conn.zone_b.name} [max_link_capacity={conn.max_link_capacity}]")


main()
