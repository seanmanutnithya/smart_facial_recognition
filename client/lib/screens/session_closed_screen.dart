import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/theme/app_theme.dart';
import '../core/utils/formatters.dart';
import '../core/utils/responsive.dart';
import '../features/attendance/attendance_record.dart';
import '../features/attendance/attendance_provider.dart';
import '../widgets/app_card.dart';
import '../widgets/app_table.dart';
import '../widgets/page_scaffold.dart';
import '../widgets/person_cell.dart';
import '../widgets/status_chip.dart';
import 'status_dialog.dart';

/// 5.10 Auto-mark absent: who was marked Absent (Auto) when the session closed.
class SessionClosedScreen extends ConsumerStatefulWidget {
  const SessionClosedScreen({super.key, required this.autoMarked});
  final List<AttendanceRecord> autoMarked;

  @override
  ConsumerState<SessionClosedScreen> createState() => _SessionClosedScreenState();
}

class _SessionClosedScreenState extends ConsumerState<SessionClosedScreen> {
  late final List<AttendanceRecord> _pending = [...widget.autoMarked];
  final DateTime _closedAt = DateTime.now();

  Future<void> _correct(AttendanceRecord r) async {
    final s = await showStatusDialog(context, record: r);
    if (s == null) return;
    await ref.read(recordsProvider.notifier).setStatus(r.person!.id, s);
    setState(() => _pending.remove(r));
  }

  @override
  Widget build(BuildContext context) {
    final summary = AppCard(
      padding: const EdgeInsets.all(28),
      child: Column(children: [
        Text('${_pending.length}',
            style: const TextStyle(fontSize: 56, fontWeight: FontWeight.w700, color: Color(0xFF991B1B))),
        const Text('marked absent automatically', style: TextStyle(color: AppColors.muted)),
      ]),
    );
    final table = AppTable(
      headers: const ['PERSON', 'CLOSED', 'STATUS', 'RECORD', 'ACTION'],
      flex: const [3, 2, 2, 2, 2],
      rows: [
        for (final r in _pending)
          [
            PersonCell(name: r.person!.name, code: r.person!.code),
            Text(hm(_closedAt)),
            const StatusChip('Absent · Auto', ChipKind.red),
            const Text('No record'),
            TextButton(onPressed: () => _correct(r), child: const Text('Correct')),
          ],
      ],
    );
    final note = const Padding(
      padding: EdgeInsets.only(bottom: 12),
      child: Text('Everyone without a record became Absent (Auto) when the session closed.',
          style: TextStyle(color: AppColors.muted)),
    );
    return PageScaffold(
      title: 'Session closed',
      subtitle: 'Review and correct if someone was marked wrongly',
      actions: [FilledButton(onPressed: () => Navigator.pop(context), child: const Text('Done'))],
      child: SingleChildScrollView(
        child: isDesktop(context)
            ? Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                SizedBox(width: 300, child: summary),
                const SizedBox(width: 24),
                Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [note, table])),
              ])
            : Column(crossAxisAlignment: CrossAxisAlignment.start, children: [summary, const SizedBox(height: 16), note, table]),
      ),
    );
  }
}
