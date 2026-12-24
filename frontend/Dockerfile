FROM node:24-bookworm-slim AS build
WORKDIR /build
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY index.html vite.config.js ./
COPY src/ src/
RUN npm run build

FROM nginx:stable-alpine-slim
RUN apk upgrade --no-cache
COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=build /build/dist/ /srv/web/
USER nginx
ENTRYPOINT ["nginx", "-g", "daemon off;"]
