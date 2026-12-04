import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../features/history/history_models.dart';
import '../features/reports/report_models.dart';
import 'core_providers.dart';

final historyFilterProvider = StateProvider<HistoryFilter>((_) => const HistoryFilter());

final historyProvider = FutureProvider<List<SessionSummary>>((ref) =>
    ref.watch(historyRepositoryProvider).sessions(ref.watch(historyFilterProvider)));

final reportPeriodProvider = StateProvider<ReportPeriod>((_) => ReportPeriod.semester);

final reportProvider = FutureProvider<ReportSummary>(
    (ref) => ref.watch(reportRepositoryProvider).summary(ref.watch(reportPeriodProvider)));
