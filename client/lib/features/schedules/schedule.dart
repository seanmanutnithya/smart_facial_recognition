class Schedule {
  const Schedule({
    required this.id,
    required this.group,
    required this.subject,
    required this.teacher,
    required this.time,
    required this.room,
  });

  final int id; // 0 = not saved yet
  final String group, subject, teacher, time, room;

  Schedule copyWith({int? id, String? group, String? subject, String? teacher, String? time, String? room}) =>
      Schedule(
        id: id ?? this.id,
        group: group ?? this.group,
        subject: subject ?? this.subject,
        teacher: teacher ?? this.teacher,
        time: time ?? this.time,
        room: room ?? this.room,
      );
}
