import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from matplotlib.animation import FuncAnimation


def animate_day(G, locations, events, start_min=0, end_min=360, step=3):
    """Animate ambulances and emergencies between start_min and end_min."""
    pos = nx.get_node_attributes(G, "pos")
    base = [np.array(pos[n], dtype=float) for n in locations]

    # keep only events that touch our time window
    window = [ev for ev in events if ev[4] > start_min and ev[0].time < end_min]

    fig, ax = plt.subplots(figsize=(6, 6))
    nx.draw(G, pos, ax=ax, node_size=40, node_color="lightgray", edge_color="lightgray")
    amb_dots = ax.scatter([], [], s=260, zorder=3)
    em_dots = ax.scatter([], [], s=200, marker="X", c="red", zorder=4)
    title = ax.set_title("")
    fig.text(
        0.5, 0.02,
        "blue = idle   orange = driving   red = at scene   X = emergency waiting",
        ha="center", fontsize=9,
    )

    def draw_frame(t):
        amb_xy = [b.copy() for b in base]
        amb_color = ["royalblue"] * len(base)

        for e, amb, start, arrival, done in window:
            if start <= t < arrival:
                target = np.array(pos[e.node], dtype=float)
                frac = (t - start) / (arrival - start)
                amb_xy[amb] = base[amb] + frac * (target - base[amb])
                amb_color[amb] = "orange"
            elif arrival <= t < done:
                amb_xy[amb] = np.array(pos[e.node], dtype=float)
                amb_color[amb] = "red"

        waiting = [pos[ev[0].node] for ev in window if ev[0].time <= t < ev[3]]

        amb_dots.set_offsets(np.array(amb_xy))
        amb_dots.set_facecolor(amb_color)
        em_dots.set_offsets(np.array(waiting) if waiting else np.empty((0, 2)))
        title.set_text(f"Time {int(t // 60):02d}:{int(t % 60):02d}   |   {len(waiting)} waiting")
        return amb_dots, em_dots, title

    frames = np.arange(start_min, end_min, step)
    return FuncAnimation(fig, draw_frame, frames=frames, interval=80, blit=False)