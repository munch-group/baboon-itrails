


import math
import re
import sys
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
from matplotlib import gridspec

def plot_tree(t, ax, leaf_colors=None, show_inner_nodes=False, fontsize=10, 
              text_offset=None, margins=(0.5, 1, 0.5, 1), align_labels=False): # top, right, bottom, left

    y_offset = len(t.get_leaves())
    for node in t.traverse("preorder"):
        node.x_offset = node.dist + sum(x.dist for x in node.get_ancestors())
        if node.is_leaf():
            y_offset -= 1
            node.y_offset = y_offset

    for node in t.traverse("postorder"):
        if not node.is_leaf():
            node.y_offset = sum(x.y_offset for x in node.children) / len(node.children)

    horizontal_lines = list()
    vertical_lines = list()
    node_coords = list()
    leaf_coords = list()
    max_x_offset = 0
    for node in t.traverse("postorder"):
        max_x_offset = max(max_x_offset, node.x_offset)
        node_coords.append((node.x_offset, node.y_offset))
        if node.is_leaf():
            leaf_coords.append([node.name, node.x_offset, node.y_offset])
        if not node.is_root():
            y = node.y_offset
            horizontal_lines.append(([node.up.x_offset, node.x_offset], [y, y]))
        if not node.is_leaf():
            c = sorted(node.children, key=lambda x: x.y_offset)
            bottom, top = c[0], c[-1]
            x = node.x_offset
            vertical_lines.append(([x, x],[bottom.y_offset, top.y_offset]))

    
    # shift the tree to put leaves at zero
    for i in range(len(horizontal_lines)):
        horizontal_lines[i][0][0] -= max_x_offset
        horizontal_lines[i][0][1] -= max_x_offset
    for i in range(len(vertical_lines)):
        vertical_lines[i][0][0] -= max_x_offset
        vertical_lines[i][0][1] -= max_x_offset
    for i in range(len(leaf_coords)):
        leaf_coords[i][1] -= max_x_offset
            
    # draw the tree:
    for x in horizontal_lines:
        ax.plot(*x, c='black', linewidth=0.8)
    for x in vertical_lines:
        ax.plot(*x, c='black', linewidth=0.8)

#     for tup in node_coords:
#         ax.plot(*tup, c='black', marker="o")

    if text_offset is None:
        text_offset = max_x_offset / 20
        
    for name, x, y in leaf_coords:
        
        # name = name.split('_', 1)[1].replace('_', ' ').capitalize()
        
        if align_labels:
            ax.text(0+text_offset, y, name, fontsize=fontsize, backgroundcolor='white',
                    verticalalignment='center', horizontalalignment='left')
            if leaf_colors is None:
                color = 'black'
            else:
                color = leaf_colors[name]
            ax.plot(x, y, c=color, marker="o", ms=3)

            # ax.add_line(Line2D((x, margins[1]), (y, y), linewidth=0.8, color='grey', linestyle='dashed', zorder=0))
            ax.add_line(Line2D((x, text_offset), (y, y), linewidth=0.8, color='grey', linestyle='dashed', zorder=0))
        else:
            ax.text(x+text_offset, y, name, fontsize=fontsize, backgroundcolor='white',
                    verticalalignment='center', horizontalalignment='left')
            if leaf_colors is None:
                color = 'black'
            else:
                color = leaf_colors[name]
            ax.plot(x, y, c=color, marker="o", ms=3)


#     ax.set_xlim(-margins[3], max_x_offset + margins[1])
    ax.set_xlim(-margins[3]-max_x_offset, margins[1])
    ax.set_ylim(-margins[2], len(leaf_coords)-1+margins[0])


    #ax.get_xaxis().set_visible(False)
    ax.get_yaxis().set_visible(False)

    ax.spines['top'].set_visible(False) 
    ax.spines['left'].set_visible(False) 
    ax.spines['right'].set_visible(False)
    
    ax.xaxis.set_major_locator(plt.MaxNLocator(4))
    
    # ax.set_xlim(right=max_x_offset/20)
    
    return leaf_coords


def make_comb_tree(t):
    for node in t.traverse():
        if not node.is_leaf():
            node.children = sorted(node.children, key=lambda c: len(c.get_leaves()), reverse=False)

 
def demography_to_newick(demography, internal_labels=True, fmt="%.10g"):
    spec = demography.asdict() if hasattr(demography, "asdict") else demography
    populations = [p["name"] for p in spec["populations"]]
    leaf_time = {
        p["name"]: p.get("default_sampling_time") or 0.0 for p in spec["populations"]
    }

    children, height = {}, {}
    for ev in spec.get("events", []):
        cls = ev.get("__class__", "")
        if cls.endswith("Admixture"):
            raise ValueError("demography contains an Admixture event; not a tree")
        if not cls.endswith("PopulationSplit"):
            continue
        anc = ev["ancestral"]
        if anc in children:
            raise ValueError(f"population {anc!r} is ancestral in more than one split")
        children[anc] = list(ev["derived"])
        height[anc] = ev["time"]

    parent = {d: a for a, ds in children.items() for d in ds}
    for name in populations:
        if name not in children:
            height[name] = leaf_time[name]
    roots = [name for name in populations if name not in parent]
    if len(roots) != 1:
        raise ValueError(f"expected exactly one root population, found {roots}")

    def rec(name):
        s = ""
        if name in children:
            s = "(" + ",".join(rec(c) for c in children[name]) + ")"
            if internal_labels:
                s += name
        else:
            s = name
        if name in parent:
            length = height[parent[name]] - height[name]
            if length < 0:
                raise ValueError(f"negative branch above {name!r}: split times are not ordered")
            s += ":" + fmt % length
        return s

    return rec(roots[0]) + ";"


class Node:
    __slots__ = ("name", "length", "children", "parent", "height")

    def __init__(self, name=None, length=None):
        self.name = name
        self.length = length
        self.children = []
        self.parent = None
        self.height = None

    def __repr__(self):
        return self.name or "(" + ",".join(repr(c) for c in self.children) + ")"


_TOKEN = re.compile(r"\s*(\(|\)|,|;|:|'[^']*'|[^\s()':,;\[]+)")
_COMMENT = re.compile(r"\[[^\]]*\]")


def parse_newick(text):
    """Minimal Newick parser: nested parentheses, optional labels (quoted or not),
    optional ':length', [comments] are stripped."""
    text = _COMMENT.sub("", text.strip())
    tokens = _TOKEN.findall(text)
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def take():
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError("unexpected end of Newick string")
        tok = tokens[pos]
        pos += 1
        return tok

    def node():
        n = Node()
        if peek() == "(":
            take()
            while True:
                child = node()
                child.parent = n
                n.children.append(child)
                if peek() == ",":
                    take()
                else:
                    break
            if take() != ")":
                raise ValueError("expected ')' in Newick string")
        if peek() not in (None, "(", ")", ",", ":", ";"):
            n.name = take().strip("'")
        if peek() == ":":
            take()
            n.length = float(take())
        return n

    root = node()
    if peek() != ";":
        raise ValueError("expected ';' at end of Newick string")
    return root


def _fmt(x):
    s = "%.12g" % x
    return s if s != "-0" else "0"


def to_newick(node):
    def rec(n):
        s = "(" + ",".join(rec(c) for c in n.children) + ")" if n.children else ""
        if n.name is not None:
            s += n.name
        if n.length is not None:
            s += ":" + _fmt(n.length)
        return s
    return rec(node) + ";"


def walk(node):
    yield node
    for c in node.children:
        yield from walk(c)


def fill_ultrametric(root, rel_tol=1e-9):
    """Fill in missing branch lengths in place, assuming an ultrametric tree.
    Returns the root. Raises ValueError on contradictions or underdetermined lengths."""
    nodes = list(walk(root))
    for n in nodes:
        if not n.children:
            n.height = 0.0

    def same(a, b):
        return math.isclose(a, b, rel_tol=rel_tol, abs_tol=1e-12)

    changed = True
    while changed:
        changed = False
        for n in nodes:
            p = n.parent
            if p is None:
                continue
            # child height + child branch -> parent height
            if n.height is not None and n.length is not None:
                h = n.height + n.length
                if p.height is None:
                    p.height = h
                    changed = True
                elif not same(p.height, h):
                    raise ValueError(
                        f"tree is not ultrametric: node {p!r} has height {_fmt(p.height)} "
                        f"from one child but {_fmt(h)} via child {n!r}"
                    )
            # parent height - child branch -> child height
            if n.height is None and p.height is not None and n.length is not None:
                n.height = p.height - n.length
                changed = True
            # parent height - child height -> child branch
            if n.length is None and p.height is not None and n.height is not None:
                n.length = p.height - n.height
                if n.length < 0 and not same(n.length, 0.0):
                    raise ValueError(
                        f"given lengths force a negative branch ({_fmt(n.length)}) above node {n!r}"
                    )
                changed = True

    missing = [n for n in nodes if n.parent is not None and n.length is None]
    if missing:
        raise ValueError(
            "branch lengths are underdetermined for: "
            + ", ".join(repr(n) for n in missing)
            + " (no path of known lengths ties the subtree to the tips)"
        )
    return root


def fill_ultrametric_newick(newick):
    return to_newick(fill_ultrametric(parse_newick(newick)))


if __name__ == "__main__":
    src = sys.argv[1:] or [line for line in sys.stdin.read().split("\n") if line.strip()]
    for s in src:
        print(fill_ultrametric_newick(s))
