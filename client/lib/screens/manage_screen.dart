import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/theme/app_theme.dart';
import '../core/utils/responsive.dart';
import '../features/people/people_provider.dart';
import '../features/schedules/schedule_provider.dart';
import '../widgets/app_card.dart';
import '../widgets/page_scaffold.dart';
import '../widgets/status_chip.dart';
import 'schedules_screen.dart';
import 'students_screen.dart';

/// 5.6 CRUD for data: Students and Schedules.
class ManageScreen extends ConsumerWidget {
  const ManageScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    void open(Widget page) => Navigator.of(context).push(MaterialPageRoute(builder: (_) => page));
    final students = _EntityCard(
      title: 'Students',
      fields: 'ID, Name, Group, Photos',
      count: ref.watch(peopleProvider).valueOrNull?.length ?? 0,
      onOpen: () => open(const StudentsScreen()),
    );
    final schedules = _EntityCard(
      title: 'Schedules',
      fields: 'Group, Subject, Teacher, Time, Room.\nEvery group has the same schedules.',
      count: ref.watch(scheduleProvider).valueOrNull?.length ?? 0,
      onOpen: () => open(const SchedulesScreen()),
    );
    return PageScaffold(
      title: 'Manage data',
      subtitle: 'Create, view, edit and delete records',
      child: isDesktop(context)
          ? Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Expanded(child: students),
              const SizedBox(width: 16),
              Expanded(child: schedules),
            ])
          : ListView(children: [students, const SizedBox(height: 16), schedules]),
    );
  }
}

class _EntityCard extends StatelessWidget {
  const _EntityCard({required this.title, required this.fields, required this.count, required this.onOpen});
  final String title, fields;
  final int count;
  final VoidCallback onOpen;

  @override
  Widget build(BuildContext context) => AppCard(
        padding: const EdgeInsets.all(20),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            Expanded(child: Text(title, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700))),
            StatusChip('$count', ChipKind.grey),
          ]),
          const SizedBox(height: 8),
          Text(fields, style: const TextStyle(color: AppColors.muted)),
          const SizedBox(height: 16),
          FilledButton(onPressed: onOpen, child: const Text('Open')),
        ]),
      );
}
