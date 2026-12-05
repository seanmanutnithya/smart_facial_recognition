import 'package:flutter/material.dart';
import '../core/theme/app_theme.dart';
import '../core/utils/formatters.dart';
import '../core/utils/responsive.dart';
import '../features/attendance/scan_result.dart';
import '../widgets/app_card.dart';
import '../widgets/info_row.dart';
import '../widgets/page_scaffold.dart';
import '../widgets/status_chip.dart';

/// 5.2 Scan result info: ID, name, class, check-in time and status.
class ScanResultScreen extends StatelessWidget {
  const ScanResultScreen({super.key, required this.result});
  final ScanResult result;

  @override
  Widget build(BuildContext context) {
    final p = result.person!;
    final profile = AppCard(
      padding: const EdgeInsets.all(28),
      child: Column(children: [
        CircleAvatar(
          radius: 56,
          backgroundColor: AppColors.tile,
          child: Text(p.name[0], style: const TextStyle(fontSize: 40, fontWeight: FontWeight.w700)),
        ),
        const SizedBox(height: 16),
        Text(p.name, textAlign: TextAlign.center, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w700)),
        const SizedBox(height: 10),
        StatusChip(result.outcome.label, result.outcome.kind),
      ]),
    );
    final info = AppCard(
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 8),
      child: Column(children: [
        InfoRow('ID', p.code),
        InfoRow('Name', p.name),
        InfoRow('Class / Department', p.group),
        InfoRow('Check-in time', hms(result.at)),
        InfoRow('Status', result.outcome.label),
      ]),
    );
    return PageScaffold(
      title: 'Scan result',
      subtitle: 'Essential information',
      actions: [FilledButton(onPressed: () => Navigator.pop(context), child: const Text('Scan next'))],
      child: SingleChildScrollView(
        child: isDesktop(context)
            ? Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                SizedBox(width: 320, child: profile),
                const SizedBox(width: 24),
                Expanded(child: info),
              ])
            : Column(children: [profile, const SizedBox(height: 16), info]),
      ),
    );
  }
}
