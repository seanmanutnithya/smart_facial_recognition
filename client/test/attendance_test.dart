import 'package:client/features/attendance/attendance_record.dart';
import 'package:client/features/attendance/attendance_status.dart';
import 'package:client/features/attendance/mock_attendance_repository.dart';
import 'package:client/features/attendance/scan_result.dart';
import 'package:client/features/people/people_repository.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('ScanOutcome.parse follows the API result names', () {
    expect(ScanOutcome.parse('already_checked_in'), ScanOutcome.alreadyCheckedIn);
    expect(ScanOutcome.parse('not_in_session_group'), ScanOutcome.notInGroup);
    expect(ScanOutcome.parse('something_new'), ScanOutcome.unknown);
  });

  test('closing a session marks everyone without a record Absent (auto)', () async {
    final repo = MockAttendanceRepository(MockPeopleRepository());
    final auto = await repo.closeSession(1);
    expect(auto, isNotEmpty);
    expect(auto.every((r) => r.status == AttendanceStatus.absent && r.method == AttendanceMethod.auto), isTrue);
  });

  test('manual status change is stored as manual', () async {
    final repo = MockAttendanceRepository(MockPeopleRepository());
    await repo.setStatus(1, 3, AttendanceStatus.late);
    final r = (await repo.records(1)).firstWhere((r) => r.person?.id == 3);
    expect(r.status, AttendanceStatus.late);
    expect(r.method, AttendanceMethod.manual);
  });
}
