import 'dart:typed_data';
import 'attendance_record.dart';
import 'attendance_status.dart';
import 'scan_result.dart';
import 'session_info.dart';

/// The only thing screens know about attendance data.
/// Swap the implementation (mock <-> API) without touching any screen.
abstract class AttendanceRepository {
  Future<SessionInfo> session(int sessionId);
  Future<List<AttendanceRecord>> records(int sessionId);
  Future<ScanResult> scan(int sessionId, Uint8List frame);
  Future<void> setStatus(int sessionId, int personId, AttendanceStatus status);

  /// Marks everybody without a record as Absent (auto) and returns them.
  Future<List<AttendanceRecord>> closeSession(int sessionId);
}
