"""
DAT600 Assignment 2 - Task 1
Set ADT implemented with an AVL Tree (a balanced Binary Search Tree).

Important: The assignment sheet has a naming mismatch for prev/next.
- find_prev(k) is described as: "Find the next element (with key greater than k)".
  That is the successor of k (smallest key > k).
- find_next(k) is described as: "Find the previous element (with key less than k)".
  That is the predecessor of k (largest key < k).

This file implements them according to the assignment's written descriptions.
"""

from __future__ import annotations  # O(1): Python feature so we can annotate types that reference themselves
from dataclasses import dataclass    # O(1): convenience for node definition
from typing import Any, Optional, Tuple, Iterable  # O(1): type hints (no runtime impact in analysis)

# Node representation (the "physical storage" of one set element):

@dataclass
class _Node:
    """
    One node stores exactly one element (key, data) plus links to children.
    key: the value used for ordering/search
    data: any payload you want to attach
    left/right: child pointers (either another _Node or None)
    height: cached height of this node's subtree (needed for AVL balancing)
    """
    key: Any
    data: Any
    left: Optional["_Node"] = None # built-in type hint so that the variable... 
    right: Optional["_Node"] = None # ... can either hold a _Node object or the value None
    height: int = 1  # O(1): leaf node height is 1 by this convention


# Set ADT implemented by an AVL tree

class AVLSet:
    """
    This class is the Set ADT implementation.
    The "set" is represented by:
    - self._root: the root node of the AVL tree (or None if empty)
    - self._size: number of elements currently stored
    """

    def __init__(self) -> None:# constructor initializing instance of AVLSet class, does not return a value
        self._root: Optional[_Node] = None  # O(1)
        self._size: int = 0                 # O(1)

    # Small O(1) helper functions used everywhere

    def __len__(self) -> int:
        return self._size  # O(1)

    def _height(self, node: Optional[_Node]) -> int:
        """
        Return cached height; empty subtree has height 0.
        """
        return node.height if node is not None else 0  # O(1)

    def _update_height(self, node: _Node) -> None:
        """
        Recompute node.height from children heights.
        This is constant work because it looks at two children only.
        """
        left_h = self._height(node.left)   # O(1)
        right_h = self._height(node.right) # O(1)
        node.height = 1 + (left_h if left_h > right_h else right_h)  # O(1) finds max h of its two children + 1 level occupied by node itself

    def _balance_factor(self, node: _Node) -> int:
        """
        AVL balance factor = height(left subtree) - height(right subtree).
        In AVL trees we maintain balance factor in {-1, 0, +1} for all nodes
        after rebalancing. The balance factor tells you if a node is leaning 
        too heavily to one side by subtracting the height of the right subtree 
        from the height of the left subtree. This value must only be -1, 0, or 1; 
        if the difference ever reaches 2 or -2, it means one side of the tree is 
        taller than the other, and the tree is no longer balanced.When the balance 
        factor is 0, the subtrees are perfectly equal in height; 1 indicates the 
        left side is one level taller, -1 indicates the right side is one level 
        taller. By keeping these values within this narrow range, the tree guarantees 
        that the distance from the root to any leaf remains as short as possible, 
        which ensures that searching for a value is always fast/efficient.
        """
        return self._height(node.left) - self._height(node.right)  # O(1)

    # Rotations: constant-time pointer rearrangements

    def _rotate_right(self, y: _Node) -> _Node:
        """
        Right rotation around node y.

              y                           x
             / \                         / \
            x   T3     rotate right     T1  y
           / \        ------------->       / \
          T1  T2                          T2  T3

        Costs: All pointer assignments and height updates are O(1).
        """
        x = y.left               # O(1): read pointer
        assert x is not None     # O(1): for type safety; logically guaranteed in rotation use
        T2 = x.right             # O(1)

        # Perform rotation (constant number of pointer changes)
        x.right = y              # O(1)
        y.left = T2              # O(1)

        # Update heights bottom-up (still O(1) because only local nodes)
        self._update_height(y)   # O(1)
        self._update_height(x)   # O(1)

        return x                 # O(1)

    def _rotate_left(self, x: _Node) -> _Node:
        """
        Left rotation around node x.

           x                              y
          / \                            / \
         T1  y        rotate left       x  T3
            / \      ------------->    / \
           T2  T3                     T1  T2

        All operations are O(1).
        """
        y = x.right              # O(1)
        assert y is not None     # O(1)
        T2 = y.left              # O(1)

        # Perform rotation
        y.left = x               # O(1)
        x.right = T2             # O(1)

        # Update heights
        self._update_height(x)   # O(1)
        self._update_height(y)   # O(1)

        return y                 # O(1)

    def _rebalance(self, node: _Node) -> _Node:
        """
        Rebalance a node if it has become unbalanced.
        Runtime analysis: This function does O(1) work at a node:
        it computes balance factor and maybe performs 1 or 2 rotations.
        Insert/delete will call this on nodes along a single path,
        so total rebalancing cost is O(height) = O(log n).
        """
        self._update_height(node)            # O(1)
        bf = self._balance_factor(node)      # O(1)

        # Left heavy: bf > 1
        if bf > 1:                           # O(1)
            # If left child is right heavy, do left rotation on left child first
            if node.left is not None and self._balance_factor(node.left) < 0:  # O(1)
                node.left = self._rotate_left(node.left)                        # O(1)
            return self._rotate_right(node)                                      # O(1)

        # Right heavy: bf < -1
        if bf < -1:                          # O(1)
            # If right child is left heavy, do right rotation on right child first
            if node.right is not None and self._balance_factor(node.right) > 0: # O(1)
                node.right = self._rotate_right(node.right)                      # O(1)
            return self._rotate_left(node)                                        # O(1)

        # Already balanced
        return node                           # O(1)

    # Public API: build, find, insert, delete, min, max, prev, next
    # Iterable; X can be anything you can loop over with a for loop (e.g. a list, a set)
    # [Any, Any]; every item inside the collection X must be a pair of two values; 
    # _Node definition -> key (used for ordering) and the data (payload or value).
    # Can be any type as long as the keys are comparable (e.g. integers) so they can be sorted.
    def build(self, X: Iterable[Tuple[Any, Any]]) -> None: 
        """
        build(X) in O(n log n) as allowed by the assignment.
        X is an iterable of (key, data) pairs.
        The build function iterates through X to populate the tree.
        Implementation: Start from empty and insert each element.
        If there are n elements, and each insert is O(log n),
        total is O(n log n).
        Note: This is not the fastest possible build method for AVL,
        but the assignment allows O(n log n).
        """
        for (k, d) in X:             # loop runs n times => contributes a factor n
            self.insert((k, d))      # each insert is O(log current_size)

    def find(self, k: Any) -> Tuple[Any, Any, bool]:
        """
        find(k) in O(log n).
        We walk down from the root. Each step compares k to node.key.
        Number of steps <= height of tree = O(log n) because AVL keeps height small.
        """
        cur = self._root                         # O(1)
        while cur is not None:                   # loop repeats along one root-to-leaf path
            if k == cur.key:                     # O(1) comparison
                return cur.key, cur.data, True   # O(1) return
            elif k < cur.key:                    # O(1)
                cur = cur.left                   # O(1) pointer move
            else:
                cur = cur.right                  # O(1) pointer move
        return None, None, False                 # O(1) if not found

    def insert(self, x: Tuple[Any, Any]) -> None:
        """
        insert(x) in O(log n).
        x is (key, data). We insert only if key does not already exist.
        """
        k, d = x  # O(1) unpack
        self._root, inserted = self._insert_rec(self._root, k, d)  # O(height) = O(log n)
        if inserted:  # O(1)
            self._size += 1  # O(1)

    def _insert_rec(self, node: Optional[_Node], k: Any, d: Any) -> Tuple[_Node, bool]:
        """
        Recursive insert. Runtime structure:
        - The recursion follows exactly one path down the tree => O(height).
        - On the way back up, we rebalance each node on that path => O(1) per node.
        - Total is O(height) = O(log n) for AVL.
        """
        if node is None:                               # O(1): base case
            return _Node(k, d), True                   # O(1): create new node

        if k == node.key:                              # O(1)
            return node, False                         # O(1): do nothing if exists
        elif k < node.key:                             # O(1)
            node.left, inserted = self._insert_rec(node.left, k, d)   # recurse: O(height)
        else:
            node.right, inserted = self._insert_rec(node.right, k, d) # recurse: O(height)

        # Rebalance on the way back up: O(1) work at this node
        node = self._rebalance(node)                   # O(1)
        return node, inserted                           # O(1)

    def delete(self, k: Any) -> None:
        """
        delete(k) in O(log n).
        We remove the node with key k if it exists.
        Deletion walks down a single path, then may do local restructuring,
        then rebalances along the path back up, all bounded by O(height).
        """
        self._root, deleted = self._delete_rec(self._root, k)  # O(height) = O(log n)
        if deleted:  # O(1)
            self._size -= 1  # O(1)

    def _delete_rec(self, node: Optional[_Node], k: Any) -> Tuple[Optional[_Node], bool]:
        """
        Recursive delete.
        Standard BST deletion cases:
        1) Node not found: return (node, False)
        2) Node found and has 0 or 1 child: replace node by its child
        3) Node found and has 2 children:
           replace node's (key,data) with successor's (key,data),
           then delete the successor in the right subtree.
        AVL part: After structural change, rebalance each node on the path back up.
        """
        if node is None:                               # O(1)
            return None, False                         # O(1)

        deleted = False                                # O(1)

        if k < node.key:                               # O(1)
            node.left, deleted = self._delete_rec(node.left, k)   # O(height)
        elif k > node.key:                             # O(1)
            node.right, deleted = self._delete_rec(node.right, k) # O(height)
        else:
            # Found the node to delete
            deleted = True                             # O(1)

            # Case: one child or no child
            if node.left is None:                      # O(1)
                return node.right, True                # O(1)
            if node.right is None:                     # O(1)
                return node.left, True                 # O(1)

            # Case: two children
            # Find successor (minimum node in right subtree)
            succ = self._min_node(node.right)          # O(height) in worst case
            # Copy successor's data into this node (constant work)
            node.key, node.data = succ.key, succ.data  # O(1)
            # Delete successor node from right subtree
            node.right, _ = self._delete_rec(node.right, succ.key) # O(height)

        # If we deleted something in this subtree, we should rebalance.
        # (Even if not deleted, rebalancing is harmless but unnecessary.)
        if node is not None:                           # O(1)
            node = self._rebalance(node)               # O(1)

        return node, deleted                           # O(1)

    def find_min(self) -> Tuple[Any, Any, bool]:
        """
        find_min() in O(log n).
        We go left as far as possible from root.
        Number of steps <= height = O(log n).
        """
        if self._root is None:                 # O(1)
            return None, None, False           # O(1)
        m = self._min_node(self._root)         # O(height)
        return m.key, m.data, True             # O(1)

    def _min_node(self, node: _Node) -> _Node:
        """
        Return the node with minimum key in this subtree.
        This walks only left pointers, at most height steps => O(height).
        """
        cur = node                             # O(1)
        while cur.left is not None:            # repeats along left spine
            cur = cur.left                     # O(1)
        return cur                             # O(1)

    def find_max(self) -> Tuple[Any, Any, bool]:
        """
        find_max() in O(log n): go right as far as possible.
        """
        if self._root is None:                 # O(1)
            return None, None, False           # O(1)
        cur = self._root                       # O(1)
        while cur.right is not None:           # O(height)
            cur = cur.right                    # O(1)
        return cur.key, cur.data, True         # O(1)

    def find_prev(self, k: Any) -> Tuple[Any, Any, bool]:
        """
        Assignment definition: find_prev(k) = "next element with key greater than k"
        That is the SUCCESSOR of k: smallest key strictly > k.
        O(log n): we walk down the tree once, maintaining best candidate.
        """
        cur = self._root                       # O(1)
        succ: Optional[_Node] = None           # O(1)

        while cur is not None:                 # O(height)
            if k < cur.key:                    # O(1)
                succ = cur                     # O(1): current node is a candidate successor
                cur = cur.left                 # O(1): try to find smaller greater-than
            else:
                cur = cur.right                # O(1): successor must be in right side if it exists

        if succ is None:                       # O(1)
            return None, None, False           # O(1)
        return succ.key, succ.data, True       # O(1)

    def find_next(self, k: Any) -> Tuple[Any, Any, bool]:
        """
        Assignment definition: find_next(k) = "previous element with key less than k"
        That is the PREDECESSOR of k: largest key strictly < k.
        O(log n): single downward walk with candidate.
        """
        cur = self._root                       # O(1)
        pred: Optional[_Node] = None           # O(1)

        while cur is not None:                 # O(height)
            if k > cur.key:                    # O(1)
                pred = cur                     # O(1): current node is a candidate predecessor
                cur = cur.right                # O(1): try to find larger less-than
            else:
                cur = cur.left                 # O(1): predecessor must be in left side if it exists

        if pred is None:                       # O(1)
            return None, None, False           # O(1)
        return pred.key, pred.data, True       # O(1)


# Optional: manual sanity check (not required)
if __name__ == "__main__":
    s = AVLSet()
    s.build([(10, "a"), (20, "b"), (5, "c"), (4, "d"), (15, "e")])

    print("find(15):", s.find(15))
    print("min:", s.find_min())
    print("max:", s.find_max())

    # According to assignment text:
    # find_prev(k) = next greater-than element (successor)
    # find_next(k) = previous less-than element (predecessor)
    print("find_prev(10) [successor]:", s.find_prev(10))
    print("find_next(10) [predecessor]:", s.find_next(10))

    s.delete(10)
    print("after delete(10), find(10):", s.find(10))
    print("after delete(10), find_prev(9):", s.find_prev(9))

"""
Flow of the operations in the script:

When you call find(k), the algorithm starts at the root node. At each node, it compares k 
to node.key. If they are equal, it stops and returns found. If k is smaller, it moves to 
the left child because all keys smaller than node.key are stored somewhere in the left 
subtree, by the BST ordering rule. If k is larger, it moves to the right child for the 
same reason. It repeats until it either finds the key or reaches None (meaning “there is 
no child here,” so the search failed). The runtime is the number of nodes visited on that 
single path. In an AVL tree, the height is O(lgn), so you visit O(lgn) nodes.

When you call insert((k,d)), it does the same type of downward search to find the correct 
leaf position where key k should be placed. If it finds an existing node with key k, it 
stops and returns “not inserted.” If it reaches an empty child position, it creates a new 
_Node(k,d) there. The key extra part for AVL is what happens while the recursion returns 
back upward: every node on the path back to the root calls _rebalance. _rebalance computes
the balance factor (left height minus right height). If the factor is outside the allowed 
range, it performs one rotation or a double rotation. A rotation is a local rearrangement 
of a constant number of pointers that restores balance. Because each rebalance at a node is 
constant work and you only rebalance nodes on the one search path, insertion is O(height)=O(lgn).

When you call delete(k), it searches downward for the node with key k. If it doesn't exist, 
nothing changes. If it exists, there are three structural cases. If the node has no children, 
you remove it by returning None to its parent. If it has exactly one child, you remove it 
by replacing it with its child (meaning the parent now points directly to the child). If it 
has two children, you replace the node's key/data with the key/data of the successor 
(the smallest key in its right subtree), and then you delete that successor node from the 
right subtree. After any structural change, you rebalance on the way back up exactly like 
insert, so the total work is again proportional to the height, which AVL keeps at O(lgn).

When you call find_min, it goes from the root repeatedly to the left child until there is no 
left child. That leftmost node has the smallest key because every left move strictly decreases 
keys by the BST rule. The number of steps is at most the height. find_max is symmetric.

When you call find_prev(k) in this file, it is implemented as the “next greater-than element,” 
because that is the assignment's written definition. It walks downward once, and whenever 
it encounters a node whose key is greater than k, it records it as a candidate successor
and moves left to try to find an even smaller key that is still greater than k. If it 
encounters a node whose key is less than or equal to k, it moves right because any successor 
must be to the right in that situation. This keeps one downward traversal, so O(lgn). 
find_next(k) is the predecessor version with the inequalities reversed.
"""