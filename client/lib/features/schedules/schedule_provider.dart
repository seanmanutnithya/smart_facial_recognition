import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'schedule.dart';
import '../data_providers.dart';

class ScheduleNotifier extends AsyncNotifier<List<Schedule>> {
  @override
  Future<List<Schedule>> build() => ref.read(scheduleRepositoryProvider).all();

  Future<void> _reload() async => state = await AsyncValue.guard(
    () => ref.read(scheduleRepositoryProvider).all(),
  );

  /// Rule: every group has the same schedules, so a NEW schedule is created
  /// for each group. Editing/deleting changes only the selected row.
  Future<void> addForGroups(Schedule template, List<String> groups) async {
    final repo = ref.read(scheduleRepositoryProvider);
    for (final g in groups.isEmpty ? [template.group] : groups) {
      await repo.save(template.copyWith(id: 0, group: g));
    }
    await _reload();
  }

  Future<void> updateSchedule(Schedule s) async {
    await ref.read(scheduleRepositoryProvider).save(s);
    await _reload();
  }

  Future<void> delete(int id) async {
    await ref.read(scheduleRepositoryProvider).delete(id);
    await _reload();
  }
}

final scheduleProvider =
    AsyncNotifierProvider<ScheduleNotifier, List<Schedule>>(
      ScheduleNotifier.new,
    );
