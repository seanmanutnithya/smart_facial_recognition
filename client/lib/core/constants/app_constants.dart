/// Build-time settings. Pass them with --dart-define (see README / Dockerfile).
class AppConstants {
  static const apiBaseUrl =
      String.fromEnvironment('API_BASE_URL', defaultValue: 'http://localhost:8000/api/v1');

  /// true  = run on built-in sample data (no server needed)
  /// false = send camera frames to the real server for face matching
  static const useMock = bool.fromEnvironment('USE_MOCK', defaultValue: true);

  static const scanIntervalMs = 800; // 1-2 frames per second
  static const maxImageSide = 640; // resize frames before upload
  static const duplicateScanSeconds = 3; // ignore the same person for 3 s
  static const desktopBreakpoint = 900.0;
}
