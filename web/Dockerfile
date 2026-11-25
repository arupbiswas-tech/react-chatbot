# ---- Stage 1: build the static site ----
# Debian-based (not alpine): the lockfile was generated on glibc, and the
# build tooling ships platform-specific native binaries.
FROM node:24-slim AS build

WORKDIR /app

# Dependencies first, for layer caching
COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# Vite inlines VITE_* values at build time, so they are build args, not runtime env
ARG VITE_API_URL=http://localhost:8000
ARG VITE_USE_MOCK=false
ENV VITE_API_URL=$VITE_API_URL \
    VITE_USE_MOCK=$VITE_USE_MOCK

RUN npm run build

# ---- Stage 2: serve with nginx (runs as non-root, listens on 8080) ----
FROM nginxinc/nginx-unprivileged:1.28-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

USER nginx
EXPOSE 8080
