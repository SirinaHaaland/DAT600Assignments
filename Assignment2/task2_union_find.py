"""
DAT600 Assignment 2 - Task 2
Disjoint Set ADT (Union-Find)

We maintain a collection of disjoint sets (groups). "Disjoint" means:
each element belongs to exactly one group at any time, and groups do not overlap.

Required operations:
- MAKE-SET(x) in Θ(1)    -> Makes a set with x as its only element
- FIND-SET(x) in O(α(n)) -> Find the set that x belongs to
- UNION(x, y) in O(α(n)) -> Makes a union of the sets that x belongs to with the set that y belongs to
Where O(α(n)) is the inverse Ackermann function, meaning the number of operations required 
grows so slowly that it is effectively a constant (less than 5) for any number of elements.
This happens because the combination of Path Compression and Union by Rank ensures that the 
height of the trees remains so small that traveling from a node to the representative 
happens almost instantly.

Implementation technique used:
- "parent pointers" (each element points to another element, forming a rooted tree)
- union by rank (attach smaller-rank tree under larger-rank tree)
- path compression (during FIND, make nodes point directly to the root)
"""

from __future__ import annotations  # O(1): allow forward type references in hints
from typing import Any, Dict         # O(1): type hints


class UnionFind:
    """
    UnionFind is the manager object that controls the entire "forest" of trees.
    While an AVL object usually represents a single tree, this UnionFind object 
    can hold dozens of separate trees (disjoint sets) at once within its dictionaries.
    UnionFind stores two dictionaries:
    self.parent[x] = parent of x in the tree representing x's set.
                     If x is the root (representative), parent[x] == x.
    self.rank[x] = an integer "rank" for the root of a tree.
                   It approximates tree height and is used only to decide
                   which root becomes the parent during UNION.
    The manager stores these independent trees like this:
        self.parent: {"A": "A", "B": "B", "C": "C", "D": "D"}
        self.rank: {"A": 0, "B": 0, "C": 0, "D": 0}
    Once you call uf.union("A", "B"), the manager will pick one (e.g. "A") and tell "B" 
    to stop pointing to itself and start pointing to "A" instead.

    Each set is represented by one tree. The root of the tree is the representative.
    Two elements are in the same set when they have the same root.
    """

    def __init__(self) -> None:
        self.parent: Dict[Any, Any] = {}  # O(1): empty dict, each key will be an element and its value its parent, effectively forming the tree structure
        self.rank: Dict[Any, int] = {}    # O(1): empty dict, each key will be (any) name of the set representative for each root and its value its trees hight, used to keep the trees balanced during a union

    # MAKE-SET(x) in Θ(1). Only involves performing two constant-time dictionary 
    # assignments that do not depend on the number of elements already in the structure.
    # Theta -> tight bound, the operation is guaranteed to take constant time in every single 
    # case, whereas Big-O only provides an upper limit i.e. worst-case scenario, the maximum 
    # amount of time or steps an algorithm could possibly take, even if it often runs faster.

    def make_set(self, x: Any) -> None:
        """
        MAKE-SET(x): create a new set {x} containing only x.
        Θ(1) reasoning: We do a constant number of dictionary assignments:
        parent[x] = x and rank[x] = 0.
        If x already exists, we do nothing.
        """
        if x in self.parent:        # O(1) average-case dictionary membership test (runtime for python dictionary)
            return                 # O(1) x already exists

        self.parent[x] = x         # O(1) average-case dict assignment
        self.rank[x] = 0           # O(1) average-case dict assignment

    # FIND-SET(x) in O(α(n)) amortized with path compression (flatten tree, make every node on a search path point directly to root.)

    def find_set(self, x: Any) -> Any:
        """
        FIND-SET(x): return the representative (root) of the set containing x.
        Parent-pointer logic:
        - If parent[x] == x, then x is a root, so it is the representative.
        - Otherwise, x is not the root, so we follow parent pointers upward.
        Path compression: When we discover the root r, we rewrite parent pointers
        on the path so that parent[x] becomes r directly. This reduces future path lengths.
        Theoretical runtime: With union by rank + path compression, a sequence of operations 
        has amortized O(α(n)) per operation.
        Practical requirement:x must have been introduced by MAKE-SET before calling FIND-SET.
        """
        if x not in self.parent:  # O(1) average-case dict membership test
            raise KeyError(f"Element {x} not found. Call make_set(x) first.")  # O(1)

        # Base case: x is root of its tree
        if self.parent[x] == x:   # O(1)
            return x              # O(1)

        # Recursive step:
        # We find the root of x's parent, then compress path by pointing x directly to root.
        self.parent[x] = self.find_set(self.parent[x])  # recursive; compression update is O(1)
        return self.parent[x]                            # O(1)

    # UNION(x, y) in O(α(n)) amortized

    def union(self, x: Any, y: Any) -> Any:
        """
        UNION(x, y): merge the set containing x with the set containing y.
        Return the representative of the merged set.
        Steps:
        1) rx = FIND-SET(x)  (representative/root of x's set)
        2) ry = FIND-SET(y)  (representative/root of y's set)
        3) If rx == ry, they're already in the same set -> do nothing.
        4) Otherwise attach one root under the other root.
        We use union by rank to keep trees shallow:
        - If rank[rx] < rank[ry], make ry the parent (rx attaches under ry).
        - If rank[rx] > rank[ry], make rx the parent.
        - If ranks are equal, choose one as parent and increment its rank by 1.
        """
        rx = self.find_set(x)      # amortized O(α(n))
        ry = self.find_set(y)      # amortized O(α(n))

        # If same representative, already in the same set -> nothing to merge
        if rx == ry:               # O(1)
            return rx              # O(1)

        # Ensure the higher-rank root becomes the parent
        if self.rank[rx] < self.rank[ry]:  # O(1)
            self.parent[rx] = ry           # O(1): attach rx under ry
            return ry                      # O(1)

        if self.rank[rx] > self.rank[ry]:  # O(1)
            self.parent[ry] = rx           # O(1): attach ry under rx
            return rx                      # O(1)

        # If ranks equal, choose one root to be parent and increase its rank
        self.parent[ry] = rx       # O(1)
        self.rank[rx] += 1         # O(1)
        return rx                  # O(1)


# Optional: manual sanity check (not required)

if __name__ == "__main__":
    uf = UnionFind()

    # Create singleton sets
    # At this stage, your "forest" consists of four separate, tiny trees, 
    # each containing exactly one node that points to itself.
    # There are no connections (pointers) between them yet.
    # The manager (uf) keeps them all in the same "address book" so it can 
    # find them quickly when you decide to merge them.
    uf.make_set("A")
    uf.make_set("B")
    uf.make_set("C")
    uf.make_set("D")

    print("find_set(A):", uf.find_set("A"))
    print("find_set(B):", uf.find_set("B"))

    # Merge A and B
    uf.union("A", "B")
    print("after union(A,B): find_set(A):", uf.find_set("A"), "find_set(B):", uf.find_set("B"))

    # Merge C and D
    uf.union("C", "D")
    print("after union(C,D): find_set(C):", uf.find_set("C"), "find_set(D):", uf.find_set("D"))

    # Merge the two groups
    uf.union("A", "C")
    print("after union(A,C): find_set(A):", uf.find_set("A"), "find_set(D):", uf.find_set("D"))

"""
Flow of the operations in the script:

When you use Union-Find, each element x has a stored value parent[x]. This value is another 
element. If parent[x] == x, then x is the representative of its set. If parent[x] != x, then 
x is not the representative, and you must follow the pointer to its parent. Each set is therefore 
represented as a tree of pointers where the representative is the root, and every node eventually 
leads to that root by repeatedly following parent pointers.

When you call make_set(x), the structure creates a brand-new set containing only x. It writes 
two entries into internal dictionaries. First it sets parent[x] = x, which means “x is 
currently its own root,” so x is the representative of its set. Second it sets rank[x] = 0. 
Rank is an integer used only to decide how to connect trees during union. At this moment there 
is only one node in the tree, so the rank starts at 0. After this function returns, x exists 
in the structure and belongs to exactly one set, namely the singleton set {x}.

When you call find_set(x), the goal is to return the representative of the set that contains x. 
The function first checks whether x exists in the structure at all; if x was never created 
with make_set, it raises an error. Assuming x exists, it then checks whether parent[x] == x. 
If that is true, then x is already the representative, so the function immediately returns x. 
If parent[x] != x, then x is not the representative. In that case, the function follows the 
parent pointer by calling find_set(parent[x]). That means it repeats the same logic for x's 
parent, then for that parent's parent, and so on, until it reaches a node r where parent[r] == r. 
That r is the root of the tree and therefore the representative of the set.

After the representative r is found: Because the function is written recursively, once find_set 
discovers the root r, it returns back down the recursion chain. While returning, it performs 
path compression: for every node on the path that was visited, it sets parent[node] = r. In the 
code, this happens in the line self.parent[x] = self.find_set(self.parent[x]). This line both 
finds the root and updates parent[x] to the root. The effect is that after one find_set(x), x 
is attached directly to the root. The next time you call find_set(x), the check parent[x] == x 
will still be false, but parent[x] will now be the root, so it will take only one more step to 
reach the representative. Over time, repeated finds flatten the structure so most elements become 
one step away from the representative.

When you call union(x, y), the goal is to merge the two sets that contain x and y into one set. 
The function first calls find_set(x) and stores the result in rx, and it calls find_set(y) and 
stores the result in ry. At this point, rx and ry are the representatives (roots) of the two sets. 
If rx == ry, then x and y are already in the same set, so the union is finished and nothing changes.

If rx != ry, then the sets are different and must be connected. The union operation does this by 
making one root become the child of the other root, which merges the two trees into one tree. This 
is the only structural change union does: it changes exactly one parent pointer of a root. The 
question is which root should be attached under the other, because a bad choice could make trees 
become tall and slow down future finds. That is why rank exists.

The rank[root] value is used as a rule for choosing the direction of attachment. 
If rank[rx] < rank[ry], the code sets parent[rx] = ry, meaning “rx is no longer a root; it now 
points to ry,” so ry remains the representative of the merged set. If rank[rx] > rank[ry], 
the code does the opposite and sets parent[ry] = rx, so rx remains representative. 
If rank[rx] == rank[ry], the code chooses one root to be the parent (in the file it chooses rx), 
sets parent[ry] = rx, and then increases rank[rx] by 1. The rank only increases in this equal-rank 
case because attaching two trees of the same rank can increase the height by one level, so the rank 
needs to reflect that.

The combined effect of the two techniques is as follows: 
Union by rank prevents trees from becoming tall when you merge sets, because you attach the 
“smaller-rank” structure under the “larger-rank” structure. Path compression then makes trees even 
flatter when you perform find operations, because it rewrites many parent pointers to point directly 
to the representative. So in practice, after you run unions and finds for a while, almost every element 
points directly to the representative, and find_set becomes extremely fast.
"""