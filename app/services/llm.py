import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def get_llm(model: str) -> ChatOpenAI:
    return ChatOpenAI(
        model=model,
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        temperature=0,
    )


def get_classifier_llm() -> list[str]:
    models = [
        "z-ai/glm-4.5-air:free",                    # fast + reliable
        "nvidia/nemotron-3-nano-30b-a3b:free",       # fallback
        "meta-llama/llama-3.3-70b-instruct:free",    # strong but slow
    ]
    return models
