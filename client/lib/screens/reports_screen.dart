import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/utils/formatters.dart';
import '../features/reports/report_models.dart';
import '../features/reports/report_provider.dart';
import '../widgets/app_table.dart';
import '../widgets/async_view.dart';
import '../widgets/page_scaffold.dart';
import '../widgets/person_cell.dart';
import '../widgets/stat_card.dart';
import '../widgets/status_chip.dart';

/// 5.9 Track by semester and year: rate per person and group.
class ReportsScreen extends ConsumerWidget {
  const ReportsScreen({super.key});

  ChipKind _kind(double rate) =>
      rate >= 0.9 ? ChipKind.green : (rate >= 0.8 ? ChipKind.amber : ChipKind.red);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final period = ref.watch(reportPeriodProvider);
    return PageScaffold(
      title: 'Reports',
      subtitle: 'Attendance rate per person and group',
      child: AsyncView(
        value: ref.watch(reportProvider),
        onRetry: () => ref.invalidate(reportProvider),
        builder: (r) => SingleChildScrollView(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            SegmentedButton<ReportPeriod>(
              segments: const [
                ButtonSegment(value: ReportPeriod.semester, label: Text('Semester')),
                ButtonSegment(value: ReportPeriod.year, label: Text('Academic year')),
              ],
              selected: {period},
              onSelectionChanged: (s) => ref.read(reportPeriodProvider.notifier).state = s.first,
            ),
            const SizedBox(height: 16),
            Row(children: [
              Expanded(child: StatCard('Group average', pct(r.averageRate))),
              const SizedBox(width: 12),
              Expanded(child: StatCard('Present + late', '${r.attended}', color: const Color(0xFF166534))),
              const SizedBox(width: 12),
              Expanded(child: StatCard('Absent', '${r.absent}', color: const Color(0xFF991B1B))),
            ]),
            const SizedBox(height: 16),
            AppTable(
              headers: const ['PERSON', 'PRESENT', 'LATE', 'ABSENT', 'EXCUSED', 'RATE'],
              flex: const [3, 1, 1, 1, 1, 2],
              rows: [
                for (final p in r.people)
                  [
                    PersonCell(name: p.person.name, code: p.person.code),
                    Text('${p.present}'),
                    Text('${p.late}'),
                    Text('${p.absent}'),
                    Text('${p.excused}'),
                    p.total == 0 ? const StatusChip('New', ChipKind.grey) : StatusChip(pct(p.rate), _kind(p.rate)),
                  ],
              ],
            ),
          ]),
        ),
      ),
    );
  }
}
