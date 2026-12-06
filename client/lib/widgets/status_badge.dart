import 'package:flutter/material.dart';

/// Displays a compact status pill such as "Checked in", "Present", or "Late".
class StatusBadge extends StatelessWidget {
  final String label;
  final Color backgroundColor;
  final Color textColor;

  const StatusBadge({
    super.key,
    required this.label,
    required this.backgroundColor,
    required this.textColor,
  });

  /// Creates a badge styled from an attendance or recognition status string.
  factory StatusBadge.fromStatus(String status) {
    switch (status.toLowerCase()) {
      case 'checked in':
      case 'present':
      case 'face ✓':
        return StatusBadge(
          label: status,
          backgroundColor: const Color(0xFFE6F6EC),
          textColor: const Color(0xFF157347),
        );
      case 'already checked in':
      case 'late':
      case 'no photo':
        return StatusBadge(
          label: status,
          backgroundColor: const Color(0xFFFFF4D6),
          textColor: const Color(0xFF9A6700),
        );
      default:
        return StatusBadge(
          label: status,
          backgroundColor: const Color(0xFFFDECEC),
          textColor: const Color(0xFFB42318),
        );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: backgroundColor,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Text(
        label,
        style: TextStyle(
          color: textColor,
          fontSize: 12,
          fontWeight: FontWeight.w600,
        ),
      ),
    );
  }
}