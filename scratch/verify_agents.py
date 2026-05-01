from skills.finance_ops import FinanceOps
from skills.code_reviewer import CodeReviewer
from skills.proposal_generator import ProposalGenerator
import os

def test_finance():
    print("Testing FinanceOps...")
    res = FinanceOps.track_api_cost(1, "gemini/gemini-2.5-pro", 1000, 500)
    print(res)
    costs = FinanceOps.get_project_costs(1)
    print(f"Total costs for project 1: ${costs}")

def test_proposal():
    print("\nTesting ProposalGenerator...")
    path = ProposalGenerator.generate_pdf_proposal("Mehmet Arıaslan", "E-Ticaret Sitesi", 5000.0, "Yüksek")
    print(f"Proposal created at: {path}")
    if os.path.exists(path):
        print("✅ PDF exists.")
    else:
        print("❌ PDF NOT FOUND.")

def test_qa():
    print("\nTesting CodeReviewer (Mock)...")
    bad_code = """
def process_data(data):
    # Bloated code
    if True:
        if True:
            for i in range(100):
                print(data)
    eval("print('danger')")
    api_key = "12345-secret"
    """
    # This will use the LLM, so we just check if it returns something
    # Since I don't want to burn tokens, I'll just check the security scan
    sec = CodeReviewer.check_security(bad_code)
    print(f"Security scan: {sec}")

if __name__ == "__main__":
    test_finance()
    test_proposal()
    test_qa()
