Tech:

- SQLite for DB
- SQAlchemy for ORM
- FastAPI for API
- uv package/env manager
- pytest for testing

Approach:

1. Start with simple fast api router with health endpoint
2. Use layered archiecture db <-> orm <-> repo <-> controller
   - user
   - tasks
3. Build db session manager (singleton instance?)
4. Build minimal tests for each feature added
