import 'package:flutter/material.dart';
import '../features/attendance/scan_result.dart';
import 'status_chip.dart';

/// Badge on the live video after a scan: who was matched and how sure the
/// system is. No ring is drawn around the face.
class MatchTag extends StatelessWidget {
  const MatchTag({super.key, required this.result});
  final ScanResult result;

  @override
  Widget build(BuildContext context) {
    final p = result.person;
    final conf = result.confidence;
    if (p == null) return StatusChip(result.outcome.label, result.outcome.kind);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(color: result.outcome.color, borderRadius: BorderRadius.circular(99)),
      child: Text(
        '${p.name} · ${p.code}${conf == null ? '' : ' · ${(conf * 100).round()}%'}',
        style: const TextStyle(fontWeight: FontWeight.w700, color: Colors.black87),
      ),
    );
  }
}
