def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def inflated_manhattan(factor=2.0):
    def h(a, b):
        return factor * manhattan(a, b)
    h.__name__ = f"inflated_manhattan_x{factor}"
    return h
