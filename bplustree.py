class BPlusNode:
    def __init__(self, leaf=False):
        self.leaf = leaf
        self.keys = []
        self.values = []
        self.next = None  # za povezivanje listova

class BPlusTree:
    def __init__(self, order=4):
        self.root = BPlusNode(leaf=True)
        self.order = order

    def search(self, key, node=None):
        if node is None:
            node = self.root
        if node.leaf:
            for i, k in enumerate(node.keys):
                if k == key:
                    return node.values[i]
            return set()
        else:
            for i, k in enumerate(node.keys):
                if key < k:
                    return self.search(key, node.values[i])
            return self.search(key, node.values[-1])

    def __len__(self):
        """Vrati broj elemenata u stablu"""
        count = 0
        for leaf_key, leaf_val in self.iterate():
            count += len(leaf_val)  # leaf_val je lista ili set ID-eva
        return count
    def insert(self, key, value):
        root = self.root
        if len(root.keys) == (self.order - 1):
            new_root = BPlusNode()
            new_root.values.append(self.root)
            self.split_child(new_root, 0)
            self.root = new_root
        self._insert_nonfull(self.root, key, value)

    def _insert_nonfull(self, node, key, value):
        if node.leaf:
            if key in node.keys:
                idx = node.keys.index(key)
                # dodaj element u set, ako nije već set
                if isinstance(value, set):
                    node.values[idx] |= value
                else:
                    node.values[idx].add(value)
            else:
                i = 0
                while i < len(node.keys) and key > node.keys[i]:
                    i += 1
                node.keys.insert(i, key)
                # inicijalizuj kao set, ali proveri da nije već set
                node.values.insert(i, value if isinstance(value, set) else {value})
        else:
            i = 0
            while i < len(node.keys) and key > node.keys[i]:
                i += 1
            child = node.values[i]
            if len(child.keys) == (self.order - 1):
                self.split_child(node, i)
                if key > node.keys[i]:
                    i += 1
            self._insert_nonfull(node.values[i], key, value)

    def split_child(self, parent, index):
        node = parent.values[index]
        mid = len(node.keys)//2
        split_key = node.keys[mid]

        left = BPlusNode(leaf=node.leaf)
        right = BPlusNode(leaf=node.leaf)

        left.keys = node.keys[:mid]
        right.keys = node.keys[mid+1:]

        if node.leaf:
            left.values = node.values[:mid]
            right.values = node.values[mid:]
            right.next = node.next
            left.next = right
            parent.keys.insert(index, right.keys[0])
        else:
            left.values = node.values[:mid+1]
            right.values = node.values[mid+1:]
            parent.keys.insert(index, split_key)
        parent.values[index] = left
        parent.values.insert(index+1, right)

    def delete_id(self, key, value):
        data = self.search(key)
        if data:
            data.discard(value)
            if not data:
                self._delete_key(self.root, key)

    def _delete_key(self, node, key):
        if node.leaf:
            if key in node.keys:
                i = node.keys.index(key)
                node.keys.pop(i)
                node.values.pop(i)
        else:
            for i, k in enumerate(node.keys):
                if key < k:
                    self._delete_key(node.values[i], key)
                    return
            self._delete_key(node.values[-1], key)

    def iterate_items(self):
        node = self.root
        while not node.leaf:
            node = node.values[0]
        while node:
            for i, key in enumerate(node.keys):
                yield key, node.values[i]
            node = node.next

    def copy(self):
        # Napravi plitku kopiju stabla bez cikličkih referenci
        new_tree = BPlusTree(self.order)
        for key, value in self.iterate():
            new_tree.insert(key, value)
        return new_tree

    def iterate(self):
        """Vrati sve (key, value) parove iz stabla u sortiranom redosledu."""
        node = self.root
        # Idi do najlevljeg lista
        while not node.leaf:
            node = node.values[0]  # u tvojoj implementaciji deca se čuvaju u node.values
        # Prođi kroz sve listove
        while node:
            for key, value in zip(node.keys, node.values):
                yield key, value
            node = getattr(node, 'next', None)  # ako next postoji, idi na sledeći list
