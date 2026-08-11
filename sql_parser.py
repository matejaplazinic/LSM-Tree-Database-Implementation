import re

def parse_sql(query):
    query = query.strip().rstrip(';')
    query_upper = query.upper()

    if query_upper.startswith("SELECT"):
        return parse_select(query)
    elif query_upper.startswith("INSERT"):
        return parse_insert(query)
    elif query_upper.startswith("DELETE"):
        return parse_delete(query)
    else:
        raise ValueError("Nepoznat tip SQL upita.")

# -------------------------
# SELECT parser
# -------------------------
def parse_select(query):
    """
    Vraća tuple:
    (predicates, logic_ops, aggregates, select_cols)
    """
    query = query.strip().rstrip(';')
    aggregates = []
    select_cols = []
    predicates = []
    logic_ops = []

    # Detekcija agregacija
    agg_match = re.findall(r"(SUM|COUNT|AVG|MIN|MAX)\s*\(\s*(\w+)\s*\)", query, re.I)
    if agg_match:
        aggregates = [(a.upper(), c) for a, c in agg_match]

    # SELECT obične kolone
    select_match = re.match(r"SELECT\s+([\w, *]+)\s+FROM", query, re.I)
    if select_match:
        cols = select_match.group(1)
        select_cols = [c.strip() for c in cols.split(",") if c.upper() not in ["SUM","COUNT","AVG","MIN","MAX"] and c != "*"]

    # WHERE clause
    where_match = re.search(r"WHERE\s+(.+)", query, re.I)
    if where_match:
        conditions = where_match.group(1)
        parts = re.split(r"\s+(AND|OR)\s+", conditions, flags=re.I)
        for i, part in enumerate(parts):
            if i % 2 == 0:
                m = re.match(r"(\w+)\s*=\s*'([^']*)'", part.strip())
                if m:
                    predicates.append((m.group(1), m.group(2)))
            else:
                logic_ops.append(part.upper())
    return predicates, logic_ops, aggregates, select_cols

# -------------------------
# INSERT parser
# -------------------------
def parse_insert(query):
    """
    Vraca dict sa kolonama i vrednostima
    """
    m = re.match(r'INSERT\s+INTO\s+\w+\s*\((.*?)\)\s*VALUES\s*\((.*?)\)', query, re.I)
    if not m:
        raise ValueError("Nevalidan INSERT upit")

    cols = [c.strip() for c in m.group(1).split(',')]
    vals = [v.strip().strip("'\"") for v in m.group(2).split(',')]

    # konvertuj brojeve
    for i, v in enumerate(vals):
        if v.isdigit():
            vals[i] = int(v)

    return dict(zip(cols, vals))

# -------------------------
# DELETE parser
# -------------------------
def parse_delete(query):
    """
    Vraca: tuple (predicates, logic_ops)
    """
    m = re.match(r'DELETE\s+FROM\s+\w+\s+WHERE\s+(.*)', query, re.I)
    if not m:
        raise ValueError("Nevalidan DELETE upit")

    where_part = m.group(1)
    predicates = []
    logic_ops = []

    tokens = re.split(r'\s+(AND|OR)\s+', where_part, flags=re.I)
    for i, token in enumerate(tokens):
        if i % 2 == 0:
            if '=' in token:
                col, val = token.split('=', 1)
                col = col.strip()
                val = val.strip().strip("'\"")
                if val.isdigit():
                    val = int(val)
                predicates.append((col, val))
        else:
            logic_ops.append(token.upper())

    return predicates, logic_ops

