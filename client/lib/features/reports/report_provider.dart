import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'report_models.dart';
import '../data_providers.dart';

final reportPeriodProvider = StateProvider<ReportPeriod>((_) => ReportPeriod.semester);

final reportProvider = FutureProvider<ReportSummary>(
    (ref) => ref.watch(reportRepositoryProvider).summary(ref.watch(reportPeriodProvider)));
