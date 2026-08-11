"""
Layout du manoir
"""

DIRECTION_DELTAS = {
    "d": (1, 0),    # est
    "a": (-1, 0),   # ouest
    "w": (0, 1),    # nord
    "s": (0, -1),   # sud
}

OPPOSITE_DIRECTION = {"d": "a", "a": "d", "w": "s", "s": "w"}


def generate_room_graph(rng, rooms):
    shuffled = list(rooms)
    rng.shuffle(shuffled)

    positions = {shuffled[0]: (0, 0)}
    occupied = {(0, 0): shuffled[0]}

    for room in shuffled[1:]:
        candidates = []
        for x, y in positions.values():
            for dx, dy in DIRECTION_DELTAS.values():
                cell = (x + dx, y + dy)
                if cell not in occupied:
                    candidates.append(cell)
        cell = rng.choice(candidates)
        positions[room] = cell
        occupied[cell] = room

    room_graph = {room: {} for room in rooms}
    for room, (x, y) in positions.items():
        for direction, (dx, dy) in DIRECTION_DELTAS.items():
            neighbor = occupied.get((x + dx, y + dy))
            if neighbor is not None:
                room_graph[room][direction] = neighbor

    return room_graph


def is_connected(room_graph, rooms):
    if not rooms:
        return True
    start = rooms[0]
    seen = {start}
    frontier = [start]
    while frontier:
        next_frontier = []
        for room in frontier:
            for neighbor in room_graph.get(room, {}).values():
                if neighbor not in seen:
                    seen.add(neighbor)
                    next_frontier.append(neighbor)
        frontier = next_frontier
    return seen == set(rooms)


def has_reciprocal_edges(room_graph):
    for room, exits in room_graph.items():
        for direction, neighbor in exits.items():
            opposite = OPPOSITE_DIRECTION[direction]
            if room_graph.get(neighbor, {}).get(opposite) != room:
                return False
    return True


def compute_positions(room_graph, start=None):
    start = start or next(iter(room_graph))
    positions = {start: (0, 0)}
    frontier = [start]
    while frontier:
        next_frontier = []
        for room in frontier:
            x, y = positions[room]
            for direction, neighbor in room_graph.get(room, {}).items():
                if neighbor in positions:
                    continue
                dx, dy = DIRECTION_DELTAS[direction]
                positions[neighbor] = (x + dx, y + dy)
                next_frontier.append(neighbor)
        frontier = next_frontier
    return positions


def reading_order(room_graph, start=None):
    positions = compute_positions(room_graph, start)
    return sorted(positions, key=lambda r: (-positions[r][1], positions[r][0]))


def all_edges(room_graph):
    seen = set()
    edges = []
    for room, exits in room_graph.items():
        for neighbor in exits.values():
            key = tuple(sorted((room, neighbor)))
            if key not in seen:
                seen.add(key)
                edges.append(key)
    return edges


def render_ascii_grid(room_graph, label_fn=str):
    # draw manor in cli (terminal) with the "map" or "carte" commands
    positions = compute_positions(room_graph)
    xs = [x for x, _ in positions.values()]
    ys = [y for _, y in positions.values()]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    col_count = max_x - min_x + 1
    row_count = max_y - min_y + 1

    cell_w = max(len(label_fn(r)) for r in positions) + 2   # label + brackets
    h_gap = "---"
    v_gap = " " * len(h_gap)

    room_at = {}
    for room, (x, y) in positions.items():
        room_at[(x - min_x, max_y - y)] = room   # row 0 = north, matches "w" = +y

    lines = []
    for row in range(row_count):
        room_line = ""
        for col in range(col_count):
            room = room_at.get((col, row))
            cell_text = f"[{label_fn(room)}]".center(cell_w) if room else " " * cell_w
            room_line += cell_text
            if col < col_count - 1:
                right = room_at.get((col + 1, row))
                has_edge = room and right and room_graph.get(room, {}).get("d") == right
                room_line += h_gap if has_edge else v_gap
        lines.append(room_line.rstrip())

        if row < row_count - 1:
            conn_line = ""
            for col in range(col_count):
                room = room_at.get((col, row))
                below = room_at.get((col, row + 1))
                has_edge = room and below and room_graph.get(room, {}).get("s") == below
                conn_line += ("|".center(cell_w)) if has_edge else " " * cell_w
                if col < col_count - 1:
                    conn_line += v_gap
            lines.append(conn_line.rstrip())

    return "\n".join(lines)