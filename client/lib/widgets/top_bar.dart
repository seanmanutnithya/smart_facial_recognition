import 'package:flutter/material.dart';
import '../core/theme/app_theme.dart';

class NavItem {
  const NavItem(this.icon, this.label);
  final IconData icon;
  final String label;
}

/// Logo pill, a centre pill with the page names, and the user pill.
/// This is the only navigation bar on desktop.
class TopBar extends StatelessWidget {
  const TopBar({
    super.key,
    required this.items,
    required this.selected,
    required this.onSelect,
    required this.onSignOut,
  });
  final List<NavItem> items;
  final int selected;
  final ValueChanged<int> onSelect;
  final VoidCallback onSignOut;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.fromLTRB(24, 16, 24, 8),
        child: Row(children: [
          _Pill(
            child: Row(mainAxisSize: MainAxisSize.min, children: [
              Container(
                width: 30,
                height: 30,
                decoration: const BoxDecoration(color: AppColors.orange, shape: BoxShape.circle),
                child: const Icon(Icons.face, size: 18, color: Colors.white),
              ),
              const SizedBox(width: 8),
              const Text('Face Attendance', style: TextStyle(fontWeight: FontWeight.w700)),
            ]),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Center(
              child: SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                child: _Pill(
                  padding: const EdgeInsets.all(4),
                  child: Row(mainAxisSize: MainAxisSize.min, children: [
                    for (var i = 0; i < items.length; i++)
                      InkWell(
                        borderRadius: BorderRadius.circular(99),
                        onTap: () => onSelect(i),
                        child: Container(
                          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                          decoration: BoxDecoration(
                            color: i == selected ? AppColors.ink : null,
                            borderRadius: BorderRadius.circular(99),
                          ),
                          child: Text(items[i].label,
                              style: TextStyle(
                                  fontWeight: FontWeight.w600,
                                  color: i == selected ? Colors.white : AppColors.ink)),
                        ),
                      ),
                  ]),
                ),
              ),
            ),
          ),
          const SizedBox(width: 16),
          PopupMenuButton<int>(
            tooltip: 'Account',
            onSelected: (_) => onSignOut(),
            itemBuilder: (_) => const [PopupMenuItem(value: 1, child: Text('Sign out'))],
            child: _Pill(
              child: Row(mainAxisSize: MainAxisSize.min, children: [
                const CircleAvatar(
                  radius: 15,
                  backgroundColor: AppColors.tile,
                  child: Icon(Icons.person, size: 18, color: AppColors.ink),
                ),
                const SizedBox(width: 8),
                const Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text('Teacher', style: TextStyle(fontWeight: FontWeight.w700, fontSize: 13)),
                  Text('Signed in', style: TextStyle(fontSize: 11, color: AppColors.muted)),
                ]),
                const SizedBox(width: 6),
                const Icon(Icons.expand_more, size: 18, color: AppColors.muted),
              ]),
            ),
          ),
        ]),
      );
}

class _Pill extends StatelessWidget {
  const _Pill({required this.child, this.padding = const EdgeInsets.symmetric(horizontal: 14, vertical: 8)});
  final Widget child;
  final EdgeInsets padding;

  @override
  Widget build(BuildContext context) => Container(
        padding: padding,
        decoration: BoxDecoration(
          color: AppColors.surface,
          borderRadius: BorderRadius.circular(99),
          border: Border.all(color: AppColors.border),
        ),
        child: child,
      );
}
