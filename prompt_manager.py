"""
Prompt Manager Module
Loads and manages LLM prompts from external file
"""

from pathlib import Path
from typing import Dict


class PromptManager:
    """Load and manage prompts from prompts.txt file"""

    def __init__(self, prompts_file: str = "prompts.txt"):
        """
        Initialize PromptManager

        Args:
            prompts_file: Path to the prompts.txt file
        """
        self.prompts_file = prompts_file
        self.prompts: Dict[str, str] = {}
        self._load_prompts()

    def _load_prompts(self) -> None:
        """Load all prompts from the prompts.txt file"""
        try:
            with open(self.prompts_file, "r", encoding="utf-8") as f:
                content = f.read()

            # Split by [PROMPT_NAME] sections
            sections = content.split("[")
            for section in sections[1:]:  # Skip empty first element
                if "]" not in section:
                    continue

                lines = section.split("]", 1)
                prompt_name = lines[0].strip()
                prompt_content = lines[1].strip()

                # Remove comment lines starting with #
                prompt_lines = []
                for line in prompt_content.split("\n"):
                    if not line.strip().startswith("#"):
                        prompt_lines.append(line)

                self.prompts[prompt_name] = "\n".join(prompt_lines).strip()

            print(f"Loaded {len(self.prompts)} prompts from {self.prompts_file}")
        except FileNotFoundError:
            print(f"Warning: Prompts file not found: {self.prompts_file}")
        except Exception as e:
            print(f"Error loading prompts: {e}")

    def get_prompt(self, prompt_name: str) -> str:
        """
        Get a prompt by name

        Args:
            prompt_name: Name of the prompt (e.g., 'CODE_GENERATION')

        Returns:
            Prompt template string with {placeholder} variables
        """
        return self.prompts.get(prompt_name, "")

    def format_prompt(self, prompt_name: str, **kwargs) -> str:
        """
        Get a prompt and format it with provided variables

        Args:
            prompt_name: Name of the prompt
            **kwargs: Variables to substitute in the prompt

        Returns:
            Formatted prompt string
        """
        prompt = self.get_prompt(prompt_name)
        if not prompt:
            return ""
        try:
            return prompt.format(**kwargs)
        except KeyError as e:
            print(f"Error formatting prompt {prompt_name}: Missing variable {e}")
            return prompt

    def list_prompts(self) -> list:
        """List all available prompt names"""
        return list(self.prompts.keys())
