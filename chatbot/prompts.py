import os
from fastapi import HTTPException
from logger import logger

PROMPT_PATHS = {
    "role1": "chatbot/prompts/hr.txt",
    "role2": "chatbot/prompts/employee.txt",
    "role3": "chatbot/prompts/employer.txt"
}

def load_prompt(role: str, context: str, query: str, language: str) -> str:
    logger.debug(f"Loading prompt for role: {role}")
    prompt_file = PROMPT_PATHS.get(role)
    if not prompt_file or not os.path.exists(prompt_file):
        logger.error(f"Prompt not found for role: {role}")
        raise HTTPException(status_code=400, detail=f"Prompt not found for role '{role}'")
    with open(prompt_file, "r", encoding="utf-8") as f:
        template = f.read()
    return template.replace("{context}", context.strip()) \
                   .replace("{query}", query.strip()) \
                   .replace("{language}", language.strip())
