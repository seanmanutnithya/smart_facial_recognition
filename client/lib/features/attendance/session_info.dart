class SessionInfo {
  const SessionInfo({
    required this.id,
    required this.subject,
    required this.group,
    required this.start,
    required this.end,
  });
  final int id;
  final String subject, group, start, end;
}
