import 'history_models.dart';

abstract class HistoryRepository {
  Future<List<SessionSummary>> sessions(HistoryFilter filter);
}

class MockHistoryRepository implements HistoryRepository {
  static const _subjects = ['Mathematics', 'Physics', 'English'];
  static const _groups = ['CS-Y3-A', 'CS-Y3-B'];

  @override
  Future<List<SessionSummary>> sessions(HistoryFilter f) async {
    final all = [
      for (var i = 0; i < 24; i++)
        SessionSummary(
          subject: _subjects[i % 3],
          group: _groups[(i ~/ 3) % 2],
          date: DateTime(2026, 11, 30).subtract(Duration(days: i)),
          total: (i ~/ 3) % 2 == 0 ? 30 : 28,
          present: ((i ~/ 3) % 2 == 0 ? 30 : 28) - ((i * 7) % 9),
        ),
    ];
    return all.where((s) {
      if (f.group != null && s.group != f.group) return false;
      if (f.subject != null && s.subject != f.subject) return false;
      final r = f.range;
      if (r != null && (s.date.isBefore(r.start) || s.date.isAfter(r.end))) return false;
      return true;
    }).toList();
  }
}
