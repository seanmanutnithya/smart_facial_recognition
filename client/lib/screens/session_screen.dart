import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/theme/app_theme.dart';
import '../core/utils/formatters.dart';
import '../features/attendance/attendance_record.dart';
import '../features/attendance/attendance_status.dart';
import '../features/attendance/attendance_provider.dart';
import '../widgets/app_table.dart';
import '../widgets/async_view.dart';
import '../widgets/page_scaffold.dart';
import '../widgets/person_cell.dart';
import '../widgets/stat_card.dart';
import '../widgets/status_chip.dart';
import 'session_closed_screen.dart';
import 'status_dialog.dart';

enum _Tab { present, late, notArrived }

/// 5.4 Live attendance tracking (+ entry points to 5.7 and 5.10).
class SessionScreen extends ConsumerStatefulWidget {
  const SessionScreen({super.key});

  @override
  ConsumerState<SessionScreen> createState() => _SessionScreenState();
}

class _SessionScreenState extends ConsumerState<SessionScreen> {
  _Tab _tab = _Tab.notArrived;

  bool _inTab(AttendanceRecord r) => switch (_tab) {
        _Tab.present => r.status == AttendanceStatus.present,
        _Tab.late => r.status == AttendanceStatus.late,
        _Tab.notArrived => r.status == AttendanceStatus.notYet || r.status == AttendanceStatus.absent,
      };

  Future<void> _change(AttendanceRecord r) async {
    final s = await showStatusDialog(context, record: r);
    if (s != null) await ref.read(recordsProvider.notifier).setStatus(r.person!.id, s);
  }

  Future<void> _close() async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (_) => AlertDialog(
        title: const Text('Close this session?'),
        content: const Text('Everyone without a record will be marked Absent automatically.'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('Cancel')),
          FilledButton(onPressed: () => Navigator.pop(context, true), child: const Text('Close session')),
        ],
      ),
    );
    if (ok != true) return;
    final auto = await ref.read(recordsProvider.notifier).closeSession();
    if (!mounted) return;
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => SessionClosedScreen(autoMarked: auto)));
  }

  @override
  Widget build(BuildContext context) {
    final session = ref.watch(sessionProvider).valueOrNull;
    return PageScaffold(
      title: 'Live attendance',
      subtitle: session == null ? '' : '${session.subject} · ${session.group} · ${session.start} – ${session.end}',
      actions: [FilledButton(onPressed: _close, child: const Text('Close session'))],
      child: AsyncView(
        value: ref.watch(recordsProvider),
        onRetry: () => ref.invalidate(recordsProvider),
        builder: (all) {
          final people = all.where((r) => !r.isUnknown).toList();
          int count(AttendanceStatus s) => people.where((r) => r.status == s).length;
          final rows = people.where(_inTab).toList();
          return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(children: [
              Expanded(child: StatCard('Total', '${people.length}')),
              const SizedBox(width: 12),
              Expanded(child: StatCard('Present', '${count(AttendanceStatus.present)}', color: const Color(0xFF166534))),
              const SizedBox(width: 12),
              Expanded(child: StatCard('Late', '${count(AttendanceStatus.late)}', color: const Color(0xFF92400E))),
              const SizedBox(width: 12),
              Expanded(
                child: StatCard('Absent / not yet',
                    '${count(AttendanceStatus.absent) + count(AttendanceStatus.notYet)}',
                    color: const Color(0xFF991B1B)),
              ),
            ]),
            const SizedBox(height: 16),
            SegmentedButton<_Tab>(
              segments: const [
                ButtonSegment(value: _Tab.present, label: Text('Present')),
                ButtonSegment(value: _Tab.late, label: Text('Late')),
                ButtonSegment(value: _Tab.notArrived, label: Text('Not arrived')),
              ],
              selected: {_tab},
              onSelectionChanged: (s) => setState(() => _tab = s.first),
            ),
            const SizedBox(height: 16),
            Expanded(
              child: rows.isEmpty
                  ? const Center(child: Text('Nobody in this list', style: TextStyle(color: AppColors.muted)))
                  : SingleChildScrollView(
                      child: AppTable(
                        headers: const ['PERSON', 'GROUP', 'STATUS', 'CHECK-IN', 'ACTION'],
                        flex: const [3, 2, 2, 2, 2],
                        rows: [
                          for (final r in rows)
                            [
                              PersonCell(name: r.person!.name, code: r.person!.code),
                              Text(r.person!.group),
                              StatusChip(r.status.label, r.status.kind),
                              Text(hm(r.checkedInAt)),
                              TextButton(
                                onPressed: () => _change(r),
                                child: Text(r.status == AttendanceStatus.notYet ? 'Mark' : 'Change'),
                              ),
                            ],
                        ],
                      ),
                    ),
            ),
          ]);
        },
      ),
    );
  }
}
