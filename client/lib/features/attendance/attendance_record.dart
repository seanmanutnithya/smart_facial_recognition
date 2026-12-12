import 'attendance_status.dart';
import '../people/person.dart';

enum AttendanceMethod { face, manual, auto }

class AttendanceRecord {
  const AttendanceRecord({
    this.person,
    required this.status,
    this.checkedInAt,
    this.method = AttendanceMethod.face,
    this.confidence,
  });

  /// A face the system saw but could not match to anyone.
  const AttendanceRecord.unknown(DateTime at)
      : person = null,
        status = AttendanceStatus.notYet,
        checkedInAt = at,
        method = AttendanceMethod.face,
        confidence = null;

  final Person? person;
  final AttendanceStatus status;
  final DateTime? checkedInAt;
  final AttendanceMethod method;
  final double? confidence;

  bool get isUnknown => person == null;

  AttendanceRecord withPerson(Person p) => AttendanceRecord(
      person: p, status: status, checkedInAt: checkedInAt, method: method, confidence: confidence);

  AttendanceRecord copyWith({
    AttendanceStatus? status,
    DateTime? checkedInAt,
    AttendanceMethod? method,
    double? confidence,
  }) =>
      AttendanceRecord(
        person: person,
        status: status ?? this.status,
        checkedInAt: checkedInAt ?? this.checkedInAt,
        method: method ?? this.method,
        confidence: confidence ?? this.confidence,
      );
}
