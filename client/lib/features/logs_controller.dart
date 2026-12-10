import '../services/backend_service.dart';

/// Represents a single facial recognition or attendance log entry.
class RecognitionLog {
  final String id;
  final String identity;
  final double confidence;
  final String timestamp;
  final String status;

  const RecognitionLog({
    required this.id,
    required this.identity,
    required this.confidence,
    required this.timestamp,
    required this.status,
  });

  /// Creates a [RecognitionLog] instance from a JSON map returned by the backend.
  factory RecognitionLog.fromJson(Map<String, dynamic> json) {
    final rawConfidence = json['confidence'] ?? json['score'] ?? 0.0;
    return RecognitionLog(
      id: json['id']?.toString() ?? '',
      identity: json['user_id']?.toString() ??
          json['name']?.toString() ??
          json['identity']?.toString() ??
          'Unknown',
      confidence: double.tryParse(rawConfidence.toString()) ?? 0.0,
      timestamp: json['timestamp']?.toString() ??
          json['created_at']?.toString() ??
          '',
      status: json['status']?.toString() ?? 'recorded',
    );
  }
}

/// Manages fetching and filtering recognition logs from the backend service.
class LogsController {
  final BackendService _backendService;

  bool _isLoading = false;
  String? _errorMessage;
  List<RecognitionLog> _logs = [];

  LogsController({required BackendService backendService})
      : _backendService = backendService;

  /// Returns true while logs are being fetched.
  bool get isLoading => _isLoading;

  /// Returns the latest error message if fetching logs fails.
  String? get errorMessage => _errorMessage;

  /// Returns all fetched log entries.
  List<RecognitionLog> get logs => List.unmodifiable(_logs);

  /// Fetches log entries from the backend API.
  Future<void> fetchLogs({int limit = 50}) async {
    _errorMessage = null;
    _isLoading = true;

    try {
      final response = await _backendService.getLogs(limit: limit);
      final rawList = response['logs'] ?? response['data'] ?? const [];

      if (rawList is List) {
        _logs = rawList
            .whereType<Map<String, dynamic>>()
            .map(RecognitionLog.fromJson)
            .toList();
      } else {
        _logs = [];
      }
    } catch (e) {
      _errorMessage = e.toString();
    } finally {
      _isLoading = false;
    }
  }

  /// Filters loaded logs by matching [query] against user identity or status.
  List<RecognitionLog> filterLogs(String query) {
    final normalized = query.trim().toLowerCase();
    if (normalized.isEmpty) return logs;

    return _logs.where((item) {
      return item.identity.toLowerCase().contains(normalized) ||
          item.status.toLowerCase().contains(normalized) ||
          item.id.toLowerCase().contains(normalized);
    }).toList();
  }
}