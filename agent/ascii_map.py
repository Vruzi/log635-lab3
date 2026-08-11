"""
Purpose: render a terminal map of the manor for the PLAYER, showing only
what has actually been discovered so far in this playthrough based the
content of the KB, not the absolute truth. This is why this file never
imports the world itself.
"""

import layout


def _grid_label(room, current_room, crime_room):
    if room == current_room:
        return f"*{room}*"
    if crime_room is not None and str(crime_room) == room:
        return f"!{room}!"
    return room


def render_map(kb, discovery, current_room, room_graph):
    """Returns a printable string reflecting only what's currently known
    -- safe to show the player at any point in the game."""
    room_order = layout.reading_order(room_graph)
    crime_room = kb.getCrimeRoom()  # None tant que non deduit -- pas un spoiler

    grid = layout.render_ascii_grid(room_graph, lambda r: _grid_label(r, current_room, crime_room))
    legend = "(* = vous etes ici" + (", ! = scene du crime" if crime_room else "") + ")"

    lines = [
        "=== Carte connue du Manoir ===",
        "(seules les informations decouvertes en jeu sont affichees)",
        "",
        grid,
        "",
        legend,
        "",
    ]

    for room in room_order:
        persons_here = kb.askAll(f"Personne_Piece(x, {room})")
        weapons_here = kb.askAll(f"Arme_Piece(x, {room})")
        known = room in discovery.rooms_visited or persons_here or weapons_here

        marker = "  <- VOUS ETES ICI" if room == current_room else ""
        crime_tag = "  (scene du crime)" if crime_room is not None and str(crime_room) == room else ""
        lines.append(f"[{room}]{marker}{crime_tag}")

        if not known:
            lines.append("    ??? (piece non exploree)")
        else:
            persons_str = ", ".join(str(p) for p in persons_here) if persons_here else "\u2014"
            weapons_str = ", ".join(str(w) for w in weapons_here) if weapons_here else "\u2014"
            lines.append(f"    Personnes vues : {persons_str}")
            lines.append(f"    Armes vues     : {weapons_str}")

        exits = room_graph.get(room, {})
        exits_str = "   ".join(f"{direction}) {dest}" for direction, dest in sorted(exits.items()))
        lines.append(f"    Sorties : {exits_str}" if exits_str else "    Sorties : aucune")
        lines.append("")

    return "\n".join(lines).rstrip()