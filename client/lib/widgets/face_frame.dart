import 'package:flutter/material.dart';
import '../features/attendance/scan_result.dart';
import 'status_chip.dart';

/// Oval around the face. Its colour follows the last scan result and, when a
/// person was matched, a tag above it shows who it is (spec 5.1).
class FaceFrame extends StatelessWidget {
  const FaceFrame({super.key, this.result});
  final ScanResult? result;

  @override
  Widget build(BuildContext context) {
    final p = result?.person;
    final conf = result?.confidence;
    return Column(mainAxisSize: MainAxisSize.min, children: [
      if (p != null)
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
          decoration: BoxDecoration(
              color: result!.outcome.color, borderRadius: BorderRadius.circular(99)),
          child: Text(
            '${p.name} · ${p.code}${conf == null ? '' : ' · ${(conf * 100).round()}%'}',
            style: const TextStyle(fontWeight: FontWeight.w700, color: Colors.black87),
          ),
        ),
      const SizedBox(height: 8),
      Container(
        width: 200,
        height: 250,
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(125),
          border: Border.all(color: result?.outcome.color ?? Colors.white54, width: 3),
        ),
      ),
    ]);
  }
}
