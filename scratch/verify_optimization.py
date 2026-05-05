from skills.competitor_scout import CompetitorScout
from memory.rag_engine import RAGEngine
import os

def test_html_cleaning():
    print("Testing HTML Cleaning & Markdown Conversion...")
    html = """
    <html>
        <head><title>Test</title></head>
        <body>
            <nav>Menu</nav>
            <style>.header { color: red; }</style>
            <script>alert('hello');</script>
            <h1>Main Title</h1>
            <p>This is a test paragraph.</p>
            <footer>Footer</footer>
        </body>
    </html>
    """
    clean = CompetitorScout._clean_html_to_markdown(html)
    print("Cleaned Content:")
    print(f"'{clean}'")
    
    if "Menu" not in clean and "alert" not in clean and "Main Title" in clean:
        print("✅ HTML Cleaning success.")
    else:
        print("❌ HTML Cleaning failed.")
        
    # Test char limit (simulate long content)
    long_html = "<h1>" + "A" * 3000 + "</h1>"
    clean_long = CompetitorScout._clean_html_to_markdown(long_html)
    # The analyze_competitor method truncates to 2500, but _clean_html_to_markdown returns everything
    # So we check the logic in analyze_competitor via a mock or just verify character count
    print(f"Cleaned long content length: {len(clean_long)}")

def test_rag_threshold():
    print("\nTesting RAG Threshold...")
    rag = RAGEngine()
    # Add a unique piece of knowledge
    rag.add_knowledge("The secret code for the vault is 998877.", tags="secret", source="test")
    
    # 1. High similarity search
    context_high = rag.get_context("secret code for the vault", top_k=1)
    print(f"High similarity context: {len(context_high)} chars")
    if "998877" in context_high:
        print("✅ High similarity match success.")
    else:
        print("❌ High similarity match failed.")

    # 2. Low similarity search (should be filtered)
    context_low = rag.get_context("how to make a cake", top_k=1)
    print(f"Low similarity context: '{context_low}'")
    if context_low == "":
        print("✅ Low similarity filtering success.")
    else:
        print("❌ Low similarity filtering failed.")

if __name__ == "__main__":
    test_html_cleaning()
    test_rag_threshold()
