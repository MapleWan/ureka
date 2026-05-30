# =============================================================================
# ureka Frontend — Dockerfile
# =============================================================================
# Development:
#   docker compose up frontend
# Production:
#   TODO: Phase 9 — multi-stage build with nginx serving static files
# =============================================================================

FROM node:20-alpine

WORKDIR /app

# Install dependencies first (layer caching)
COPY package.json ./
RUN npm install

# Application code (mounted as volume during development)
COPY . .

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
