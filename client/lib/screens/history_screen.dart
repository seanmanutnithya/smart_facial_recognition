import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/utils/formatters.dart';
import '../features/history/history_models.dart';
import '../features/history/history_provider.dart';
import '../features/people/people_provider.dart';
import '../features/schedules/schedule_provider.dart';
import '../widgets/app_card.dart';
import '../widgets/app_table.dart';
import '../widgets/async_view.dart';
import '../widgets/page_scaffold.dart';
import '../widgets/status_chip.dart';

/// 5.8 Filter attendance by schedule: group, subject, date range.
class HistoryScreen extends ConsumerWidget {
  const HistoryScreen({super.key});

  ChipKind _kind(double rate) =>
      rate >= 0.85 ? ChipKind.green : (rate >= 0.75 ? ChipKind.amber : ChipKind.red);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final filter = ref.watch(historyFilterProvider);
    final notifier = ref.read(historyFilterProvider.notifier);
    final groups = ref.watch(groupsProvider);
    final subjects = (ref.watch(scheduleProvider).valueOrNull ?? const []).map((s) => s.subject).toSet().toList()..sort();
    final range = filter.range;

    return PageScaffold(
      title: 'Attendance history',
      subtitle: 'Group → subject → date range',
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        AppCard(
          child: Wrap(spacing: 12, runSpacing: 12, crossAxisAlignment: WrapCrossAlignment.center, children: [
            SizedBox(
                  width: 200,
                  child: DropdownButtonFormField<String>(
                    key: ValueKey('g${filter.group}'),
                    initialValue: filter.group ?? '',
                    isExpanded: true,
                    borderRadius: BorderRadius.circular(16),
                    decoration: const InputDecoration(labelText: 'Group'),
                    items: [
                      const DropdownMenuItem(value: '', child: Text('All groups')),
                      for (final g in groups) DropdownMenuItem(value: g, child: Text(g)),
                    ],
                    onChanged: (v) =>
                        notifier.state = filter.withGroup(v == null || v.isEmpty ? null : v),
                  ),
                ),
            SizedBox(
                  width: 200,
                  child: DropdownButtonFormField<String>(
                    key: ValueKey('s${filter.subject}'),
                    initialValue: filter.subject ?? '',
                    isExpanded: true,
                    borderRadius: BorderRadius.circular(16),
                    decoration: const InputDecoration(labelText: 'Subject'),
                    items: [
                      const DropdownMenuItem(value: '', child: Text('All subjects')),
                      for (final s in subjects) DropdownMenuItem(value: s, child: Text(s)),
                    ],
                    onChanged: (v) =>
                        notifier.state = filter.withSubject(v == null || v.isEmpty ? null : v),
                  ),
                ),
            OutlinedButton.icon(
              icon: const Icon(Icons.date_range),
              label: Text(range == null ? 'Any date' : '${dm(range.start)} – ${dm(range.end)}'),
              onPressed: () async {
                final r = await showDateRangePicker(
                  context: context,
                  firstDate: DateTime(2026),
                  lastDate: DateTime(2027),
                  initialDateRange: range,
                );
                if (r != null) notifier.state = filter.withRange(r);
              },
            ),
            TextButton(onPressed: () => notifier.state = const HistoryFilter(), child: const Text('Clear filters')),
          ]),
        ),
        const SizedBox(height: 16),
        Expanded(
          child: AsyncView(
            value: ref.watch(historyProvider),
            onRetry: () => ref.invalidate(historyProvider),
            builder: (list) => list.isEmpty
                ? const Center(child: Text('No sessions match these filters'))
                : SingleChildScrollView(
                    child: AppTable(
                      headers: const ['SESSION', 'GROUP', 'PRESENT', 'RATE', 'STATUS'],
                      flex: const [3, 2, 2, 3, 2],
                      rows: [
                        for (final s in list)
                          [
                            Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                              Text(s.subject, style: const TextStyle(fontWeight: FontWeight.w600)),
                              Text(dm(s.date), style: const TextStyle(fontSize: 12)),
                            ]),
                            Text(s.group),
                            Text('${s.present} / ${s.total}'),
                            SizedBox(
                              width: 160,
                              child: LinearProgressIndicator(
                                  value: s.rate, minHeight: 6, borderRadius: BorderRadius.circular(3)),
                            ),
                            StatusChip(pct(s.rate), _kind(s.rate)),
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
