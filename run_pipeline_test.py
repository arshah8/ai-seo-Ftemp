import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent / "src"))
from pipeline_runner import ArticlePipelineRunner

def main():
    load_dotenv()
    vault_path = Path("./SEO_Employee_Vault")
    runner = ArticlePipelineRunner(vault_path)
    
    file_path = vault_path / "Content_Ideas" / "test_rao.md"
    if not file_path.exists():
        print(f"File not found: {file_path}")
        return
        
    content = file_path.read_text()
    print(f"Processing {file_path}...")
    success = runner.process_content_idea(file_path, content)
    print(f"Success: {success}")

if __name__ == "__main__":
    main()
