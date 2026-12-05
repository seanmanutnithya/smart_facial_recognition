import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/navigation_provider.dart';
import '../core/theme/app_theme.dart';
import '../core/utils/formatters.dart';
import '../core/utils/responsive.dart';
import '../features/attendance/attendance_provider.dart';
import '../features/attendance/attendance_record.dart';
import '../features/attendance/attendance_status.dart';
import '../features/history/history_provider.dart';
import '../widgets/app_card.dart';
import '../widgets/app_table.dart';
import '../widgets/async_view.dart';
import '../widgets/attendance_bars.dart';
import '../widgets/page_scaffold.dart';
import '../widgets/person_cell.dart';
import '../widgets/stat_card.dart';
import '../widgets/status_chip.dart';
import 'session_closed_screen.dart';
import 'status_dialog.dart';

enum _Tab { all, present, late, notArrived }

/// Today: greeting, summary card, 4 number cards, attendance chart and the
/// recent activities table (with Mark / Change and Close session).
class SessionScreen extends ConsumerStatefulWidget {
  const SessionScreen({super.key});

  @override
  ConsumerState<SessionScreen> createState() => _SessionScreenState();
}

class _SessionScreenState extends ConsumerState<SessionScreen> {
  _Tab _tab = _Tab.all;
  String _query = '';

  bool _inTab(AttendanceRecord r) => switch (_tab) {
        _Tab.all => true,
        _Tab.present => r.status == AttendanceStatus.present,
        _Tab.late => r.status == AttendanceStatus.late,
        _Tab.notArrived =>
          r.status == AttendanceStatus.notYet || r.status == AttendanceStatus.absent,
      };

  bool _matches(AttendanceRecord r) {
    final q = _query.trim().toLowerCase();
    final p = r.person!;
    return q.isEmpty || p.name.toLowerCase().contains(q) || p.code.toLowerCase().contains(q);
  }

  String _tabLabel(_Tab t) => switch (t) {
        _Tab.all => 'All',
        _Tab.present => 'Present',
        _Tab.late => 'Late',
        _Tab.notArrived => 'Not arrived',
      };

  String _method(AttendanceMethod m) => switch (m) {
        AttendanceMethod.face => 'Face',
        AttendanceMethod.manual => 'Manual',
        AttendanceMethod.auto => 'Auto',
      };

  String _greeting() {
    final h = DateTime.now().hour;
    return h < 12 ? 'Good morning' : (h < 18 ? 'Good afternoon' : 'Good evening');
  }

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
          FilledButton(
              onPressed: () => Navigator.pop(context, true), child: const Text('Close session')),
        ],
      ),
    );
    if (ok != true) return;
    final auto = await ref.read(recordsProvider.notifier).closeSession();
    if (!mounted) return;
    Navigator.of(context)
        .push(MaterialPageRoute(builder: (_) => SessionClosedScreen(autoMarked: auto)));
  }

  @override
  Widget build(BuildContext context) {
    final session = ref.watch(sessionProvider).valueOrNull;
    final sessionLabel = session == null ? '' : '${session.subject} · ${session.group}';
    final history = (ref.watch(historyProvider).valueOrNull ?? const []).take(8).toList().reversed.toList();

    return PageScaffold(
      title: '${_greeting()}, Teacher',
      subtitle: "Stay on top of today's attendance, scan faces and see who is here.",
      child: AsyncView(
        value: ref.watch(recordsProvider),
        onRetry: () => ref.invalidate(recordsProvider),
        builder: (all) {
          final people = all.where((r) => !r.isUnknown).toList();
          int count(AttendanceStatus s) => people.where((r) => r.status == s).length;
          final present = count(AttendanceStatus.present);
          final lateCount = count(AttendanceStatus.late);
          final notIn = count(AttendanceStatus.absent) + count(AttendanceStatus.notYet);
          final checkedIn = present + lateCount;
          final rows = people.where(_inTab).where(_matches).toList()
            ..sort((a, b) => (b.checkedInAt ?? DateTime(1970)).compareTo(a.checkedInAt ?? DateTime(1970)));

          final summary = _SummaryCard(
            label: sessionLabel,
            time: session == null ? '' : '${session.start} – ${session.end}',
            checkedIn: checkedIn,
            total: people.length,
            onScan: () => ref.read(shellIndexProvider.notifier).state = 2,
            onClose: _close,
          );
          final stats = Column(children: [
            Expanded(
              child: Row(children: [
                Expanded(
                    child: StatCard('Present', '$present',
                        highlight: true, icon: Icons.check_circle_outline, caption: 'This session')),
                const SizedBox(width: 12),
                Expanded(
                    child: StatCard('Late', '$lateCount',
                        icon: Icons.schedule, caption: 'This session')),
              ]),
            ),
            const SizedBox(height: 12),
            Expanded(
              child: Row(children: [
                Expanded(
                    child: StatCard('Absent / not yet', '$notIn',
                        icon: Icons.person_off_outlined, caption: 'This session')),
                const SizedBox(width: 12),
                Expanded(
                    child: StatCard('Total', '${people.length}',
                        icon: Icons.groups_outlined, caption: session?.group ?? '')),
              ]),
            ),
          ]);
          final chart = AppCard(
            padding: const EdgeInsets.all(20),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              const Text('Attendance', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
              const Text('Last sessions: present and absent',
                  style: TextStyle(fontSize: 12, color: AppColors.muted)),
              const SizedBox(height: 8),
              const Row(children: [
                _Legend(color: AppColors.orange, text: 'Absent'),
                SizedBox(width: 12),
                _Legend(color: AppColors.ink, text: 'Present'),
              ]),
              const SizedBox(height: 12),
              Expanded(child: AttendanceBars(sessions: history)),
            ]),
          );

          final top = isDesktop(context)
              ? SizedBox(
                  height: 290,
                  child: Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                    Expanded(flex: 3, child: summary),
                    const SizedBox(width: 16),
                    Expanded(flex: 4, child: stats),
                    const SizedBox(width: 16),
                    Expanded(flex: 4, child: chart),
                  ]),
                )
              : Column(children: [
                  SizedBox(height: 260, child: summary),
                  const SizedBox(height: 12),
                  SizedBox(height: 280, child: stats),
                  const SizedBox(height: 12),
                  SizedBox(height: 260, child: chart),
                ]);

          return SingleChildScrollView(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              top,
              const SizedBox(height: 24),
              Wrap(spacing: 12, runSpacing: 8, crossAxisAlignment: WrapCrossAlignment.center, children: [
                const Text('Recent activities', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
                SizedBox(
                  width: 220,
                  child: TextField(
                    onChanged: (v) => setState(() => _query = v),
                    decoration: const InputDecoration(
                        hintText: 'Search', prefixIcon: Icon(Icons.search), isDense: true),
                  ),
                ),
                for (final t in _Tab.values)
                  ChoiceChip(
                    label: Text(_tabLabel(t)),
                    selected: _tab == t,
                    showCheckmark: false,
                    onSelected: (_) => setState(() => _tab = t),
                  ),
              ]),
              const SizedBox(height: 12),
              if (rows.isEmpty)
                const Padding(
                  padding: EdgeInsets.all(24),
                  child: Center(child: Text('Nobody in this list', style: TextStyle(color: AppColors.muted))),
                )
              else
                AppTable(
                  headers: const ['PERSON', 'GROUP', 'STATUS', 'TIME', 'METHOD', 'ACTION'],
                  flex: const [3, 2, 2, 2, 2, 2],
                  rows: [
                    for (final r in rows)
                      [
                        PersonCell(name: r.person!.name, code: r.person!.code),
                        Text(r.person!.group),
                        StatusDot(r.status.label, r.status.kind),
                        Text(hm(r.checkedInAt)),
                        Text(_method(r.method)),
                        TextButton(
                          onPressed: () => _change(r),
                          child: Text(r.status == AttendanceStatus.notYet ? 'Mark' : 'Change'),
                        ),
                      ],
                  ],
                ),
            ]),
          );
        },
      ),
    );
  }
}

class _SummaryCard extends StatelessWidget {
  const _SummaryCard({
    required this.label,
    required this.time,
    required this.checkedIn,
    required this.total,
    required this.onScan,
    required this.onClose,
  });
  final String label, time;
  final int checkedIn, total;
  final VoidCallback onScan, onClose;

  @override
  Widget build(BuildContext context) {
    final rate = total == 0 ? 0.0 : checkedIn / total;
    return AppCard(
      padding: const EdgeInsets.all(20),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          const Expanded(child: Text('Checked in', style: TextStyle(color: AppColors.muted))),
          Flexible(
            child: Text(label,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(fontSize: 12, color: AppColors.muted)),
          ),
        ]),
        const SizedBox(height: 4),
        Text('$checkedIn / $total',
            style: const TextStyle(fontSize: 34, fontWeight: FontWeight.w700, letterSpacing: -0.5)),
        const SizedBox(height: 6),
        Row(children: [
          StatusChip(pct(rate), ChipKind.green),
          const SizedBox(width: 8),
          Text(time, style: const TextStyle(fontSize: 12, color: AppColors.muted)),
        ]),
        const SizedBox(height: 14),
        LinearProgressIndicator(
          value: rate,
          minHeight: 8,
          color: AppColors.orange,
          backgroundColor: AppColors.border,
          borderRadius: BorderRadius.circular(4),
        ),
        const Spacer(),
        Row(children: [
          Expanded(
            child: FilledButton.icon(
                onPressed: onScan, icon: const Icon(Icons.qr_code_scanner), label: const Text('Scan')),
          ),
          const SizedBox(width: 10),
          Expanded(child: OutlinedButton(onPressed: onClose, child: const Text('Close session'))),
        ]),
      ]),
    );
  }
}

class _Legend extends StatelessWidget {
  const _Legend({required this.color, required this.text});
  final Color color;
  final String text;

  @override
  Widget build(BuildContext context) => Row(mainAxisSize: MainAxisSize.min, children: [
        Container(width: 8, height: 8, decoration: BoxDecoration(color: color, shape: BoxShape.circle)),
        const SizedBox(width: 6),
        Text(text, style: const TextStyle(fontSize: 12)),
      ]);
}
