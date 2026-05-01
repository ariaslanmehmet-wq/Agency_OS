from agents.base_agent import BaseAgent
from skills.code_reviewer import CodeReviewer
from skills.bug_fixer import BugFixer
from skills.doc_generator import DocGenerator

class QAAgent(BaseAgent):
    """
    Kalite Güvence ve Güvenlik (QA & Security Agent)
    
    Engineer Agent'ın çıktısını denetler, güvenlik testleri yapar ve dokümantasyon üretir.
    """

    def create(self):
        return self._build_agent(
            role="Kalite Güvence ve Güvenlik Uzmanı",
            goal="Üretilen kodun Karpathy kurallarına uygunluğunu, güvenliğini ve hatasız olmasını sağlamak.",
            backstory="""Siz titiz bir QA mühendisi ve güvenlik uzmanısınız. 
            Karpathy kurallarını bir din gibi takip eder, bloated koddan nefret edersiniz. 
            OWASP standartlarını ezbere bilir ve dokümantasyonun mükemmel olmasını istersiniz.""",
            tools=[]
        )
