FROM nginx:stable-alpine

# Install available security updates for Alpine packages
RUN apk update && apk upgrade --no-cache

COPY index.html /usr/share/nginx/html/index.html

EXPOSE 80
