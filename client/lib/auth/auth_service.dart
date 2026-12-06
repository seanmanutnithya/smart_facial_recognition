import '../services/api_client.dart';
import '../services/backend_service.dart';
import '../validation/validators.dart';

/// Manages authentication state, login/logout flow, and session token wiring.
class AuthManager {
  final BackendService _backendService;
  final ApiClient _apiClient;
  final FormValidator _validator;

  String? _token;
  Map<String, dynamic>? _currentUser;

  AuthManager({
    required BackendService backendService,
    required ApiClient apiClient,
    FormValidator validator = const FormValidator(),
  })  : _backendService = backendService,
        _apiClient = apiClient,
        _validator = validator;

  /// Returns true if a session token is currently active.
  bool get isAuthenticated => _token != null && _token!.isNotEmpty;

  /// Returns the active authentication token, if any.
  String? get token => _token;

  /// Returns the cached profile payload of the signed-in user.
  Map<String, dynamic>? get currentUser => _currentUser;

  /// Validates credentials and signs in against the backend service.
  Future<void> login({
    required String identifier,
    required String password,
  }) async {
    final idError = _validator.requiredField(identifier, fieldName: 'Email or ID');
    if (idError != null) {
      throw ArgumentError(idError);
    }

    final passwordError = _validator.password(password);
    if (passwordError != null) {
      throw ArgumentError(passwordError);
    }

    final response = await _backendService.login(
      identifier: identifier.trim(),
      password: password,
    );

    final receivedToken = response['token']?.toString() ??
        response['access_token']?.toString();
    if (receivedToken == null || receivedToken.isEmpty) {
      throw const ApiException(message: 'Authentication token missing in response.');
    }

    _token = receivedToken;
    _apiClient.setAuthToken(_token);

    if (response['user'] is Map<String, dynamic>) {
      _currentUser = response['user'] as Map<String, dynamic>;
    }
  }

  /// Clears active session state and removes the bearer token from the API client.
  void logout() {
    _token = null;
    _currentUser = null;
    _apiClient.setAuthToken(null);
  }
}