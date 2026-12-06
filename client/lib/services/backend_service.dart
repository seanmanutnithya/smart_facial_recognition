import "api_client.dart";

/// Handles communication with the main backend API server.
class BackendService {
  final ApiClient _client;

  BackendService({required ApiClient client}) : _client = client;

  /// Authenticates a user and returns the parsed backend response payload.
  Future> login({
    required String identifier,
    required String password,
  }) {
    return _client.postJson('/api/auth/login', {
      'identifier': identifier,
      'password': password,
    });
  }

  /// Fetches the currently authenticated user's profile.
  Future> getCurrentUser() {
    return _client.get('/api/users/me');
  }

  /// Fetches recognition or attendance logs from the backend.
  Future> getLogs({int limit = 50}) {
    return _client.get(
      '/api/logs',
      queryParams: {'limit': limit.toString()},
    );
  }
}