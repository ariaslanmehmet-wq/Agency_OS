"""
Agency OS V3.0 — Engineer Agent (Mühendis Ajanı)
===================================================
The Builder — Teknik Kurulum ve Kod Üretim Katmanı.

Görevleri:
  - Proje şablonlarını kurar (Expo, React Native, Next.js, Flutter)
  - Kod dosyaları yazar
  - Terminal komutları çalıştırır
  - Git commit yapar
  - Tamamlanan projeleri GitHub'a yükler
"""

from crewai import Agent, Task, Crew
from agents.base_agent import BaseAgent
from skills.file_ops import write_to_file, read_from_file, list_directory
from skills.terminal_ops import execute_command
from skills.git_ops import git_commit
from skills.project_template import setup_project_template
from memory.rag_engine import RAGEngine


class EngineerAgent(BaseAgent):
    """
    Mühendis Ajanı — Kod yazar ve proje kurar.
    
    Kullanım:
        eng = EngineerAgent()
        result = eng.setup_project("expo-typescript", "VetApp")
        result = eng.write_code("main.py", code_content)
    """

    SKILLS = [
        write_to_file, read_from_file, list_directory,
        execute_command, git_commit, setup_project_template
    ]

    def __init__(self):
        self.rag = RAGEngine()
        self.agent = self._build_agent(
            role="Yazılım Mühendisi (The Builder)",
            goal=(
                "Müşteri projelerini sıfırdan kurmak, kod yazmak, test etmek "
                "ve teslime hazır hale getirmek. Expo, React Native, Next.js "
                "ve Flutter projelerinde uzman."
            ),
            backstory=(
                "Sen, full-stack yazılım geliştirme konusunda 10+ yıl deneyimli "
                "bir yazılım mühendisisin. Mobil (Expo, React Native, Flutter) ve "
                "web (Next.js, React) projelerini sıfırdan kurabilir, temiz kod "
                "yazabilir ve projeyi teslime hazır hale getirebilirsin. "
                "Her zaman best-practice'leri takip edersin."
            ),
            tools=self.SKILLS,
            allow_delegation=False,
            max_iter=30,
        )

    def setup_project(self, template_type: str, project_name: str) -> dict:
        """
        Yeni proje şablonu kurar.
        
        Args:
            template_type: Şablon türü (expo-blank, expo-typescript, nextjs vb.)
            project_name: Proje adı
        """
        task = Task(
            description=(
                f"'{project_name}' adında bir '{template_type}' projesi kur.\n\n"
                f"Adımlar:\n"
                f"1. 'Setup Project Template' aracını kullanarak şablonu kur\n"
                f"   template_type: {template_type}\n"
                f"   project_name: {project_name}\n"
                f"2. Proje dizinindeki dosyaları listele\n"
                f"3. Projenin başarıyla oluşturulduğunu doğrula\n"
            ),
            expected_output=(
                f"'{project_name}' projesi başarıyla kuruldu. "
                f"Proje yapısı ve dosya listesi."
            ),
            agent=self.agent
        )

        crew = Crew(agents=[self.agent], tasks=[task], verbose=True)

        print(f"\n⚙️ [Engineer] '{project_name}' ({template_type}) kuruluyor...")
        result = crew.kickoff()

        return {
            "success": True,
            "project_name": project_name,
            "template": template_type,
            "output": str(result)
        }

    def write_feature(self, project_path: str, feature_description: str) -> dict:
        """
        Projeye yeni özellik ekler.
        
        Args:
            project_path: Proje dizin yolu
            feature_description: Eklenecek özelliğin açıklaması
        """
        # RAG'dan geçmiş projelerden bağlam çek
        context = self.rag.get_context(
            feature_description,
            collection="knowledge_base",
            top_k=2
        )

        task = Task(
            description=(
                f"Aşağıdaki özelliği '{project_path}' projesine ekle:\n\n"
                f"Özellik: {feature_description}\n\n"
                f"Kurallar:\n"
                f"1. Önce mevcut proje yapısını 'List Directory Contents' ile incele\n"
                f"2. İlgili dosyaları 'Read from File' ile oku\n"
                f"3. Yeni kod dosyalarını 'Write to File' ile yaz\n"
                f"4. Gerekirse terminal komutları ile bağımlılık kur\n"
                f"5. Değişiklikleri 'Git Commit' ile kaydet\n\n"
                f"Bağlam:\n{context[:800] if context else 'Yok'}"
            ),
            expected_output=(
                "Özellik başarıyla eklendi. Oluşturulan/değiştirilen dosyaların listesi "
                "ve yapılan değişikliklerin özeti."
            ),
            agent=self.agent
        )

        crew = Crew(agents=[self.agent], tasks=[task], verbose=True)
        result = crew.kickoff()

        return {
            "success": True,
            "feature": feature_description,
            "output": str(result)
        }

    def build_custom_project(self, project_spec: str) -> dict:
        """
        Özel proje talimatlarına göre proje oluşturur.
        """
        task = Task(
            description=(
                f"Aşağıdaki proje spesifikasyonuna göre tam bir proje oluştur:\n\n"
                f"{project_spec}\n\n"
                f"Adımlar:\n"
                f"1. Uygun şablonu seçip projeyi kur\n"
                f"2. Gerekli dosyaları oluştur\n"
                f"3. Bağımlılıkları kur\n"
                f"4. Temel işlevselliği test et\n"
                f"5. Git commit ile kaydet"
            ),
            expected_output="Proje başarıyla oluşturuldu. Dosya yapısı ve kullanım talimatları.",
            agent=self.agent
        )

        crew = Crew(agents=[self.agent], tasks=[task], verbose=True)
        result = crew.kickoff()

        return {"success": True, "output": str(result)}

    def get_agent(self) -> Agent:
        """CrewAI Agent instance'ını döndürür."""
        return self.agent
