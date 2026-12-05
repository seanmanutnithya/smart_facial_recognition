import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../auth/auth_provider.dart';
import '../core/navigation_provider.dart';
import '../core/theme/app_theme.dart';
import '../core/utils/responsive.dart';
import '../widgets/app_sidebar.dart';
import '../widgets/top_bar.dart';
import 'history_screen.dart';
import 'manage_screen.dart';
import 'people_screen.dart';
import 'register_student_screen.dart';
import 'reports_screen.dart';
import 'scan_screen.dart';
import 'session_screen.dart';

/// Desktop: icon rail on the left, pill menu on top. Phone: bottom bar.
class AppShell extends ConsumerWidget {
  const AppShell({super.key});

  // Register student sits between Today and Scan.
  static const _items = [
    SidebarItem(Icons.today_outlined, 'Today'),
    SidebarItem(Icons.person_add_alt_1_outlined, 'Register'),
    SidebarItem(Icons.qr_code_scanner, 'Scan'),
    SidebarItem(Icons.people_outline, 'People'),
    SidebarItem(Icons.history, 'History'),
    SidebarItem(Icons.bar_chart, 'Reports'),
    SidebarItem(Icons.tune, 'Manage'),
  ];

  // Built on demand, so the camera is released when you leave a camera page.
  Widget _page(int i) => switch (i) {
        0 => const SessionScreen(),
        1 => const RegisterStudentScreen(),
        2 => const ScanScreen(),
        3 => const PeopleScreen(),
        4 => const HistoryScreen(),
        5 => const ReportsScreen(),
        _ => const ManageScreen(),
      };

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final index = ref.watch(shellIndexProvider);
    void select(int i) => ref.read(shellIndexProvider.notifier).state = i;
    void signOut() => ref.read(authControllerProvider.notifier).logout();

    if (isDesktop(context)) {
      return Scaffold(
        body: SafeArea(
          child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
            AppSidebar(items: _items, selected: index, onSelect: select),
            Expanded(
              child: Column(children: [
                TopBar(items: _items, selected: index, onSelect: select, onSignOut: signOut),
                Expanded(child: _page(index)),
              ]),
            ),
          ]),
        ),
      );
    }
    return Scaffold(
      appBar: AppBar(
        backgroundColor: AppColors.bg,
        surfaceTintColor: Colors.transparent,
        title: const Text('Face Attendance', style: TextStyle(fontWeight: FontWeight.w700)),
        actions: [IconButton(tooltip: 'Sign out', onPressed: signOut, icon: const Icon(Icons.logout))],
      ),
      body: _page(index),
      bottomNavigationBar: NavigationBar(
        selectedIndex: index,
        onDestinationSelected: select,
        destinations: [
          for (final it in _items) NavigationDestination(icon: Icon(it.icon), label: it.label),
        ],
      ),
    );
  }
}
