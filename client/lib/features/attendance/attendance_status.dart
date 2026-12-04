enum AttendanceStatus {
  present,
  late,
  absent,
  excused,
  notYet; // no record yet

  String get label => switch (this) {
        present => 'Present',
        late => 'Late',
        absent => 'Absent',
        excused => 'Excused',
        notYet => 'Not yet',
      };

  bool get isCheckedIn => this == present || this == late;
}
