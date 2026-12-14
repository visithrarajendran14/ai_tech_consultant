# Build Notes
1. Built modular Python files with Pydantic schemas first so interfaces between Task 1, Task 2, and Task 3 stay clean.
2. Added an offline deterministic fallback in KnowledgeBrain so tests run reliably even without an active API key, while supporting OpenAI structured outputs when OPENAI_API_KEY is set.
3. Created run_tests.py to verify 21 scenarios across pricing, policies, escalations, learning loops, and SOW change requests.