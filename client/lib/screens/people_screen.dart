import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/utils/formatters.dart';
import '../features/attendance/attendance_provider.dart';
import '../features/people/people_provider.dart';
import '../widgets/app_table.dart';
import '../widgets/async_view.dart';
import '../widgets/page_scaffold.dart';
import '../widgets/person_cell.dart';
import '../widgets/status_chip.dart';
import 'status_dialog.dart';
import 'students_screen.dart';

/// 5.5 Filter people by group: Name/ID, Group, Time, Attendance, Action.
class PeopleScreen extends ConsumerWidget {
  const PeopleScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final groups = ref.watch(groupsProvider);
    final selected = ref.watch(groupFilterProvider);
    void pick(String? g) => ref.read(groupFilterProvider.notifier).state = g;

    return PageScaffold(
      title: 'People',
      subtitle: 'Search by name or ID, filter by class or department',
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Wrap(spacing: 12, runSpacing: 8, crossAxisAlignment: WrapCrossAlignment.center, children: [
          SizedBox(
            width: 320,
            child: TextField(
              onChanged: (v) => ref.read(searchQueryProvider.notifier).state = v,
              decoration: const InputDecoration(hintText: 'Search name or ID', prefixIcon: Icon(Icons.search)),
            ),
          ),
          ChoiceChip(label: const Text('All'), selected: selected == null, onSelected: (_) => pick(null)),
          for (final g in groups)
            ChoiceChip(label: Text(g), selected: selected == g, onSelected: (_) => pick(g)),
        ]),
        const SizedBox(height: 16),
        Expanded(
          child: AsyncView(
            value: ref.watch(filteredRecordsProvider),
            onRetry: () => ref.invalidate(recordsProvider),
            builder: (list) => list.isEmpty
                ? const Center(child: Text('No people found'))
                : SingleChildScrollView(
                    child: AppTable(
                      headers: const ['NAME / ID', 'GROUP', 'TIME', 'ATTENDANCE', 'ACTION'],
                      flex: const [3, 2, 2, 2, 2],
                      rows: [
                        for (final r in list)
                          r.isUnknown
                              ? [
                                  const PersonCell(name: 'Unknown', code: 'ID not found', unknown: true),
                                  const Text('—'),
                                  Text(hm(r.checkedInAt)),
                                  const StatusChip('Unknown', ChipKind.red),
                                  TextButton(
                                    onPressed: () => Navigator.of(context)
                                        .push(MaterialPageRoute(builder: (_) => const StudentsScreen())),
                                    child: const Text('Enroll'),
                                  ),
                                ]
                              : [
                                  PersonCell(name: r.person!.name, code: r.person!.code),
                                  Text(r.person!.group),
                                  Text(hm(r.checkedInAt)),
                                  StatusChip(r.status.label, r.status.kind),
                                  TextButton(
                                    onPressed: () async {
                                      final s = await showStatusDialog(context, record: r);
                                      if (s != null) {
                                        await ref.read(recordsProvider.notifier).setStatus(r.person!.id, s);
                                      }
                                    },
                                    child: const Text('Change'),
                                  ),
                                ],
                      ],
                    ),
                  ),
          ),
        ),
      ]),
    );
  }
}
