class FactTable:
    def __init__(self, rows):
        self.rows = rows
        self.data = rows  # za kompatibilnost sa QueryEngine

    def get_row_by_id(self, row_id):
        for row in self.rows:
            if int(row["ID"]) == int(row_id):
                return row
        return None
