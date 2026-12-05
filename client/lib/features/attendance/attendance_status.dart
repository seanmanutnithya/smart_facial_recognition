enum AttendanceStatus {
  present,
  late,
  absent,
  excused,
  notYet; // no record yet

  String get label => switch (this) {
        AttendanceStatus.present => 'Present',
        AttendanceStatus.late => 'Late',
        AttendanceStatus.absent => 'Absent',
        AttendanceStatus.excused => 'Excused',
        AttendanceStatus.notYet => 'Not yet',
      };

  bool get isCheckedIn => this == AttendanceStatus.present || this == AttendanceStatus.late;
}
