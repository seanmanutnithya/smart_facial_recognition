# Smart Facial System - Client

Flutter client for the Smart Facial Recognition project.

## Setup

    cd client
    copy .env.example .env
    flutter pub get
    flutter run

Edit `.env` so the URLs match your servers:

- Android emulator: `http://10.0.2.2:8000` and `http://10.0.2.2:8001`
- Real phone: your computer's Wi-Fi IP, e.g. `http://192.168.1.10:8000`
- Chrome / desktop: `http://localhost:8000` and `http://localhost:8001`

`.env` is not committed to Git.

## Structure

- `lib/services/`: HTTP client, backend and AI services
- `lib/auth/`: login/logout and session token
- `lib/features/`: facial recognition and logs controllers
- `lib/providers/`: `AppProvider` (shared state for the UI)
- `lib/validation/`: form and image validation
- `lib/screens/`, `lib/widgets/`: UI

## Notes

Face recognition uses `dart:io` files, so test it on Android/iOS, not Chrome.