import 'package:flutter/material.dart';
import '../core/theme/app_theme.dart';

/// Avatar + name, with the ID under the name (spec 5.5).
class PersonCell extends StatelessWidget {
  const PersonCell({super.key, required this.name, required this.code, this.unknown = false});
  final String name, code;
  final bool unknown;

  @override
  Widget build(BuildContext context) => Row(mainAxisSize: MainAxisSize.min, children: [
        CircleAvatar(
          radius: 18,
          backgroundColor: unknown ? const Color(0xFFFEE2E2) : AppColors.tile,
          foregroundColor: unknown ? const Color(0xFF991B1B) : AppColors.ink,
          child: Text(unknown ? '?' : name[0], style: const TextStyle(fontWeight: FontWeight.w700)),
        ),
        const SizedBox(width: 12),
        Flexible(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(name, overflow: TextOverflow.ellipsis, style: const TextStyle(fontWeight: FontWeight.w600)),
            Text(code, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 12, color: AppColors.muted)),
          ]),
        ),
      ]);
}
