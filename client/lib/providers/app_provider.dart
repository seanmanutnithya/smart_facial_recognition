import 'dart:io';
import 'package:flutter/foundation.dart';
import '../auth/auth_service.dart';
import '../features/facial_recognition.dart';
import '../features/logs_controller.dart';
import '../services/ai_service.dart';
import '../services/api_client.dart';
import '../services/backend_service.dart';
import '../validation/validator.dart';

/// Coordinates shared services, controllers, and UI state across the application.
class AppProvider extends ChangeNotifier {
  final ApiClient backendClient;
  final ApiClient aiClient;
  final BackendService backendService;
  final AiService aiService;
  final AuthManager authManager;
  final FacialRecognitionController facialController;
  final LogsController logsController;
  final FormValidator validator;

  bool _isBusy = false;
  String? _errorMessage;

  AppProvider._({
    required this.backendClient,
    required this.aiClient,
    required this.backendService,
    required this.aiService,
    required this.authManager,
    required this.facialController,
    required this.logsController,
    required this.validator,
  });

  /// Creates an [AppProvider] wiring shared HTTP clients, services, and controllers.
  factory AppProvider.create({
    ApiClient? backendClient,
    ApiClient? aiClient,
    FormValidator validator = const FormValidator(),
    double confidenceThreshold = 0.6,
  }) {
    final resolvedBackendClient = backendClient ?? ApiClient.forBackend();
    final resolvedAiClient = aiClient ?? ApiClient.forAi();

    final backendService = BackendService(client: resolvedBackendClient);
    final aiService = AiService(client: resolvedAiClient);

    return AppProvider._(
      backendClient: resolvedBackendClient,
      aiClient: resolvedAiClient,
      backendService: backendService,
      aiService: aiService,
      authManager: AuthManager(
        backendService: backendService,
        apiClient: resolvedBackendClient,
        validator: validator,
      ),
      facialController: FacialRecognitionController(
        aiService: aiService,
        validator: validator,
        confidenceThreshold: confidenceThreshold,
      ),
      logsController: LogsController(
        backendService: backendService,
      ),
      validator: validator,
    );
  }

  /// Returns true when an asynchronous operation is running.
  bool get isBusy => _isBusy;

  /// Returns the latest error message, if any.
  String? get errorMessage => _errorMessage;

  /// Returns true if the user is authenticated.
  bool get isAuthenticated => authManager.isAuthenticated;

  /// Authenticates the user and updates listeners.
  Future<bool> login({
    required String identifier,
    required String password,
  }) async {
    _errorMessage = null;
    _isBusy = true;
    notifyListeners();

    try {
      await authManager.login(identifier: identifier, password: password);
      return true;
    } catch (e) {
      _errorMessage = e.toString();
      return false;
    } finally {
      _isBusy = false;
      notifyListeners();
    }
  }

  /// Logs out the current user and resets session state.
  void logout() {
    authManager.logout();
    _errorMessage = null;
    notifyListeners();
  }

  /// Validates and submits a face image to the AI service.
  Future<RecognitionResult?> recognizeFace(File? imageFile) async {
    _errorMessage = null;
    _isBusy = true;
    notifyListeners();

    try {
      final result = await facialController.recognize(imageFile);
      _errorMessage = facialController.errorMessage;
      return result;
    } finally {
      _isBusy = false;
      notifyListeners();
    }
  }

  /// Fetches recognition logs from the backend service.
  Future<void> loadLogs({int limit = 50}) async {
    _errorMessage = null;
    _isBusy = true;
    notifyListeners();

    try {
      await logsController.fetchLogs(limit: limit);
      _errorMessage = logsController.errorMessage;
    } finally {
      _isBusy = false;
      notifyListeners();
    }
  }
}