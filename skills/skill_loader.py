"""
Skill Loader for SEO Content Writing Employee

Loads and executes Agent Skills dynamically.
Skills are reusable, modular capabilities for qwen Code.
"""

import os
import sys
import importlib.util
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


class SkillExecutor:
    """
    Executes Agent Skills dynamically.
    
    Skills are loaded from the skills/ directory and executed
    with the provided parameters.
    """
    
    def __init__(self, vault_path: str, skills_dir: str = None):
        """
        Initialize the skill executor.
        
        Args:
            vault_path: Path to the Obsidian vault
            skills_dir: Path to skills directory (default: project root/skills)
        """
        self.vault_path = Path(vault_path)
        self.skills_dir = Path(skills_dir) if skills_dir else Path(__file__).parent.parent / 'skills'
        
        # Ensure vault folders exist
        self._ensure_vault_structure()
        
        logger.info(f'SkillExecutor initialized')
        logger.info(f'Vault: {self.vault_path}')
        logger.info(f'Skills directory: {self.skills_dir}')
    
    def _ensure_vault_structure(self):
        """Ensure all required vault folders exist."""
        folders = [
            'Content_Ideas',
            'Content_Briefs',
            'Drafts',
            'Pending_Approval',
            'Approved',
            'Published',
            'Done',
            'Logs'
        ]
        
        for folder in folders:
            (self.vault_path / folder).mkdir(parents=True, exist_ok=True)
    
    def list_skills(self) -> list:
        """
        List all available skills.
        
        Returns:
            List of skill names
        """
        skills = []
        
        for item in self.skills_dir.iterdir():
            if item.is_dir() and not item.name.startswith('_') and not item.name.startswith('.'):
                skill_file = item / 'skill.py'
                if skill_file.exists():
                    skills.append(item.name)
        
        logger.info(f'Available skills: {skills}')
        return skills
    
    def load_skill(self, skill_name: str):
        """
        Load a skill dynamically.
        
        Args:
            skill_name: Name of the skill to load
            
        Returns:
            Loaded skill module
        """
        skill_path = self.skills_dir / skill_name / 'skill.py'
        
        if not skill_path.exists():
            raise FileNotFoundError(f'Skill not found: {skill_name} at {skill_path}')
        
        # Load module dynamically
        spec = importlib.util.spec_from_file_location(f"{skill_name}_skill", skill_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        logger.info(f'Loaded skill: {skill_name}')
        return module
    
    def execute(self, skill_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a skill with parameters.
        
        Args:
            skill_name: Name of the skill to execute
            params: Parameters for the skill
            
        Returns:
            Result dictionary with status and output
        """
        logger.info(f'Executing skill: {skill_name}')
        logger.info(f'Parameters: {params}')
        
        try:
            # Load the skill
            skill_module = self.load_skill(skill_name)
            
            # Execute the skill
            result = skill_module.execute(params, self.vault_path)
            
            logger.info(f'Skill {skill_name} completed successfully')
            return {
                'status': 'success',
                'skill': skill_name,
                'result': result,
                'timestamp': datetime.now().isoformat()
            }
            
        except FileNotFoundError as e:
            logger.error(f'Skill not found: {e}')
            return {
                'status': 'error',
                'error': f'Skill not found: {skill_name}',
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f'Skill execution failed: {e}')
            return {
                'status': 'error',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def execute_with_llm(
        self,
        skill_name: str,
        params: Dict[str, Any],
        llm_client=None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Execute a skill using Python run() or OpenRouter fallback.
        """
        context = context or {}
        try:
            skill_module = self.load_skill(skill_name)

            if hasattr(skill_module, "run"):
                result = skill_module.run(params, self.vault_path, llm_client, context)
                return {
                    "status": "success",
                    "skill": skill_name,
                    "result": result,
                    "timestamp": datetime.now().isoformat(),
                }

            if llm_client and hasattr(skill_module, "generate_prompt"):
                prompt = skill_module.generate_prompt(params, self.vault_path)
                system = "You are an expert SEO assistant. Complete the task precisely."
                content = llm_client.generate_sync(system, prompt)
                prompt_file = self.vault_path / ".current_skill_prompt.txt"
                prompt_file.write_text(prompt)
                output_file = self.vault_path / "Logs" / f"{skill_name}_{datetime.now().strftime('%Y%m%d')}.md"
                output_file.parent.mkdir(parents=True, exist_ok=True)
                output_file.write_text(content)
                return {
                    "status": "success",
                    "skill": skill_name,
                    "result": {"output": str(output_file)},
                    "timestamp": datetime.now().isoformat(),
                }

            return self.execute(skill_name, params)

        except Exception as e:
            logger.error("Failed to execute skill with LLM: %s", e)
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
            }

    def execute_with_qwen(self, skill_name: str, params: Dict[str, Any]) -> bool:
        """Deprecated: use execute_with_llm instead."""
        logger.warning("execute_with_qwen is deprecated; use execute_with_llm")
        try:
            from llm_client import LLMClient
            llm = LLMClient()
            result = self.execute_with_llm(skill_name, params, llm)
            return result.get("status") == "success"
        except Exception as e:
            logger.error("LLM execution failed: %s", e)
            return False
    
    def _create_default_prompt(self, skill_name: str, params: Dict[str, Any]) -> str:
        """
        Create a default prompt for a skill.
        
        Args:
            skill_name: Name of the skill
            params: Parameters for the skill
            
        Returns:
            Prompt string for qwen Code
        """
        return f"""You are the SEO Content Writing Employee. Execute the {skill_name} skill.

VAULT PATH: {self.vault_path}

PARAMETERS:
{chr(10).join([f'- {key}: {value}' for key, value in params.items()])}

TASK:
1. Read Content_Handbook.md and Content_Strategy.md for guidelines
2. Execute the {skill_name} skill with the provided parameters
3. Save output to the appropriate folder
4. Update Dashboard.md with your actions
5. Log the activity

Follow the skill documentation in skills/{skill_name}/SKILL.md for detailed instructions.
"""


def main():
    """Test the skill executor."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Execute SEO Content Skills')
    parser.add_argument('--vault', type=str, required=True, help='Path to vault')
    parser.add_argument('--skill', type=str, help='Skill to execute')
    parser.add_argument('--params', type=str, nargs='*', help='Parameters in key=value format')
    parser.add_argument('--list', action='store_true', help='List available skills')
    
    args = parser.parse_args()
    
    executor = SkillExecutor(vault_path=args.vault)
    
    if args.list:
        skills = executor.list_skills()
        print(f"\n{'='*60}")
        print(f"Available Skills ({len(skills)}):")
        print(f"{'='*60}")
        for skill in skills:
            print(f"  ✅ {skill}")
        print(f"{'='*60}")
        print("\nUsage:")
        print(f"  python skills/{{skill_name}}/skill.py --vault {args.vault} --topic 'your topic'")
        print(f"\nOr use the skill loader:")
        print(f"  python skills/skill_loader.py --vault {args.vault} --skill {{skill_name}} --params topic='your topic'")
        return
    
    # Check if skill is provided
    if not args.skill:
        print("❌ Error: --skill is required when not using --list")
        parser.print_help()
        return
    
    # Parse parameters
    params = {}
    if args.params:
        for param in args.params:
            if '=' in param:
                key, value = param.split('=', 1)
                params[key] = value
    
    # Execute skill
    result = executor.execute(args.skill, params)
    
    if result['status'] == 'success':
        print(f"✅ Skill {args.skill} executed successfully")
        print(f"Result: {result['result']}")
    else:
        print(f"❌ Skill failed: {result['error']}")


if __name__ == '__main__':
    main()
