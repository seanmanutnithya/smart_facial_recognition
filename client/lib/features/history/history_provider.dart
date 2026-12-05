import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'history_models.dart';
import '../data_providers.dart';

final historyFilterProvider = StateProvider<HistoryFilter>((_) => const HistoryFilter());

final historyProvider = FutureProvider<List<SessionSummary>>((ref) =>
    ref.watch(historyRepositoryProvider).sessions(ref.watch(historyFilterProvider)));

