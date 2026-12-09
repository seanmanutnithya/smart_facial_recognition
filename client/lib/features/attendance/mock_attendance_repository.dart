import 'dart:typed_data';
import '../people/people_repository.dart';
import 'attendance_record.dart';
import 'attendance_repository.dart';
import 'attendance_status.dart';
import 'scan_result.dart';
import 'session_info.dart';

class MockAttendanceRepository implements AttendanceRepository {
  MockAttendanceRepository(this._people);

  final PeopleRepository _people;
  final _session = const SessionInfo(
      id: 1, subject: 'Mathematics', group: 'CS-Y3-A', start: '08:00', end: '09:30');
  final Map<int, AttendanceRecord> _records = {};
  final List<AttendanceRecord> _unknown = [];
  bool _loaded = false;
  int _scans = 0;

  Future<void> _ensureLoaded() async {
    if (_loaded) return;
    _loaded = true;
    final group = (await _people.all()).where((p) => p.group == _session.group).toList();
    final now = DateTime.now();
    for (var i = 0; i < group.length; i++) {
      final p = group[i];
      _records[p.id] = switch (i) {
        0 => AttendanceRecord(
            person: p, status: AttendanceStatus.present, checkedInAt: now.subtract(const Duration(minutes: 12)), confidence: 0.98),
        1 => AttendanceRecord(
            person: p, status: AttendanceStatus.late, checkedInAt: now.subtract(const Duration(minutes: 4)), confidence: 0.91),
        _ => AttendanceRecord(person: p, status: AttendanceStatus.notYet),
      };
    }
    _unknown.add(AttendanceRecord.unknown(now.subtract(const Duration(minutes: 3))));
  }

  @override
  Future<SessionInfo> session(int sessionId) async => _session;

  @override
  Future<List<AttendanceRecord>> records(int sessionId) async {
    await _ensureLoaded();
    return [..._records.values, ..._unknown];
  }

  /// Demo behaviour: every 5th scan is an unknown face, otherwise the next
  /// person who has not arrived is recognised.
  @override
  Future<ScanResult> scan(int sessionId, Uint8List frame) async {
    await _ensureLoaded();
    await Future<void>.delayed(const Duration(milliseconds: 400));
    _scans++;
    if (_scans % 5 == 0) {
      _unknown.add(AttendanceRecord.unknown(DateTime.now()));
      return ScanResult(outcome: ScanOutcome.unknown);
    }
    final pending = _records.values.where((r) => r.status == AttendanceStatus.notYet).toList();
    if (pending.isEmpty) {
      return ScanResult(outcome: ScanOutcome.alreadyCheckedIn, person: _records.values.first.person);
    }
    final r = pending.first;
    _records[r.person!.id] = r.copyWith(
        status: AttendanceStatus.present, checkedInAt: DateTime.now(), confidence: 0.93);
    return ScanResult(outcome: ScanOutcome.recognized, person: r.person, confidence: 0.93);
  }

  /// Used by the API repository after the server recognised someone.
  Future<void> applyRecognized(ScanResult r) async {
    await _ensureLoaded();
    for (final e in _records.entries) {
      if (e.value.person?.code == r.person?.code && !e.value.status.isCheckedIn) {
        _records[e.key] = e.value.copyWith(
            status: AttendanceStatus.present, checkedInAt: r.at, confidence: r.confidence);
      }
    }
  }

  @override
  Future<void> setStatus(int sessionId, int personId, AttendanceStatus status) async {
    await _ensureLoaded();
    final r = _records[personId];
    if (r == null) return;
    _records[personId] = r.copyWith(
      status: status,
      method: AttendanceMethod.manual,
      checkedInAt: status.isCheckedIn ? (r.checkedInAt ?? DateTime.now()) : null,
    );
  }

  @override
  Future<List<AttendanceRecord>> closeSession(int sessionId) async {
    await _ensureLoaded();
    final auto = <AttendanceRecord>[];
    for (final e in _records.entries.toList()) {
      if (e.value.status == AttendanceStatus.notYet) {
        final updated = e.value.copyWith(status: AttendanceStatus.absent, method: AttendanceMethod.auto);
        _records[e.key] = updated;
        auto.add(updated);
      }
    }
    return auto;
  }
}
