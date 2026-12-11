import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/theme/app_theme.dart';
import '../core/utils/formatters.dart';
import '../core/utils/responsive.dart';
import '../features/attendance/scan_result.dart';
import '../features/attendance/attendance_provider.dart';
import '../widgets/app_card.dart';
import '../widgets/camera_view.dart';
import '../widgets/match_tag.dart';
import '../widgets/page_scaffold.dart';
import '../widgets/person_cell.dart';
import '../widgets/status_chip.dart';
import 'scan_result_screen.dart';

/// 5.1 Real-time face scan: live video + result states + matched person.
class ScanScreen extends ConsumerWidget {
  const ScanScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final session = ref.watch(sessionProvider).valueOrNull;
    final subtitle =
        session == null ? '' : '${session.subject} · ${session.group} · ${session.start} – ${session.end}';
    return PageScaffold(
      title: 'Scan attendance',
      subtitle: subtitle,
      child: isDesktop(context)
          ? Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              const Expanded(child: _VideoPanel()),
              const SizedBox(width: 24),
              const SizedBox(width: 380, child: SingleChildScrollView(child: _SidePanel())),
            ])
          : ListView(children: const [
              SizedBox(height: 340, child: _VideoPanel()),
              SizedBox(height: 16),
              _SidePanel(),
            ]),
    );
  }
}

class _VideoPanel extends ConsumerWidget {
  const _VideoPanel();

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final scan = ref.watch(scanControllerProvider);
    return ClipRRect(
      borderRadius: BorderRadius.circular(24),
      child: Stack(fit: StackFit.expand, children: [
        CameraView(
          paused: scan.busy,
          onFrame: (bytes) => ref.read(scanControllerProvider.notifier).submit(bytes),
        ),
        Positioned(
          top: 16,
          left: 16,
          right: 16,
          child: Row(children: [
            const StatusChip('● LIVE', ChipKind.red),
            const Spacer(),
            if (scan.busy) const StatusChip('Scanning…', ChipKind.grey),
          ]),
        ),
        if (scan.last != null)
          Positioned(
            top: 56,
            left: 16,
            right: 16,
            child: Center(child: MatchTag(result: scan.last!)),
          ),
        Positioned(
          left: 16,
          right: 16,
          bottom: 16,
          child: Wrap(spacing: 8, runSpacing: 8, children: [
            for (final o in ScanOutcome.values.where((o) => o != ScanOutcome.spoofSuspected && o != ScanOutcome.notInGroup))
              StatusChip(o.label, o.kind),
          ]),
        ),
      ]),
    );
  }
}

class _SidePanel extends ConsumerWidget {
  const _SidePanel();

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final scan = ref.watch(scanControllerProvider);
    final records = (ref.watch(recordsProvider).valueOrNull ?? const []).where((r) => !r.isUnknown).toList();
    final done = records.where((r) => r.status.isCheckedIn).length;
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      _MatchCard(result: scan.last),
      const SizedBox(height: 16),
      AppCard(
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Row(children: [
            const Expanded(child: Text('Checked in', style: TextStyle(fontWeight: FontWeight.w600))),
            StatusChip('$done / ${records.length}', ChipKind.indigo),
          ]),
          const SizedBox(height: 10),
          LinearProgressIndicator(
              value: records.isEmpty ? 0 : done / records.length,
              minHeight: 6,
              borderRadius: BorderRadius.circular(3)),
          const SizedBox(height: 8),
          if (scan.recent.isEmpty)
            const Padding(
              padding: EdgeInsets.symmetric(vertical: 12),
              child: Text('No scans yet', style: TextStyle(color: AppColors.muted)),
            ),
          for (final r in scan.recent)
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 8),
              child: Row(children: [
                Expanded(
                  child: PersonCell(
                    name: r.person?.name ?? 'Unknown',
                    code: r.person?.code ?? 'Face not recognised',
                    unknown: r.person == null,
                  ),
                ),
                StatusChip(r.outcome.label, r.outcome.kind),
              ]),
            ),
        ]),
      ),
    ]);
  }
}

class _MatchCard extends StatelessWidget {
  const _MatchCard({required this.result});
  final ScanResult? result;

  @override
  Widget build(BuildContext context) {
    final r = result;
    if (r == null) {
      return const AppCard(
        child: Padding(
          padding: EdgeInsets.symmetric(vertical: 24),
          child: Center(child: Text('Waiting for a face…', style: TextStyle(color: AppColors.muted))),
        ),
      );
    }
    final p = r.person;
    return AppCard(
      padding: const EdgeInsets.all(20),
      child: Column(children: [
        CircleAvatar(
          radius: 40,
          backgroundColor: AppColors.tile,
          child: Text(p?.name[0] ?? '?', style: const TextStyle(fontSize: 30, fontWeight: FontWeight.w700)),
        ),
        const SizedBox(height: 10),
        Text(p?.name ?? 'Unknown face', style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
        Text(p == null ? 'Not found in this group' : '${p.code} · ${p.group}',
            style: const TextStyle(color: AppColors.muted)),
        const SizedBox(height: 10),
        StatusChip(r.outcome.label, r.outcome.kind),
        const SizedBox(height: 6),
        Text(
          'Checked ${hms(r.at)}${r.confidence == null ? '' : ' · Match ${pct(r.confidence!)}'}',
          style: const TextStyle(fontSize: 12, color: AppColors.muted),
        ),
        if (p != null) ...[
          const SizedBox(height: 12),
          OutlinedButton(
            onPressed: () => Navigator.of(context)
                .push(MaterialPageRoute(builder: (_) => ScanResultScreen(result: r))),
            child: const Text('View details'),
          ),
        ],
      ]),
    );
  }
}
