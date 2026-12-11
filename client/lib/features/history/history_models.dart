import 'package:flutter/material.dart' show DateTimeRange;

class HistoryFilter {
  const HistoryFilter({this.group, this.subject, this.range});
  final String? group, subject;
  final DateTimeRange? range;

  HistoryFilter withGroup(String? v) => HistoryFilter(group: v, subject: subject, range: range);
  HistoryFilter withSubject(String? v) => HistoryFilter(group: group, subject: v, range: range);
  HistoryFilter withRange(DateTimeRange? v) => HistoryFilter(group: group, subject: subject, range: v);
}

class SessionSummary {
  const SessionSummary({
    required this.subject,
    required this.group,
    required this.date,
    required this.present,
    required this.total,
  });
  final String subject, group;
  final DateTime date;
  final int present, total;

  double get rate => total == 0 ? 0 : present / total;
}
