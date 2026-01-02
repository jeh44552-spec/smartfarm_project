import sqlite3
class DatabaseManager:
    def __init__(self, db_path):
        self.db_path = db_path
        self._init_db()
    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("CREATE TABLE IF NOT EXISTS sensor_log (timestamp TEXT, tds REAL)")
        conn.commit()
        conn.close()
    def insert_sensor_data(self, data):
        if not data: return
        conn = sqlite3.connect(self.db_path)
        conn.execute("INSERT INTO sensor_log VALUES (?,?)", (data['timestamp'], data.get('tds')))
        conn.commit()
        conn.close()
