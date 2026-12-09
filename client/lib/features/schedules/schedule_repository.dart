import 'schedule.dart';

abstract class ScheduleRepository {
  Future<List<Schedule>> all();
  Future<Schedule> save(Schedule schedule);
  Future<void> delete(int id);
}

/// Every group gets the same three subjects (business rule from the spec).
class MockScheduleRepository implements ScheduleRepository {
  MockScheduleRepository() {
    const slots = [
      ('Mathematics', 'Mr. Chea', '08:00 – 09:30', 'Room 204'),
      ('Physics', 'Ms. Sreyleak', '10:00 – 11:30', 'Lab 2'),
      ('English', 'Ms. Dara', '13:00 – 14:30', 'Room 101'),
    ];
    for (final g in ['CS-Y3-A', 'CS-Y3-B']) {
      for (final s in slots) {
        _items.add(Schedule(id: _nextId++, group: g, subject: s.$1, teacher: s.$2, time: s.$3, room: s.$4));
      }
    }
  }

  final List<Schedule> _items = [];
  int _nextId = 1;

  @override
  Future<List<Schedule>> all() async => List.unmodifiable(_items);

  @override
  Future<Schedule> save(Schedule s) async {
    if (s.id == 0) {
      final created = s.copyWith(id: _nextId++);
      _items.add(created);
      return created;
    }
    final i = _items.indexWhere((e) => e.id == s.id);
    if (i >= 0) {
      _items[i] = s;
    } else {
      _items.add(s);
    }
    return s;
  }

  @override
  Future<void> delete(int id) async => _items.removeWhere((e) => e.id == id);
}
