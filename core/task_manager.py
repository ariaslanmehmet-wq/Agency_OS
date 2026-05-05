import psycopg2
import psycopg2.extras
import json
import uuid
import datetime
from pathlib import Path
from config.settings import Settings

class TaskManager:
    """Arka plan görevlerinin durumunu SQLite üzerinde takip eden sınıf."""
    
    def __init__(self, db_url: str = None):
        self.db_url = db_url or Settings.DATABASE_URL
        if not self.db_url:
            raise ValueError("DATABASE_URL must be set in .env")
        self._init_db()

    def _get_conn(self):
        return psycopg2.connect(self.db_url)

    def _init_db(self):
        with self._get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS tasks (
                        id TEXT PRIMARY KEY,
                        task_type TEXT NOT NULL,
                        status TEXT NOT NULL,
                        result TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
            conn.commit()

    def create_task(self, task_type: str) -> str:
        """Yeni bir görev kaydı oluşturur ve IDsini döner."""
        task_id = str(uuid.uuid4())
        with self._get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    'INSERT INTO tasks (id, task_type, status) VALUES (%s, %s, %s)',
                    (task_id, task_type, 'PENDING')
                )
            conn.commit()
        return task_id

    def update_task(self, task_id: str, status: str, result: dict = None):
        """Görev durumunu ve sonucunu günceller."""
        result_json = json.dumps(result) if result is not None else None
        now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with self._get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    '''UPDATE tasks 
                       SET status = %s, result = %s, updated_at = %s 
                       WHERE id = %s''',
                    (status, result_json, now, task_id)
                )
            conn.commit()

    def get_task(self, task_id: str) -> dict:
        """Belirtilen görevin detaylarını getirir."""
        with self._get_conn() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                cursor.execute('SELECT * FROM tasks WHERE id = %s', (task_id,))
                row = cursor.fetchone()
                
                if row:
                    task_dict = dict(row)
                    if task_dict.get('result'):
                        try:
                            task_dict['result'] = json.loads(task_dict['result'])
                        except:
                            pass
                    return task_dict
                return None
