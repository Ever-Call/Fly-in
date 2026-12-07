from data_structure import Graph
from parser_input import init_parser


def main():
    try:
        graph = Graph()
        init_parser(graph)
    except Exception as e:
        print(e)
