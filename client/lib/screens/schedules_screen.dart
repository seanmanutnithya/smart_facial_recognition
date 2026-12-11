import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../features/schedules/schedule.dart';
import '../features/people/people_provider.dart';
import '../features/schedules/schedule_provider.dart';
import '../widgets/app_table.dart';
import '../widgets/async_view.dart';
import '../widgets/fields_dialog.dart';
import '../widgets/page_scaffold.dart';

/// 5.6 Schedules CRUD: Group, Subject, Teacher, Time, Room.
/// Every group has the same schedules: adding creates one row per group.
class SchedulesScreen extends ConsumerWidget {
  const SchedulesScreen({super.key});

  Future<void> _edit(BuildContext context, WidgetRef ref, [Schedule? s]) async {
    final v = await showFieldsDialog(
      context,
      title: s == null ? 'Add schedule (all groups)' : 'Edit schedule',
      fields: const [
        FieldSpec('group', 'Group'),
        FieldSpec('subject', 'Subject'),
        FieldSpec('teacher', 'Teacher'),
        FieldSpec('time', 'Time (e.g. 08:00 – 09:30)'),
        FieldSpec('room', 'Room'),
      ],
      initial: s == null
          ? const {}
          : {
              'group': s.group,
              'subject': s.subject,
              'teacher': s.teacher,
              'time': s.time,
              'room': s.room,
            },
    );
    if (v == null) return;
    final item = Schedule(
      id: s?.id ?? 0,
      group: v['group']!,
      subject: v['subject']!,
      teacher: v['teacher']!,
      time: v['time']!,
      room: v['room']!,
    );
    final notifier = ref.read(scheduleProvider.notifier);
    s == null
        ? await notifier.addForGroups(item, ref.read(groupsProvider))
        : await notifier.updateSchedule(item);
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) => PageScaffold(
    title: 'Schedules',
    subtitle: 'Group, Subject, Teacher, Time, Room · every group has the same schedules',
    actions: [
      FilledButton(
        onPressed: () => _edit(context, ref),
        child: const Text('+ Add schedule'),
      ),
    ],
    child: AsyncView(
      value: ref.watch(scheduleProvider),
      onRetry: () => ref.invalidate(scheduleProvider),
      builder: (list) => SingleChildScrollView(
        child: AppTable(
          headers: const [
            'GROUP',
            'SUBJECT',
            'TEACHER',
            'TIME',
            'ROOM',
            'ACTIONS',
          ],
          flex: const [2, 2, 2, 2, 2, 3],
          rows: [
            for (final s in list)
              [
                Text(s.group),
                Text(
                  s.subject,
                  style: const TextStyle(fontWeight: FontWeight.w600),
                ),
                Text(s.teacher),
                Text(s.time),
                Text(s.room),
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    TextButton(
                      onPressed: () => _edit(context, ref, s),
                      child: const Text('Edit'),
                    ),
                    TextButton(
                      onPressed: () =>
                          ref.read(scheduleProvider.notifier).delete(s.id),
                      child: const Text('Delete'),
                    ),
                  ],
                ),
              ],
          ],
        ),
      ),
    ),
  );
}
