# Stage 1: Group 1's own Vue 3 app, compiled to live under /g1-app/ and call the agent only through /api/g1/*.
# The source comes from the named context `g1ui` (docker-compose.yml), since the root .dockerignore excludes agents/.
FROM node:20-alpine AS g1-ui
WORKDIR /ui
COPY --from=g1ui package*.json ./
RUN if [ -f package-lock.json ]; then npm ci --no-audit --no-fund; else npm install --no-audit --no-fund; fi
COPY --from=g1ui . .
ENV VITE_BASE=/g1-app/ VITE_API_BASE=/api/g1
RUN npm run build

# Stage 1b: libraries for G2's ISO Studio functions (Markdown + Mermaid), served locally from /vendor/ (no CDN).
FROM node:20-alpine AS vendor
WORKDIR /v
RUN npm init -y >/dev/null && npm install --no-audit --no-fund marked@15 dompurify@3 mermaid@11 \
 && mkdir /out && cp node_modules/marked/lib/marked.esm.js /out/marked.esm.js \
 && cp node_modules/dompurify/dist/purify.es.mjs /out/purify.es.js \
 && cp node_modules/mermaid/dist/mermaid.min.js /out/mermaid.min.js

# Stage 2: the unified platform frontend (unchanged) + the isolated G1 app.
FROM nginx:1.27-alpine
COPY docker/frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY frontend /usr/share/nginx/html
COPY --from=g1-ui /ui/dist /usr/share/nginx/html/g1-app
COPY --from=vendor /out /usr/share/nginx/html/vendor
HEALTHCHECK --interval=10s --timeout=3s --retries=5 CMD wget -qO- http://127.0.0.1/ >/dev/null || exit 1
