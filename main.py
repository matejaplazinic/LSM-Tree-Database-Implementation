from utils import load_csv, generate_csv
from fact_table import FactTable
from lsm_index import LSMIndex
from query_engine import QueryEngine
from sql_parser import parse_sql

def main():
    csv_file = "fact_table.csv"
    generate_csv(csv_file, 6000)  # generiše 6k redova
    data = load_csv(csv_file)

    # Konvertuj Fact1 i Fact2 u int
    for row in data:
        row["Fact1"] = int(row["Fact1"])
        row["Fact2"] = int(row["Fact2"])

    fact_table = FactTable(data)

    # Pitaj korisnika koje kolone želi da indeksira
    cols_to_index = input("Unesi kolone za indeks, npr. D1,D2,D3: ").replace(" ", "").split(',')
    indexes = {col: LSMIndex() for col in cols_to_index}

    # INSERT svih redova u indekse
    for row in data:
        for col in cols_to_index:
            indexes[col].insert(row[col], row["ID"])

    # --- Konačan pregled LSM indeksa ---
    print("\n--- Završni pregled LSM indeksa ---")
    for col, idx in indexes.items():
        print(f"\nLSM indeks za kolonu {col}:")
        idx.print_levels_summary()

    qe = QueryEngine(fact_table, indexes)

    print("\nPrimer INSERT/DELETE/SELECT upita (SQL format)")
    while True:
        query = input("SQL> ")
        if query.lower() in ['exit', 'quit']:
            break

        try:
            query_upper = query.strip().upper()

            if query_upper.startswith("INSERT"):
                row = parse_sql(query)  # sada vraća dict
                fact_table.rows.append(row)
                for col in cols_to_index:
                    indexes[col].insert(row[col], row["ID"])
                print("Red dodat.")

            elif query_upper.startswith("DELETE"):
                predicates, logic_ops = parse_sql(query)
                rows_to_delete = []
                for row in fact_table.rows:
                    match = all(row[p[0]] == p[1] for p in predicates)
                    if match:
                        rows_to_delete.append(row)
                        for col in cols_to_index:
                            indexes[col].delete(row[col], row["ID"])
                for row in rows_to_delete:
                    fact_table.rows.remove(row)
                print(f"Obrisano {len(rows_to_delete)} red/ova.")

            elif query_upper.startswith("SELECT"):
                predicates, logic_ops, aggregates, select_cols = parse_sql(query)

                # SELECT obične kolone
                if select_cols:
                    rows = qe.select_rows(predicates, logic_ops, select_cols)
                    if rows:
                        print("\nRezultat SELECT kolona:")
                        for r in rows:
                            print(r)
                    else:
                        print("Nema rezultata za dati uslov.")

                # SELECT agregacije
                for agg, col in aggregates:
                    res = qe.execute(predicates, logic_ops, aggregate=(agg, col), use_index=True)
                    print(f"{agg}({col}): {res}")

            else:
                print("Nepoznat tip SQL upita. Podržano: SELECT, INSERT, DELETE.")

        except Exception as e:
            print("Greška pri izvršavanju upita:", e)

if __name__ == "__main__":
    main()
