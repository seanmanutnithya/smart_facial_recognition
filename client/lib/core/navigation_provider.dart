import 'package:flutter_riverpod/flutter_riverpod.dart';

/// Selected page in the app shell: 0 Today, 1 Register, 2 Scan, 3 People,
/// 4 History, 5 Reports, 6 Manage.
final shellIndexProvider = StateProvider<int>((_) => 0);
