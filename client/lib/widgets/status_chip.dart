import 'package:flutter/material.dart';

import '../features/attendance/attendance_status.dart';
import '../features/attendance/scan_result.dart';

enum ChipKind { green, amber, red, grey, indigo }

class StatusChip extends StatelessWidget {
  const StatusChip(this.label, this.kind, {super.key});
  final String label;
  final ChipKind kind;

  @override
  Widget build(BuildContext context) {
    final (bg, fg) = switch (kind) {
      ChipKind.green => (const Color(0xFFDCFCE7), const Color(0xFF166534)),
      ChipKind.amber => (const Color(0xFFFEF3C7), const Color(0xFF92400E)),
      ChipKind.red => (const Color(0xFFFEE2E2), const Color(0xFF991B1B)),
      ChipKind.indigo => (const Color(0xFFE0E7FF), const Color(0xFF3730A3)),
      ChipKind.grey => (const Color(0xFFF3F4F6), const Color(0xFF374151)),
    };
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(99),
      ),
      child: Text(
        label,
        style: TextStyle(color: fg, fontSize: 12, fontWeight: FontWeight.w600),
      ),
    );
  }
}

/// Present green, Late yellow, Absent red (spec 5.5 / 5.7).
extension AttendanceStatusUi on AttendanceStatus {
  ChipKind get kind => switch (this) {
    AttendanceStatus.present => ChipKind.green,
    AttendanceStatus.late => ChipKind.amber,
    AttendanceStatus.absent => ChipKind.red,
    AttendanceStatus.excused => ChipKind.indigo,
    AttendanceStatus.notYet => ChipKind.grey,
  };
}

/// Recognized green, Already checked in blue, Unknown red (spec 5.1).
extension ScanOutcomeUi on ScanOutcome {
  String get label => switch (this) {
    ScanOutcome.recognized => 'Recognized',
    ScanOutcome.alreadyCheckedIn => 'Already checked in',
    ScanOutcome.unknown => 'Unknown',
    ScanOutcome.notInGroup => 'Not in this class',
    ScanOutcome.noFace => 'No face detected',
    ScanOutcome.lowQuality => 'Hold still / more light',
    ScanOutcome.spoofSuspected => 'Spoof suspected',
  };

  ChipKind get kind => switch (this) {
    ScanOutcome.recognized => ChipKind.green,
    ScanOutcome.alreadyCheckedIn => ChipKind.indigo,
    ScanOutcome.unknown ||
    ScanOutcome.notInGroup ||
    ScanOutcome.spoofSuspected => ChipKind.red,
    ScanOutcome.noFace || ScanOutcome.lowQuality => ChipKind.amber,
  };

  Color get color => switch (kind) {
    ChipKind.green => const Color(0xFF4ADE80),
    ChipKind.indigo => const Color(0xFF818CF8),
    ChipKind.red => const Color(0xFFF87171),
    _ => const Color(0xFFFBBF24),
  };
}

/// Coloured dot + text, used in tables (like "● Completed").
class StatusDot extends StatelessWidget {
  const StatusDot(this.label, this.kind, {super.key});
  final String label;
  final ChipKind kind;

  @override
  Widget build(BuildContext context) {
    final color = switch (kind) {
      ChipKind.green => const Color(0xFF16A34A),
      ChipKind.amber => const Color(0xFFD97706),
      ChipKind.red => const Color(0xFFDC2626),
      ChipKind.indigo => const Color(0xFF4F46E5),
      ChipKind.grey => const Color(0xFF9CA3AF),
    };
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Container(
          width: 8,
          height: 8,
          decoration: BoxDecoration(color: color, shape: BoxShape.circle),
        ),
        const SizedBox(width: 6),
        Flexible(
          child: Text(
            label,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(fontWeight: FontWeight.w500),
          ),
        ),
      ],
    );
  }
}
