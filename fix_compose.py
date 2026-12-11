compose_content = """name: apiportal
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_USER: apiuser
      POSTGRES_PASSWORD: apipass
      POSTGRES_DB: apidb
    ports:
      - "5448:5432"
    volumes:
      - api-data:/var/lib/postgresql/data
      - ./backend/schema.sql:/docker-entrypoint-initdb.d/01-schema.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U apiuser -d apidb"]
      interval: 3s
      timeout: 3s
      retries: 20

  redis:
    image: redis:7
    ports:
      - "6388:6379"

  backend:
    build: ./backend
    environment:
      - DATABASE_URL=postgresql://apiuser:apipass@db:5432/apidb?sslmode=disable
      - REDIS_URL=redis:6379
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_started
    ports:
      - "8007:8007"

  frontend:
    build: ./frontend
    ports:
      - "5183:5183"
    depends_on:
      - backend

volumes:
  api-data:
"""
with open("docker-compose.yml", "w", encoding="utf-8", newline="\n") as f:
    f.write(compose_content)
print("docker-compose.yml fixed! Removed backend volume mount.")
