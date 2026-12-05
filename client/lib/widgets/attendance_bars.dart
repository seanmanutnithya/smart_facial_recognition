import 'package:flutter/material.dart';
import '../core/theme/app_theme.dart';
import '../core/utils/formatters.dart';
import '../features/history/history_models.dart';

/// Stacked bars per session: black = present, hatched orange = absent.
class AttendanceBars extends StatelessWidget {
  const AttendanceBars({super.key, required this.sessions});
  final List<SessionSummary> sessions; // oldest first

  @override
  Widget build(BuildContext context) {
    if (sessions.isEmpty) {
      return const Center(child: Text('No sessions yet', style: TextStyle(color: AppColors.muted)));
    }
    final maxTotal = sessions.map((s) => s.total).reduce((a, b) => a > b ? a : b);
    return LayoutBuilder(builder: (context, c) {
      final area = c.maxHeight - 22; // leave room for the date labels
      return Row(crossAxisAlignment: CrossAxisAlignment.end, children: [
        for (final s in sessions)
          Expanded(
            child: Column(mainAxisAlignment: MainAxisAlignment.end, children: [
              ClipRRect(
                borderRadius: const BorderRadius.vertical(top: Radius.circular(6)),
                child: SizedBox(
                  width: 22,
                  height: area * (s.total - s.present) / maxTotal,
                  child: CustomPaint(painter: _HatchPainter()),
                ),
              ),
              Container(width: 22, height: area * s.present / maxTotal, color: AppColors.ink),
              const SizedBox(height: 6),
              Text(dm(s.date), style: const TextStyle(fontSize: 10, color: AppColors.muted)),
            ]),
          ),
      ]);
    });
  }
}

class _HatchPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRect(Offset.zero & size, Paint()..color = AppColors.orange);
    final line = Paint()
      ..color = const Color(0x59FFFFFF)
      ..strokeWidth = 2;
    for (double x = -size.height; x < size.width; x += 6) {
      canvas.drawLine(Offset(x, size.height), Offset(x + size.height, 0), line);
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
