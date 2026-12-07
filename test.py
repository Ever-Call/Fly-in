#!/usr/bin/env python3
import re

line = " [zone=restricted color=red max_drones=2]"
# rest = re.match(r"^\s*(start_hub|hub|end_hub):\s+([^\s]+)\s+\d+\s+\d+(\s+\[)", line)
rest = re.match(r"\s+\[([^\]]+)\]\s*", line)
print(rest.group(1))
words = rest.group(1).split()
print(words)
# print(line)
# print(line[rest.end():])
#
# teste = "^\s*(start_hub|hub|end_hub):\s+([^\s-]+)\s+(-?\d+)\s+(-?\d+)(?:\s+\[([^\[\]]*)\])?\s*$"
