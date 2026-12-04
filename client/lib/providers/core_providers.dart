import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/constants/app_constants.dart';
import '../features/attendance/api_attendance_repository.dart';
import '../features/attendance/attendance_repository.dart';
import '../features/attendance/mock_attendance_repository.dart';
import '../features/history/history_repository.dart';
import '../features/people/people_repository.dart';
import '../features/reports/report_repository.dart';
import '../features/schedules/schedule_repository.dart';

final dioProvider = Provider<Dio>((ref) => Dio(BaseOptions(
      baseUrl: AppConstants.apiBaseUrl,
      connectTimeout: const Duration(seconds: 10),
      receiveTimeout: const Duration(seconds: 15),
    )));

final peopleRepositoryProvider = Provider<PeopleRepository>((_) => MockPeopleRepository());
final scheduleRepositoryProvider = Provider<ScheduleRepository>((_) => MockScheduleRepository());
final historyRepositoryProvider = Provider<HistoryRepository>((_) => MockHistoryRepository());
final reportRepositoryProvider =
    Provider<ReportRepository>((ref) => MockReportRepository(ref.watch(peopleRepositoryProvider)));

final attendanceRepositoryProvider = Provider<AttendanceRepository>((ref) {
  final people = ref.watch(peopleRepositoryProvider);
  return AppConstants.useMock
      ? MockAttendanceRepository(people)
      : ApiAttendanceRepository(people, ref.watch(dioProvider));
});
