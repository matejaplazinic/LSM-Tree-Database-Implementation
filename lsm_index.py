from bplustree import BPlusTree

class LSMIndex:
    def __init__(self, order=4, level0_limit=1000):
        # Limit po levelu (0 -> 1000, 1 -> 3*1000, 2 -> 9*1000)
        self.level_limits = [level0_limit, 3*level0_limit, 9*level0_limit]
        self.levels = [[] for _ in range(len(self.level_limits))]
        self.memtable = BPlusTree(order)
        self.tombstones = set()
        self.order = order

    def insert(self, key, row_id):
        """Ubaci red u memtable"""
        self.memtable.insert(key, row_id)
        if self._memtable_size() >= self.level_limits[0]:
            self._flush(0)

    def delete(self, key, row_id):
        """Označi red kao izbrisan"""
        self.memtable.delete_id(key, row_id)
        self.tombstones.add(row_id)
        if self._memtable_size() >= self.level_limits[0]:
            self._flush(0)

    def search(self, key):
        """Pretraga po ključu, ignoriše tombstone-ove"""
        result = set()
        res_mem = self.memtable.search(key)
        result |= (res_mem - self.tombstones)
        for level in self.levels:
            for tree in level:
                res = tree.search(key)
                result |= (res - self.tombstones)
        return result

    def _memtable_size(self):
        return sum(len(v) for _, v in self.memtable.iterate_items())

    def _level_size(self, level):
        """Ukupno redova u datom levelu"""
        return sum(sum(len(v) for _, v in tree.iterate_items()) for tree in self.levels[level])

    def _flush(self, level):
        """Flush memtable u dati level"""
        new_tree = self.memtable.copy()
        self.memtable = BPlusTree(self.order)
        self.levels[level].append(new_tree)

        total_rows = self._level_size(level)

        # Ako je level0 pun, kompaktuj
        if total_rows > self.level_limits[level]:
            self._compact(level)

    def _compact(self, level):
        """Kompaktovanje stabala iz level-a u sledeći level"""
        if level + 1 >= len(self.levels):
            return

        merged = BPlusTree(self.order)

        # Merge svih stabala iz trenutnog levela
        for tree in self.levels[level]:
            for key, values in tree.iterate_items():
                for v in values:
                    if v not in self.tombstones:
                        merged.insert(key, v)

        # Merge svih stabala iz sledećeg levela (ako ih ima)
        for tree in self.levels[level + 1]:
            for key, values in tree.iterate_items():
                for v in values:
                    if v not in self.tombstones:
                        merged.insert(key, v)

        # Resetuj oba levela i dodaj merged stablo u sledeći level
        self.levels[level] = []
        self.levels[level + 1] = [merged]

        # Ako sledeći level sada prešao limit, rekurzivno kompaktuj
        if self._level_size(level + 1) > self.level_limits[level + 1]:
            self._compact(level + 1)

    def print_levels_summary(self):
        """Ispis konačnog stanja po levelima"""
        print("\n--- Završni pregled LSM indeksa ---")
        for i, level in enumerate(self.levels):
            total_rows = self._level_size(i)
            num_trees = len(level)
            print(f"Level{i}: {num_trees} stabla, ukupno {total_rows} redova")
