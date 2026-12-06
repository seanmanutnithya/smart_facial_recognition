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
  final http.Client _httpClient;
  String? _authToken;

  ApiClient({
    required this.baseUrl,
    http.Client? httpClient,
    String? authToken,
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
    return ApiClient(baseUrl: _normalizeUrl(url), httpClient: httpClient);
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

  /// Sends a GET request to [path] and decodes the JSON response.
  Future<dynamic> get(
    String path, {
    Map<String, String>? queryParams,
  }) async {
    final uri = Uri.parse('$baseUrl$path').replace(queryParameters: queryParams);
    try {
      final response = await _httpClient.get(uri, headers: _buildHeaders());
      return _handleResponse(response);
    } on SocketException {
      throw const ApiException(message: 'No network connection.');
    }
  }

  /// Sends a JSON POST request to [path] and decodes the response.
  Future> postJson(
    String path,
    Map<String, dynamic> body,
  ) async {
    final uri = Uri.parse('$baseUrl$path');
    try {
      final response = await _httpClient.post(
        uri,
        headers: _buildHeaders(isJson: true),
        body: jsonEncode(body),
      );
      return _handleResponse(response);
    } on SocketException {
      throw const ApiException(message: 'No network connection.');
    }
  }

  /// Sends a multipart image upload to [path] (useful for facial recognition).
  Future> postImage(
    String path, {
    required File imageFile,
    String fieldName = 'file',
    Map<String, String>? fields,
  }) async {
    final uri = Uri.parse('$baseUrl$path');
    try {
      final request = http.MultipartRequest('POST', uri);
      request.headers.addAll(_buildHeaders(isJson: false));
      if (fields != null) {
        request.fields.addAll(fields);
      }
      request.files.add(
        await http.MultipartFile.fromPath(fieldName, imageFile.path),
      );

      final streamedResponse = await request.send();
      final response = await http.Response.fromStream(streamedResponse);
      return _handleResponse(response);
    } on SocketException {
      throw const ApiException(message: 'No network connection.');
    }
  }

  Map<String, dynamic> _handleResponse(http.Response response) {
    final decoded = response.body.isNotEmpty
        ? jsonDecode(response.body) as Map<String, dynamic>
        : <String, dynamic>{};

    if (response.statusCode >= 200 && response.statusCode < 300) {
      return decoded;
    }

    final errorMessage = decoded['detail']?.toString() ??
        decoded['message']?.toString() ??
        'Request failed with status ${response.statusCode}.';
    throw ApiException(statusCode: response.statusCode, message: errorMessage);
  }
}