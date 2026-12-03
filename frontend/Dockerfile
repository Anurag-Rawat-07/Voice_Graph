# =====================================================================================
# frontend/Dockerfile
# PURPOSE: two targets — `dev` (Vite dev server with hot reload, used by docker-compose) and
#   `production` (static build served by nginx).
# MILESTONE: M1 (dev target), M9/M10 (production target). Status: SCAFFOLD — will NOT build until
#   frontend/SETUP.md has generated package.json (M1).
# LEARN FIRST: multi-stage builds, npm ci + lockfile caching, serving SPAs with nginx
#   (ROADMAP M1).
# CONTENTS TO IMPLEMENT / VERIFY:
#   deps:       node LTS slim; COPY package.json package-lock.json; npm ci
#   dev:        FROM deps; COPY . .; EXPOSE 5173; npm run dev -- --host 0.0.0.0
#   build:      FROM deps; COPY . .; ARG VITE_API_BASE_URL; npm run build
#   production: nginx (unprivileged image variant); copy dist/; SPA fallback to index.html
#               (nginx.conf added in M10); listens on 8080 as non-root.
# EDGE CASES & SAFETY: no secrets in build args (VITE_* vars are public by design); add a
#   .dockerignore (node_modules, dist, test-results) in M1.
# TESTS: docker-build.yaml builds the production target on tags (M9).
# REFERENCES: Docker docs "Multi-stage builds"; Vite docs "Deploying a Static Site", "Env
#   Variables and Modes"; nginx unprivileged image docs.
# =====================================================================================

FROM node:22-slim AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

FROM deps AS dev
COPY . .
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

FROM deps AS build
COPY . .
ARG VITE_API_BASE_URL
ENV VITE_API_BASE_URL=${VITE_API_BASE_URL}
RUN npm run build

FROM nginxinc/nginx-unprivileged:stable-alpine AS production
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 8080

# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: apply these changes when you reach the milestone in the header above.
# (untested) - check it against the current docs when you get to this milestone.
# =====================================================================================
# # frontend/nginx.conf (M10) - copy into the production stage:
# #   COPY nginx.conf /etc/nginx/conf.d/default.conf
# server {
#     listen 8080;                         # unprivileged image: no port 80 as non-root
#     root /usr/share/nginx/html;
#     location / {
#         try_files $uri $uri/ /index.html;  # SPA fallback: unknown paths load the app
#     }
# }
# # frontend/.dockerignore (M1):
# #   node_modules
# #   dist
# #   test-results
# #   playwright-report
