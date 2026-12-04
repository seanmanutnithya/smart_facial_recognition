# ---- stage 1: build the Flutter web app ----
FROM ghcr.io/cirruslabs/flutter:stable AS build
WORKDIR /app
COPY pubspec.yaml ./
RUN flutter pub get
COPY . .
# platform folders are not stored in git, so generate the web one here
RUN flutter create --platforms=web . && flutter pub get
ARG API_BASE_URL=/api/v1
ARG USE_MOCK=true
RUN flutter build web --release \
    --dart-define=API_BASE_URL=${API_BASE_URL} \
    --dart-define=USE_MOCK=${USE_MOCK}

# ---- stage 2: serve it with nginx ----
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/build/web /usr/share/nginx/html
EXPOSE 80
