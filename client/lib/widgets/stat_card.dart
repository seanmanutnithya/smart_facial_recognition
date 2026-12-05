import 'package:flutter/material.dart';
import '../core/theme/app_theme.dart';

/// Small number card. With [highlight] it becomes the orange card.
class StatCard extends StatelessWidget {
  const StatCard(
    this.label,
    this.value, {
    super.key,
    this.color = AppColors.ink,
    this.caption,
    this.icon,
    this.highlight = false,
  });
  final String label, value;
  final Color color;
  final String? caption;
  final IconData? icon;
  final bool highlight;

  @override
  Widget build(BuildContext context) {
    final fg = highlight ? Colors.white : color;
    final sub = highlight ? Colors.white : AppColors.muted;
    return Container(
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        gradient: highlight
            ? const LinearGradient(
                colors: [AppColors.orange, AppColors.orangeDark],
                begin: Alignment.topLeft,
                end: Alignment.bottomRight)
            : null,
        color: highlight ? null : AppColors.panel,
        border: highlight ? null : Border.all(color: AppColors.border),
        borderRadius: BorderRadius.circular(22),
      ),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Expanded(child: Text(label, style: TextStyle(color: sub, fontSize: 13, fontWeight: FontWeight.w500))),
          if (icon != null)
            Container(
              width: 30,
              height: 30,
              decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: highlight ? const Color(0x33FFFFFF) : AppColors.surface),
              child: Icon(icon, size: 16, color: fg),
            ),
        ]),
        const SizedBox(height: 8),
        Text(value, style: TextStyle(fontSize: 30, fontWeight: FontWeight.w700, color: fg)),
        if (caption != null)
          Padding(
            padding: const EdgeInsets.only(top: 4),
            child: Text(caption!, style: TextStyle(fontSize: 12, color: sub)),
          ),
      ]),
    );
  }
}
