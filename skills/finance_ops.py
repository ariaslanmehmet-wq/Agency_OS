import sqlite3
from datetime import datetime
from config.settings import Settings

class FinanceOps:
    """Finansal operasyonlar ve bütçe takibi araçları."""

    @staticmethod
    def _get_connection():
        return sqlite3.connect(Settings.DB_PATH)

    @staticmethod
    def track_api_cost(project_id: int, model: str, prompt_tokens: int, completion_tokens: int):
        """API maliyetini veritabanına kaydeder."""
        # Basit maliyet tahmini (1k token başına dolar)
        pricing = {
            "gemini/gemini-2.5-pro": 0.015,  # Tahmini
            "openrouter/meta-llama/llama-3.1-8b-instruct:free": 0.0,
            "xai/grok-2-latest": 0.01,
            "gpt-4": 0.03,
            "gpt-3.5-turbo": 0.002
        }
        
        rate = pricing.get(model, 0.01)
        total_tokens = prompt_tokens + completion_tokens
        cost = (total_tokens / 1000) * rate

        conn = FinanceOps._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS api_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                model TEXT,
                prompt_tokens INTEGER,
                completion_tokens INTEGER,
                total_tokens INTEGER,
                cost REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            INSERT INTO api_usage (project_id, model, prompt_tokens, completion_tokens, total_tokens, cost)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (project_id, model, prompt_tokens, completion_tokens, total_tokens, cost))
        
        conn.commit()
        conn.close()
        return f"Maliyet kaydedildi: ${cost:.4f} ({total_tokens} token)"

    @staticmethod
    def get_project_costs(project_id: int):
        """Bir projenin toplam maliyetini döndürür."""
        conn = FinanceOps._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT SUM(cost) FROM api_usage WHERE project_id = ?', (project_id,))
        total_cost = cursor.fetchone()[0] or 0.0
        conn.close()
        return total_cost

    @staticmethod
    def calculate_roi(project_id: int, revenue: float):
        """ROI analizi yapar."""
        costs = FinanceOps.get_project_costs(project_id)
        # Personel maliyeti simülasyonu (Sabit 500$)
        total_costs = costs + 500.0
        
        if total_costs == 0:
            return "Maliyet verisi bulunamadı."
            
        roi = ((revenue - total_costs) / total_costs) * 100
        return {
            "project_id": project_id,
            "api_costs": costs,
            "total_costs": total_costs,
            "revenue": revenue,
            "roi": f"{roi:.2f}%",
            "status": "Karlı" if roi > 0 else "Zarar"
        }
