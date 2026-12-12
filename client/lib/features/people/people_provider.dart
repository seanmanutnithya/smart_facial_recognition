import 'dart:typed_data';
import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../core/constants/app_constants.dart';
import '../attendance/attendance_record.dart';
import 'person.dart';
import '../attendance/attendance_provider.dart';
import '../data_providers.dart';
import '../reports/report_provider.dart';

class PeopleNotifier extends AsyncNotifier<List<Person>> {
  @override
  Future<List<Person>> build() => ref.read(peopleRepositoryProvider).all();

  Future<void> _reload() async {
    state = await AsyncValue.guard(() => ref.read(peopleRepositoryProvider).all());
    // Today, People and Reports are built from the people list: refresh them too.
    ref.invalidate(recordsProvider);
    ref.invalidate(reportProvider);
  }

  Future<void> save(Person p) async {
    await ref.read(peopleRepositoryProvider).save(p);
    await _reload();
  }

  /// Register a new student with 3-5 face photos.
  /// Real mode: uploads to POST /people so the server can learn the face.
  Future<void> register(Person p, List<Uint8List> photos) async {
    if (!AppConstants.useMock) {
      final form = FormData.fromMap({
        'code': p.code,
        'name': p.name,
        'group': p.group,
        'images': [
          for (var i = 0; i < photos.length; i++)
            MultipartFile.fromBytes(photos[i], filename: 'face$i.jpg'),
        ],
      });
      await ref.read(dioProvider).post('/people', data: form);
    }
    await ref.read(peopleRepositoryProvider).save(p.copyWith(photos: photos.length));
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
