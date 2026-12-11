import 'dart:typed_data';
import 'package:dio/dio.dart';
import 'mock_attendance_repository.dart';
import 'scan_result.dart';

/// Real face matching: sends the frame to POST /attendance/scan.
/// Lists and manual edits still use the sample data until the matching
/// server endpoints exist (extend this class one method at a time).
class ApiAttendanceRepository extends MockAttendanceRepository {
  ApiAttendanceRepository(super.people, this._dio);
  final Dio _dio;

  @override
  Future<ScanResult> scan(int sessionId, Uint8List frame) async {
    final form = FormData.fromMap({
      'session_id': sessionId,
      'image': MultipartFile.fromBytes(frame, filename: 'frame.jpg'),
    });
    final res = await _dio.post('/attendance/scan', data: form);
    final result = ScanResult.fromJson(res.data as Map<String, dynamic>);
    if (result.outcome == ScanOutcome.recognized) await applyRecognized(result);
    return result;
  }
}
