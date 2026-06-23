FROM node:22-alpine AS build

WORKDIR /app
ARG VITE_API_BASE_URL=http://api.localhost
ARG VITE_DOCS_URL=http://docs.localhost
ENV VITE_API_BASE_URL=${VITE_API_BASE_URL}
ENV VITE_DOCS_URL=${VITE_DOCS_URL}

COPY package.json package-lock.json ./
COPY VERSIONS ./
COPY frontend/package.json ./frontend/package.json
RUN npm ci

COPY frontend ./frontend
RUN npm run frontend:build

FROM nginx:1.27-alpine

COPY docker/nginx-spa.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/frontend/dist /usr/share/nginx/html

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD wget -qO- http://127.0.0.1/ >/dev/null || exit 1
