#!/usr/bin/env python3
from data_structure import Graph
from parser_input import init_parser


def main():
    try:
        graph = Graph()
        init_parser(graph)
        print(graph)
        print(graph.connections)
        print(graph.zones)
    except Exception as e:
        print(e)

main()
