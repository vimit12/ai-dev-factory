# ai-dev-factory

AI-powered development factory built with Python, LangChain, and Pydantic.

## Project Structure

```text
ai-dev-factory/
├── src/
│   └── ai_dev_factory/
│       ├── __init__.py
│       ├── config/
│       │   └── settings.py
│       ├── models/
│       │   └── llm.py
│       ├── chains/
│       ├── schemas/
│       └── utils/
├── tests/
├── requirements/
├── .env
├── .gitignore
├── pyproject.toml
└── README.md
```

## Setup

1. Install dependencies using Poetry:

   ```bash
   poetry install
   ```

2. Configure environment variables in `.env`:

   ```env
   OPENAI_API_KEY=your_api_key_here
   OPENAI_MODEL=gpt-4o-mini
   OPENAI_TEMPERATURE=0.0
   ```

3. Run tests:

   ```bash
   PYTHONPATH=src poetry run pytest
   ```
