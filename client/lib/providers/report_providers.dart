import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../features/reports/report_models.dart';
import 'core_providers.dart';

final reportPeriodProvider = StateProvider<ReportPeriod>((_) => ReportPeriod.semester);

final reportProvider = FutureProvider<ReportSummary>(
    (ref) => ref.watch(reportRepositoryProvider).summary(ref.watch(reportPeriodProvider)));
