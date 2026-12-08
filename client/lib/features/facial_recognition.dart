import 'dart:io';
import '../services/ai_service.dart';
import '../services/api_client.dart';
import '../validation/validator.dart';

/// Represents a parsed facial recognition response from the AI service.
class RecognitionResult {
  final bool isMatched;
  final String? identity;
  final double confidence;
  final String? rawMessage;

  const RecognitionResult({
    required this.isMatched,
    this.identity,
    required this.confidence,
    this.rawMessage,
  });

  /// Builds a [RecognitionResult] from a JSON map and applies a confidence threshold.
  factory RecognitionResult.fromJson(
    Map<String, dynamic> json, {
    required double threshold,
  }) {
    final scoreValue = json['confidence'] ?? json['score'] ?? 0.0;
    final confidence = double.tryParse(scoreValue.toString()) ?? 0.0;
    final apiMatched = json['matched'] == true || json['is_match'] == true;
    final matched = apiMatched && confidence >= threshold;

    return RecognitionResult(
      isMatched: matched,
      identity: json['user_id']?.toString() ??
          json['name']?.toString() ??
          json['label']?.toString(),
      confidence: confidence,
      rawMessage: json['message']?.toString(),
    );
  }
}

/// Coordinates image validation and AI facial recognition requests.
class FacialRecognitionController {
  final AiService _aiService;
  final FormValidator _validator;
  final double confidenceThreshold;

  bool _isLoading = false;
  String? _errorMessage;
  RecognitionResult? _lastResult;

  FacialRecognitionController({
    required AiService aiService,
    FormValidator validator = const FormValidator(),
    this.confidenceThreshold = 0.6,
  })  : _aiService = aiService,
        _validator = validator;

  /// Returns true while a recognition request is in progress.
  bool get isLoading => _isLoading;

  /// Returns the latest validation or service error message, if any.
  String? get errorMessage => _errorMessage;

  /// Returns the most recent [RecognitionResult], if any.
  RecognitionResult? get lastResult => _lastResult;

  /// Validates [imageFile] and submits it to the AI recognition service.
  Future<RecognitionResult?> recognize(File? imageFile) async {
    _errorMessage = null;

    final fileError = _validator.imageFile(imageFile);
    if (fileError != null) {
      _errorMessage = fileError;
      return null;
    }

    _isLoading = true;
    try {
      final response = await _aiService.recognizeFace(imageFile: imageFile!);
      final parsed = RecognitionResult.fromJson(
        response,
        threshold: confidenceThreshold,
      );
      _lastResult = parsed;
      return parsed;
    } catch (e) {
      _errorMessage = e is ApiException? e.message : e.toString();
      return null;
    } finally {
      _isLoading = false;
    }
  }

  /// Clears stored error and result state.
  void reset() {
    _errorMessage = null;
    _lastResult = null;
  }
}