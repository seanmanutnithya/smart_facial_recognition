import 'package:flutter/material.dart';
import '../core/theme/app_theme.dart';
import 'app_card.dart';

/// Grey header row + rows of widgets. Scrolls sideways on small screens.
class AppTable extends StatelessWidget {
  const AppTable({super.key, required this.headers, required this.rows, this.flex});
  final List<String> headers;
  final List<List<Widget>> rows;
  final List<int>? flex;

  @override
  Widget build(BuildContext context) => AppCard(
        padding: EdgeInsets.zero,
        child: ClipRRect(
          borderRadius: BorderRadius.circular(22),
          child: LayoutBuilder(builder: (context, c) {
            final width = c.maxWidth < 720 ? 720.0 : c.maxWidth;
            return SingleChildScrollView(
              scrollDirection: Axis.horizontal,
              child: SizedBox(
                width: width,
                child: Column(children: [
                  _row([
                    for (final h in headers)
                      Text(h,
                          style: const TextStyle(
                              fontSize: 12, fontWeight: FontWeight.w600, color: AppColors.muted)),
                  ], vertical: 12, color: AppColors.panel),
                  for (final r in rows) _row(r),
                ]),
              ),
            );
          }),
        ),
      );

  Widget _row(List<Widget> cells, {double vertical = 10, Color? color}) => Container(
        padding: EdgeInsets.symmetric(horizontal: 20, vertical: vertical),
        decoration: BoxDecoration(
            color: color, border: const Border(bottom: BorderSide(color: AppColors.border))),
        child: Row(children: [
          for (var i = 0; i < cells.length; i++)
            Expanded(
              flex: flex?[i] ?? 1,
              child: Align(alignment: Alignment.centerLeft, child: cells[i]),
            ),
        ]),
      );
}
