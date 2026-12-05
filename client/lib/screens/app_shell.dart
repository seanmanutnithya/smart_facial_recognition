import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../auth/auth_provider.dart';
import '../core/utils/responsive.dart';
import 'history_screen.dart';
import 'manage_screen.dart';
import 'people_screen.dart';
import 'reports_screen.dart';
import 'scan_screen.dart';
import 'session_screen.dart';

/// Sidebar on desktop, bottom bar on phones.
class AppShell extends ConsumerStatefulWidget {
  const AppShell({super.key});

  @override
  ConsumerState<AppShell> createState() => _AppShellState();
}

class _AppShellState extends ConsumerState<AppShell> {
  int _index = 0;

  static const _items = [
    (Icons.today_outlined, 'Today'),
    (Icons.qr_code_scanner, 'Scan'),
    (Icons.people_outline, 'People'),
    (Icons.history, 'History'),
    (Icons.bar_chart, 'Reports'),
    (Icons.tune, 'Manage'),
  ];

  // Built on demand, so the camera is released when you leave the Scan tab.
  Widget _page() => switch (_index) {
        0 => const SessionScreen(),
        1 => const ScanScreen(),
        2 => const PeopleScreen(),
        3 => const HistoryScreen(),
        4 => const ReportsScreen(),
        _ => const ManageScreen(),
      };

  @override
  Widget build(BuildContext context) {
    if (isDesktop(context)) {
      return Scaffold(
        body: Row(children: [
          NavigationRail(
            extended: true,
            minExtendedWidth: 220,
            backgroundColor: Colors.white,
            selectedIndex: _index,
            onDestinationSelected: (i) => setState(() => _index = i),
            leading: const Padding(
              padding: EdgeInsets.symmetric(vertical: 16),
              child: Text('Face Attendance', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
            ),
            trailing: Padding(
              padding: const EdgeInsets.only(top: 16),
              child: TextButton.icon(
                onPressed: () => ref.read(authControllerProvider.notifier).logout(),
                icon: const Icon(Icons.logout),
                label: const Text('Sign out'),
              ),
            ),
            destinations: [
              for (final it in _items) NavigationRailDestination(icon: Icon(it.$1), label: Text(it.$2)),
            ],
          ),
          const VerticalDivider(width: 1),
          Expanded(child: _page()),
        ]),
      );
    }
    return Scaffold(
      body: _page(),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _index,
        onDestinationSelected: (i) => setState(() => _index = i),
        destinations: [
          for (final it in _items) NavigationDestination(icon: Icon(it.$1), label: it.$2),
        ],
      ),
    );
  }
}
