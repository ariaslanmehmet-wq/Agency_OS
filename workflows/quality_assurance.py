from crewai import Crew, Process, Task
from agents.engineer_agent import EngineerAgent
from agents.qa_agent import QAAgent
from skills.file_ops import read_file
from skills.code_reviewer import CodeReviewer

class QAWorkflow:
    """Yazılım geliştirme ve kalite kontrol iş akışı."""

    def __init__(self):
        self.engineer = EngineerAgent().create()
        self.qa = QAAgent().create()

    def run(self, project_goal: str):
        """Uçtan uca kod yazım ve denetim sürecini çalıştırır."""
        
        # 1. Görev: Mühendis kod yazar
        coding_task = Task(
            description=f"Şu hedef için kod yaz: {project_goal}. Karpathy kurallarına (simplicity) uy.",
            agent=self.engineer,
            expected_output="Hedefe uygun, temiz ve test edilebilir kod dosyaları."
        )

        # 2. Görev: QA kodu denetler
        review_task = Task(
            description="Mühendisin yazdığı kodu Karpathy ve OWASP standartlarına göre incele. Hata veya bloating varsa düzeltme talep et.",
            agent=self.qa,
            context=[coding_task],
            expected_output="Kod inceleme raporu ve onay durumu."
        )

        crew = Crew(
            agents=[self.engineer, self.qa],
            tasks=[coding_task, review_task],
            process=Process.sequential,
            verbose=True
        )

        return crew.kickoff()
