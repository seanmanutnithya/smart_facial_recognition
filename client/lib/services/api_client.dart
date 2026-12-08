import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter_dotenv/flutter_dotenv.dart';
import 'package:http/http.dart' as http;

/// Thrown when an API request fails or returns a non-success status code.
class ApiException implements Exception {
  final int? statusCode;
  final String message;

  const ApiException({
    this.statusCode,
    required this.message,
  });

  @override
  String toString() => 'ApiException(statusCode: $statusCode, message: $message)';
}

/// Shared HTTP client that targets either the backend service or the AI service.
class ApiClient {
  final String baseUrl;
  final Duration timeout;
  final http.Client _httpClient;
  String? _authToken;

  ApiClient({
    required this.baseUrl,
    http.Client? httpClient,
    String? authToken,
    this.timeout = const Duration(seconds: 15),
  })  : _httpClient = httpClient ?? http.Client(),
        _authToken = authToken;

  /// Creates an [ApiClient] configured for the main backend server using `.env`.
  factory ApiClient.forBackend({http.Client? httpClient}) {
    final url = dotenv.env['BACKEND_URL'] ?? 'http://localhost:8000';
    return ApiClient(baseUrl: _normalizeUrl(url), httpClient: httpClient);
  }

  /// Creates an [ApiClient] configured for the AI facial recognition service using `.env`.
  factory ApiClient.forAi({http.Client? httpClient}) {
    final url = dotenv.env['AI_URL'] ?? 'http://localhost:8001';
    return ApiClient(
      baseUrl: _normalizeUrl(url),
      httpClient: httpClient,
      timeout: const Duration(seconds: 30), // face recognition can be slower
    );
  }

  /// Updates the bearer token sent with authenticated requests.
  void setAuthToken(String? token) {
    _authToken = token;
  }

  static String _normalizeUrl(String url) {
    return url.endsWith('/') ? url.substring(0, url.length - 1) : url;
  }

  Map<String, String> _buildHeaders({bool isJson = true}) {
    final headers = <String, String>{};
    if (isJson) {
      headers['Content-Type'] = 'application/json';
    }
    headers['Accept'] = 'application/json';
    if (_authToken != null && _authToken!.isNotEmpty) {
      headers['Authorization'] = 'Bearer $_authToken';
    }
    return headers;
  }

  /// Runs [send], applies the timeout, and converts low-level errors into
  /// [ApiException]s with messages the UI can show.
  Future<Map<String, dynamic>> _execute(
    Future<http.Response> Function() send,
  ) async {
    try {
      final response = await send().timeout(timeout);
      return _handleResponse(response);
    } on SocketException {
      throw const ApiException(message: 'No network connection.');
    } on TimeoutException {
      throw const ApiException(message: 'The request timed out. Please try again.');
    } on http.ClientException {
      throw const ApiException(message: 'Unable to reach the server.');
    } on FileSystemException {
      throw const ApiException(message: 'Unable to read the selected file.');
    } on FormatException {
      throw const ApiException(message: 'Invalid response from server.');
    }
  }

  /// Sends a GET request to [path] and decodes the JSON response.
  Future<Map<String, dynamic>> get(
    String path, {
    Map<String, String>? queryParams,
  }) {
    final uri = Uri.parse('$baseUrl$path').replace(queryParameters: queryParams);
    return _execute(() => _httpClient.get(uri, headers: _buildHeaders()));
  }

  /// Sends a JSON POST request to [path] and decodes the response.
  Future<Map<String, dynamic>> postJson(
    String path,
    Map<String, dynamic> body,
  ) {
    final uri = Uri.parse('$baseUrl$path');
    return _execute(
      () => _httpClient.post(
        uri,
        headers: _buildHeaders(isJson: true),
        body: jsonEncode(body),
      ),
    );
  }

  /// Sends a multipart image upload to [path] (useful for facial recognition).
  Future<Map<String, dynamic>> postImage(
    String path, {
    required File imageFile,
    String fieldName = 'file',
    Map<String, String>? fields,
  }) {
    final uri = Uri.parse('$baseUrl$path');
    return _execute(() async {
      final request = http.MultipartRequest('POST', uri);
      request.headers.addAll(_buildHeaders(isJson: false));
      if (fields != null) {
        request.fields.addAll(fields);
      }
      request.files.add(
        await http.MultipartFile.fromPath(fieldName, imageFile.path),
      );

      // Use the injected client (not request.send()) so tests/mocks work.
      final streamedResponse = await _httpClient.send(request);
      return http.Response.fromStream(streamedResponse);
    });
  }

  /// Decodes the response body and throws [ApiException] on non-2xx status.
  /// A top-level JSON list is wrapped as `{'data': [...]}` so callers
  /// always receive a Map.
  Map<String, dynamic> _handleResponse(http.Response response) {
    final isSuccess = response.statusCode >= 200 && response.statusCode < 300;

    dynamic decoded;
    if (response.body.isNotEmpty) {
      try {
        decoded = jsonDecode(response.body);
      } on FormatException {
        // A non-JSON error page (e.g. HTML 502) should still report the status.
        if (isSuccess) rethrow;
        decoded = null;
      }
    }

    final Map<String, dynamic> body;
    if (decoded is Map<String, dynamic>) {
      body = decoded;
    } else if (decoded == null) {
      body = <String, dynamic>{};
    } else {
      body = <String, dynamic>{'data': decoded};
    }

    if (isSuccess) {
      return body;
    }

    final errorMessage = body['detail']?.toString() ??
        body['message']?.toString() ??
        'Request failed with status ${response.statusCode}.';
    throw ApiException(statusCode: response.statusCode, message: errorMessage);
  }
}