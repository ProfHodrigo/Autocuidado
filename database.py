import sqlite3
import datetime
from typing import List, Tuple, Optional
from dataclasses import dataclass
from config import DATABASE_PATH

@dataclass
class WeightEntry:
    id: Optional[int]
    date: str
    weight: float
    notes: Optional[str] = None

@dataclass
class Medication:
    id: Optional[int]
    name: str
    dosage: str
    frequency: str
    time_of_day: str
    active: bool = True
    notes: Optional[str] = None

@dataclass
class MedicationLog:
    id: Optional[int]
    medication_id: int
    date_time: str
    taken: bool
    notes: Optional[str] = None

class DatabaseManager:
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.init_database()
    
    def init_database(self):
        """Inicializa o banco de dados com as tabelas necessárias"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabela de peso
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weight_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                weight REAL NOT NULL,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabela de medicamentos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS medications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                dosage TEXT NOT NULL,
                frequency TEXT NOT NULL,
                time_of_day TEXT NOT NULL,
                active BOOLEAN DEFAULT 1,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabela de log de medicamentos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS medication_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                medication_id INTEGER,
                date_time TEXT NOT NULL,
                taken BOOLEAN NOT NULL,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (medication_id) REFERENCES medications (id)
            )
        ''')
        
        # Tabela de configurações
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()

    def get_all_weight_entries(self) -> List[WeightEntry]:
        """Recupera TODAS as entradas de peso (sem limite)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, date, weight, notes FROM weight_entries 
            ORDER BY date DESC
        ''')
        rows = cursor.fetchall()
        conn.close()

        return [WeightEntry(id=row[0], date=row[1], weight=row[2], notes=row[3])
                for row in rows]

    def get_all_medication_logs(self, date_from: str = None) -> List[MedicationLog]:
        """Recupera logs de medicamentos (sem limite ou com data inicial)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        query = 'SELECT id, medication_id, date_time, taken, notes FROM medication_logs'
        params = []

        if date_from:
            query += ' WHERE date_time >= ?'
            params.append(date_from)

        query += ' ORDER BY date_time DESC'

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        return [MedicationLog(id=row[0], medication_id=row[1],
                              date_time=row[2], taken=bool(row[3]), notes=row[4])
                for row in rows]
    
    # Métodos para Weight Entries
    def add_weight_entry(self, weight: float, date: str = None, notes: str = None) -> int:
        """Adiciona uma entrada de peso"""
        if date is None:
            date = datetime.date.today().strftime("%Y-%m-%d")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO weight_entries (date, weight, notes)
            VALUES (?, ?, ?)
        ''', (date, weight, notes))
        
        entry_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return entry_id
    
    def get_weight_entries(self, limit: int = None) -> List[WeightEntry]:
        """Recupera entradas de peso"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = 'SELECT id, date, weight, notes FROM weight_entries ORDER BY date DESC'
        if limit:
            query += f' LIMIT {limit}'
        
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        return [WeightEntry(id=row[0], date=row[1], weight=row[2], notes=row[3]) 
                for row in rows]
    
    def delete_weight_entry(self, entry_id: int):
        """Remove uma entrada de peso"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM weight_entries WHERE id = ?', (entry_id,))
        conn.commit()
        conn.close()
    
    # Métodos para Medications
    def add_medication(self, name: str, dosage: str, frequency: str, 
                      time_of_day: str, notes: str = None) -> int:
        """Adiciona um medicamento"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO medications (name, dosage, frequency, time_of_day, notes)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, dosage, frequency, time_of_day, notes))
        
        med_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return med_id
    
    def get_medications(self, active_only: bool = True) -> List[Medication]:
        """Recupera medicamentos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = 'SELECT id, name, dosage, frequency, time_of_day, active, notes FROM medications'
        if active_only:
            query += ' WHERE active = 1'
        query += ' ORDER BY name'
        
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        return [Medication(id=row[0], name=row[1], dosage=row[2], 
                          frequency=row[3], time_of_day=row[4], 
                          active=bool(row[5]), notes=row[6]) 
                for row in rows]
    
    def update_medication(self, medication_id: int, **kwargs):
        """Atualiza um medicamento"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        fields = []
        values = []
        for key, value in kwargs.items():
            if key in ['name', 'dosage', 'frequency', 'time_of_day', 'active', 'notes']:
                fields.append(f'{key} = ?')
                values.append(value)
        
        if fields:
            values.append(medication_id)
            query = f'UPDATE medications SET {", ".join(fields)} WHERE id = ?'
            cursor.execute(query, values)
            conn.commit()
        
        conn.close()
    
    def delete_medication(self, medication_id: int):
        """Remove um medicamento"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Remove logs relacionados
        cursor.execute('DELETE FROM medication_logs WHERE medication_id = ?', (medication_id,))
        # Remove medicamento
        cursor.execute('DELETE FROM medications WHERE id = ?', (medication_id,))
        
        conn.commit()
        conn.close()
    
    # Métodos para Medication Logs
    def add_medication_log(self, medication_id: int, taken: bool, 
                          date_time: str = None, notes: str = None) -> int:
        """Adiciona um log de medicamento"""
        if date_time is None:
            date_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO medication_logs (medication_id, date_time, taken, notes)
            VALUES (?, ?, ?, ?)
        ''', (medication_id, date_time, taken, notes))
        
        log_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return log_id
    
    def get_medication_logs(self, medication_id: int = None, 
                           date_from: str = None, date_to: str = None) -> List[MedicationLog]:
        """Recupera logs de medicamentos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = 'SELECT id, medication_id, date_time, taken, notes FROM medication_logs'
        conditions = []
        params = []
        
        if medication_id:
            conditions.append('medication_id = ?')
            params.append(medication_id)
        
        if date_from:
            conditions.append('date_time >= ?')
            params.append(date_from)
        
        if date_to:
            conditions.append('date_time <= ?')
            params.append(date_to)
        
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)
        
        query += ' ORDER BY date_time DESC'
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [MedicationLog(id=row[0], medication_id=row[1], 
                             date_time=row[2], taken=bool(row[3]), notes=row[4]) 
                for row in rows]
    
    # Métodos para Settings
    def get_setting(self, key: str, default=None):
        """Recupera uma configuração"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT value FROM settings WHERE key = ?', (key,))
        row = cursor.fetchone()
        conn.close()
        
        return row[0] if row else default
    
    def set_setting(self, key: str, value: str):
        """Define uma configuração"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO settings (key, value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        ''', (key, value))
        
        conn.commit()
        conn.close()
