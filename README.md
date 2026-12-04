# Smart Facial Recognition - Flutter client + Docker

Layouts built (from spec section 5): **5.1** real-time scan, **5.2** scan result,
**5.4** live tracking, **5.5** people filter, **5.6** CRUD (students, schedules),
**5.7** change status, **5.8** filter by schedule, **5.9** semester/year report,
**5.10** auto-mark absent.

## Project layout
```
client/lib
  core/        constants, theme, formatters, image utils
  features/    models + repositories (interface, mock, API) per feature
  providers/   Riverpod state (scan controller, records, people, ...)
  screens/     one file per layout
  widgets/     shared UI pieces (chips, table, camera, dialogs)
backend/       FastAPI + InsightFace matching server
docker-compose.yml
```
Rule: screens never talk to the server. They use a **repository** through a
**provider**, so mock data and the real API are swapped in one place.

## Steps (one git commit each: see `git log --oneline`)
1. Scaffold  2. Core  3. Models  4. Repositories + providers  5. Shared widgets
6. 5.1 + 5.2 scan  7. 5.4 + 5.7 + 5.10 session  8. 5.5 people
9. 5.6 CRUD  10. 5.8 + 5.9 history/reports  11. App shell + tests
12. Docker + backend

## Run without Docker
```bash
cd client
flutter create .            # generates platform folders once
flutter pub get
flutter run -d chrome       # sample data, works with or without a camera
flutter test
```

## Run with Docker
```bash
cp .env.example .env        # USE_MOCK=true  -> UI with sample data
docker compose up --build   # open http://localhost:8080
```
Real face matching: set `USE_MOCK=false`, rebuild, then enroll someone:
```bash
curl -F code=e20240794 -F name="TANG SOVANOUDOM" -F group=CS-Y3-A \
     -F images=@face1.jpg -F images=@face2.jpg http://localhost:8000/api/v1/people
```
Browsers allow the camera on `http://localhost` or HTTPS only.

## Put it on GitHub
```bash
git remote add origin https://github.com/seanmanutnithya/smart_facial_recognition.git
git push -u origin main:feature/layouts      # new branch, never overwrites your main
```
If the repo already has code, copy `client/lib`, `client/test`, `backend`,
`docker-compose.yml` into your clone instead and commit there.

## Not done yet
- Login/auth, enrolment photo capture, PostgreSQL + pgvector, liveness checking.
- Only the scan call uses the server; lists and edits use sample data until their endpoints exist.
