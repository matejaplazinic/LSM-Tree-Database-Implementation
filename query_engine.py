class QueryEngine:
    def __init__(self, fact_table, indexes):
        self.fact_table = fact_table
        self.indexes = indexes

    def select_rows(self, predicates, logic_ops, select_cols):
        """
        Vraća listu dict-ova sa izabranim kolonama
        """
        rows = []
        for row in self.fact_table.rows:
            match = True
            for p in predicates:
                if row[p[0]] != p[1]:
                    match = False
                    break
            if match:
                rows.append({c: row[c] for c in select_cols})
        return rows

    def execute(self, predicates, logic_ops, aggregate=None, use_index=True):
        """
        Vraća rezultat agregacije: (MIN, MAX, AVG, SUM, COUNT)
        aggregate: tuple (tip, kolona), npr ("SUM","Fact1")
        """
        if not aggregate:
            return None

        agg_type, agg_col = aggregate
        values = []

        # prikupi vrednosti koje zadovoljavaju WHERE
        for row in self.fact_table.rows:
            match = True
            for p in predicates:
                if row[p[0]] != p[1]:
                    match = False
                    break
            if match:
                values.append(row[agg_col])

        if not values:
            return None

        agg_type = agg_type.upper()
        if agg_type == "SUM":
            return sum(values)
        elif agg_type == "COUNT":
            return len(values)
        elif agg_type == "MIN":
            return min(values)
        elif agg_type == "MAX":
            return max(values)
        elif agg_type == "AVG":
            return sum(values)/len(values)
        else:
            return None
