import 'dart:io';
import 'api_client.dart';

/// Handles communication with the AI facial recognition service.
class AiService {
  final ApiClient _client;

  AiService({required ApiClient client}) : _client = client;

  /// Sends a face image to the AI service for identification or verification.
  Future<Map<String,dynamic>> recognizeFace({
    required File imageFile,
    String fieldName = 'file',
    Map<String, String>? extraFields,
  }) {
    return _client.postImage(
      '/api/recognize',
      imageFile: imageFile,
      fieldName: fieldName,
      fields: extraFields,
    );
  }
}
/// Holds tunable settings for communicating with the AI facial recognition service.
//class AiConfig {
  //final String recognizePath;
 // final String imageFieldName;
 // final double confidenceThreshold;
 // final Duration timeout;

 // const AiConfig({
 //   this.recognizePath = '/api/recognize',
 //   this.imageFieldName = 'file',
 //   this.confidenceThreshold = 0.6,
//    this.timeout = const Duration(seconds: 15),
 // });
//}