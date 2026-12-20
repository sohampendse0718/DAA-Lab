import matplotlib.pyplot as plt

x = []          # x[j] = column of queen in row j (1-indexed)
count = 0       # number of solutions
nodes = []      # each node: [parent_id, row, col, status]  status: ok / pruned / sol / dead


def Place(k, i):
    """True if a queen can be placed in row k, column i."""
    for j in range(1, k):
        if x[j] == i or abs(j - k) == abs(x[j] - i):
            return False
    return True


def add_node(parent, k, i, status):
    nodes.append([parent, k, i, status])
    return len(nodes) - 1


def print_solution(n):
    global count
    count += 1
    print(f"\nSolution {count}: {x[1:n + 1]}")
    for row in range(1, n + 1):
        print(" ".join("Q" if x[row] == col else "." for col in range(1, n + 1)))


def NQueen(k, n, parent):
    for i in range(1, n + 1):
        if Place(k, i):
            x[k] = i
            nid = add_node(parent, k, i, "ok")
            print(f"Row {k}: try col {i} -> placed, x = {x[1:k + 1]}")
            if k == n:
                nodes[nid][3] = "sol"
                print_solution(n)
            else:
                NQueen(k + 1, n, nid)
        else:
            add_node(parent, k, i, "pruned")
            print(f"Row {k}: try col {i} -> rejected (same column/diagonal)")


def draw_sst(n):
    # children map
    kids = {}
    for nid, (p, k, i, s) in enumerate(nodes):
        kids.setdefault(p, []).append(nid)

    # mark dead ends: placed but no valid child
    for nid, nd in enumerate(nodes):
        if nd[3] == "ok" and not any(nodes[c][3] != "pruned" for c in kids.get(nid, [])):
            nd[3] = "dead"

    # layout: leaves get sequential x, parents centred over children
    pos = {}
    counter = [0]

    def layout(nid, depth):
        ch = kids.get(nid, [])
        if not ch:
            pos[nid] = (counter[0], -depth)
            counter[0] += 1
        else:
            for c in ch:
                layout(c, depth + 1)
            pos[nid] = (sum(pos[c][0] for c in ch) / len(ch), -depth)

    layout(-1, 0)   # -1 = root (empty board)

    width = max(10, counter[0] * 0.45)
    fig, ax = plt.subplots(figsize=(width, 2 + 1.6 * n))

    # edges
    for nid, (p, k, i, s) in enumerate(nodes):
        x0, y0 = pos[p]
        x1, y1 = pos[nid]
        ax.plot([x0, x1], [y0, y1], color="gray", linewidth=0.8, zorder=1,
                linestyle=":" if s == "pruned" else "-")

    style = {
        "ok":     ("white",     "black"),
        "dead":   ("orange",    "black"),
        "sol":    ("lightgreen", "black"),
        "pruned": ("lightcoral", "red"),
    }

    # root
    rx, ry = pos[-1]
    ax.scatter(rx, ry, s=420, c="lightblue", edgecolors="black", zorder=2)
    ax.text(rx, ry, "root", ha="center", va="center", fontsize=7, zorder=3)

    for nid, (p, k, i, s) in enumerate(nodes):
        px, py = pos[nid]
        fc, ec = style[s]
        ax.scatter(px, py, s=420, c=fc, edgecolors=ec, zorder=2)
        ax.text(px, py, f"x{k}={i}", ha="center", va="center", fontsize=6, zorder=3)

    for k in range(0, n + 1):
        ax.text(-1, -k, "start" if k == 0 else f"Row {k}", ha="right", va="center", fontsize=8)

    # legend
    for label, key in [("valid node", "ok"), ("dead end (all children pruned)", "dead"),
                       ("solution", "sol"), ("pruned by Place()", "pruned")]:
        ax.scatter([], [], s=120, c=style[key][0], edgecolors=style[key][1], label=label)
    ax.legend(loc="upper right", fontsize=8)

    ax.set_title(f"State Space Tree - {n}-Queens (backtracking), {count} solution(s)")
    ax.set_xlim(-2.5, counter[0])
    ax.axis("off")
    plt.tight_layout()
    fname = f"nqueens_sst_n{n}.png"
    plt.savefig(fname, dpi=150)
    print(f"\nState space tree saved as {fname}")
    plt.show()


def main():
    global x, count
    while True:
        try:
            n = int(input("Enter the number of queens (n): "))
            if n >= 1:
                break
            print("  Please enter a number >= 1.")
        except ValueError:
            print("  Invalid input, enter an integer.")

    x = [0] * (n + 1)
    count = 0
    NQueen(1, n, -1)

    if count == 0:
        print(f"\nNo solution exists for n = {n}.")
    else:
        print(f"\nTotal solutions for n = {n}: {count}")

    if n > 6:
        ans = input(f"Tree for n = {n} will be very large. Draw anyway? (y/n): ")
        if ans.strip().lower() != "y":
            return
    draw_sst(n)


if __name__ == "__main__":
    main()