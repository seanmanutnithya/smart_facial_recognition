import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../features/attendance/attendance_record.dart';
import '../features/people/person.dart';
import 'attendance_providers.dart';
import 'core_providers.dart';

class PeopleNotifier extends AsyncNotifier<List<Person>> {
  @override
  Future<List<Person>> build() => ref.read(peopleRepositoryProvider).all();

  Future<void> _reload() async =>
      state = await AsyncValue.guard(() => ref.read(peopleRepositoryProvider).all());

  Future<void> save(Person p) async {
    await ref.read(peopleRepositoryProvider).save(p);
    await _reload();
  }

  Future<void> delete(int id) async {
    await ref.read(peopleRepositoryProvider).delete(id);
    await _reload();
  }
}

final peopleProvider = AsyncNotifierProvider<PeopleNotifier, List<Person>>(PeopleNotifier.new);

final groupFilterProvider = StateProvider<String?>((_) => null);
final searchQueryProvider = StateProvider<String>((_) => '');

final groupsProvider = Provider<List<String>>((ref) {
  final people = ref.watch(peopleProvider).valueOrNull ?? const <Person>[];
  return (people.map((p) => p.group).toSet().toList())..sort();
});

/// Session records after the search box and group chip are applied (5.5).
final filteredRecordsProvider = Provider<AsyncValue<List<AttendanceRecord>>>((ref) {
  final group = ref.watch(groupFilterProvider);
  final q = ref.watch(searchQueryProvider).trim().toLowerCase();
  return ref.watch(recordsProvider).whenData((list) => list.where((r) {
        final p = r.person;
        if (p == null) return group == null && q.isEmpty; // unknown faces only in the unfiltered view
        final matchesGroup = group == null || p.group == group;
        final matchesQuery = q.isEmpty || p.name.toLowerCase().contains(q) || p.code.toLowerCase().contains(q);
        return matchesGroup && matchesQuery;
      }).toList());
});
