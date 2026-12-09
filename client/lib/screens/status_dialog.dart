import 'package:flutter/material.dart';
import '../core/theme/app_theme.dart';
import '../features/attendance/attendance_record.dart';
import '../features/attendance/attendance_status.dart';

/// 5.7 Toggle attendance status. Returns the chosen status or null.
Future<AttendanceStatus?> showStatusDialog(BuildContext context, {required AttendanceRecord record}) =>
    showDialog<AttendanceStatus>(context: context, builder: (_) => _StatusDialog(record: record));

class _StatusDialog extends StatefulWidget {
  const _StatusDialog({required this.record});
  final AttendanceRecord record;

  @override
  State<_StatusDialog> createState() => _StatusDialogState();
}

class _StatusDialogState extends State<_StatusDialog> {
  static const _options = [
    AttendanceStatus.present,
    AttendanceStatus.late,
    AttendanceStatus.absent,
    AttendanceStatus.excused,
  ];
  late AttendanceStatus _selected = widget.record.status == AttendanceStatus.notYet
      ? AttendanceStatus.present
      : widget.record.status;

  @override
  Widget build(BuildContext context) => AlertDialog(
        title: Text('Change status · ${widget.record.person?.name ?? ''}'),
        content: SizedBox(
          width: 400,
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            for (final s in _options)
              ListTile(
                title: Text(s.label),
                trailing: Icon(
                  s == _selected ? Icons.radio_button_checked : Icons.radio_button_off,
                  color: s == _selected ? AppColors.accent : AppColors.muted,
                ),
                onTap: () => setState(() => _selected = s),
              ),
            const SizedBox(height: 8),
            const Text('Saved with your name and the time.', style: TextStyle(color: AppColors.muted)),
          ]),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('Cancel')),
          FilledButton(onPressed: () => Navigator.pop(context, _selected), child: const Text('Save change')),
        ],
      );
}
