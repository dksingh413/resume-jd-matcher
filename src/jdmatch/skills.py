"""Skill vocabulary and extraction.

Each canonical skill maps to the spellings people actually use in resumes and job posts.
Matching is case-insensitive and respects word boundaries, so "Java" does not match
"JavaScript" and "Go" does not match "good".
"""

from __future__ import annotations

import re
from functools import lru_cache

SKILLS: dict[str, list[str]] = {
    # Languages
    "Python": ["python"],
    "JavaScript": ["javascript", "js", "es6"],
    "TypeScript": ["typescript", "ts"],
    "Java": ["java"],
    "Go": ["golang", "go lang"],
    "PHP": ["php"],
    "SQL": ["sql"],
    "C#": ["c#", "csharp"],
    "Rust": ["rust"],
    # Frontend
    "React": ["react", "react.js", "reactjs"],
    "Next.js": ["next.js", "nextjs", "next js"],
    "Vue": ["vue", "vue.js", "vuejs"],
    "Angular": ["angular"],
    "HTML/CSS": ["html", "css", "html5", "css3"],
    "Tailwind CSS": ["tailwind", "tailwindcss"],
    "Redux": ["redux"],
    # Backend
    "Node.js": ["node", "node.js", "nodejs"],
    "Express": ["express.js", "expressjs"],
    "NestJS": ["nestjs", "nest.js"],
    "FastAPI": ["fastapi"],
    "Django": ["django"],
    "Flask": ["flask"],
    "Laravel": ["laravel"],
    "Spring Boot": ["spring boot", "springboot"],
    "GraphQL": ["graphql"],
    "REST APIs": ["restful", "rest api", "rest apis"],
    "Microservices": ["microservices", "microservice"],
    # Data
    "PostgreSQL": ["postgresql", "postgres"],
    "MySQL": ["mysql"],
    "MongoDB": ["mongodb", "mongo"],
    "Redis": ["redis"],
    "Elasticsearch": ["elasticsearch", "elastic search"],
    "Kafka": ["kafka"],
    "RabbitMQ": ["rabbitmq"],
    # Cloud and DevOps
    "AWS": ["aws", "amazon web services"],
    "GCP": ["gcp", "google cloud"],
    "Azure": ["azure"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "Terraform": ["terraform"],
    "CI/CD": ["ci/cd", "cicd", "continuous integration", "github actions", "jenkins"],
    "Linux": ["linux"],
    # AI and ML
    "LLMs": ["llm", "llms", "large language model", "large language models"],
    "RAG": ["rag", "retrieval augmented generation", "retrieval-augmented generation"],
    "LangChain": ["langchain"],
    "LlamaIndex": ["llamaindex", "llama index"],
    "Vector Databases": ["vector database", "vector databases", "pinecone", "chroma", "pgvector",
                         "weaviate", "qdrant", "faiss"],
    "Prompt Engineering": ["prompt engineering", "prompting"],
    "AI Agents": ["ai agent", "ai agents", "agentic", "tool calling", "function calling"],
    "OpenAI API": ["openai"],
    "Machine Learning": ["machine learning", "ml"],
    "PyTorch": ["pytorch"],
    "TensorFlow": ["tensorflow"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "Pandas": ["pandas"],
    "NLP": ["nlp", "natural language processing"],
    # Practices
    "Testing": ["unit testing", "pytest", "jest", "tdd", "playwright", "cypress"],
    "System Design": ["system design", "distributed systems"],
    "Agile": ["agile", "scrum"],
    "Team Leadership": ["team lead", "led a team", "mentoring", "mentored", "people management"],
}


@lru_cache(maxsize=1)
def _patterns() -> list[tuple[str, re.Pattern[str]]]:
    compiled = []
    for canonical, aliases in SKILLS.items():
        alts = "|".join(re.escape(a) for a in sorted(aliases, key=len, reverse=True))
        # Lookarounds instead of \b so aliases like "c#" and "ci/cd" still match.
        compiled.append((canonical, re.compile(rf"(?<![\w.#+/-])(?:{alts})(?![\w#+/])", re.I)))
    return compiled


def extract_skills(text: str) -> set[str]:
    """Return the canonical skills mentioned in `text`."""
    return {canonical for canonical, pattern in _patterns() if pattern.search(text)}
