import 'package:flutter/material.dart';
import '../core/theme/app_theme.dart';

class SidebarItem {
  const SidebarItem(this.icon, this.label);
  final IconData icon;
  final String label;
}

/// Slim white pill with one round icon per page. The selected one is black.
class AppSidebar extends StatelessWidget {
  const AppSidebar({super.key, required this.items, required this.selected, required this.onSelect});
  final List<SidebarItem> items;
  final int selected;
  final ValueChanged<int> onSelect;

  @override
  Widget build(BuildContext context) => Align(
        alignment: Alignment.topCenter,
        child: Container(
          width: 60,
          margin: const EdgeInsets.fromLTRB(16, 16, 0, 16),
          padding: const EdgeInsets.symmetric(vertical: 10),
          decoration: BoxDecoration(
            color: AppColors.surface,
            borderRadius: BorderRadius.circular(30),
            border: Border.all(color: AppColors.border),
          ),
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            for (var i = 0; i < items.length; i++)
              Tooltip(
                message: items[i].label,
                child: InkWell(
                  customBorder: const CircleBorder(),
                  onTap: () => onSelect(i),
                  child: Container(
                    width: 44,
                    height: 44,
                    margin: const EdgeInsets.symmetric(vertical: 4),
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: i == selected ? AppColors.ink : Colors.transparent,
                    ),
                    child: Icon(items[i].icon,
                        size: 22, color: i == selected ? Colors.white : AppColors.muted),
                  ),
                ),
              ),
          ]),
        ),
      );
}
