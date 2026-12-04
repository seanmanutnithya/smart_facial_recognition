import 'dart:typed_data';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/constants/app_constants.dart';
import '../features/attendance/attendance_record.dart';
import '../features/attendance/attendance_status.dart';
import '../features/attendance/scan_result.dart';
import '../features/attendance/session_info.dart';
import 'core_providers.dart';

/// The session being taken right now (one active session in this demo).
const currentSessionId = 1;

final sessionProvider = FutureProvider<SessionInfo>(
    (ref) => ref.watch(attendanceRepositoryProvider).session(currentSessionId));

/// All attendance records of the current session (people + unknown faces).
class RecordsNotifier extends AsyncNotifier<List<AttendanceRecord>> {
  @override
  Future<List<AttendanceRecord>> build() =>
      ref.read(attendanceRepositoryProvider).records(currentSessionId);

  Future<void> reload() async {
    state = await AsyncValue.guard(
        () => ref.read(attendanceRepositoryProvider).records(currentSessionId));
  }

  Future<void> setStatus(int personId, AttendanceStatus status) async {
    await ref.read(attendanceRepositoryProvider).setStatus(currentSessionId, personId, status);
    await reload();
  }

  Future<List<AttendanceRecord>> closeSession() async {
    final auto = await ref.read(attendanceRepositoryProvider).closeSession(currentSessionId);
    await reload();
    return auto;
  }
}

final recordsProvider =
    AsyncNotifierProvider<RecordsNotifier, List<AttendanceRecord>>(RecordsNotifier.new);

class ScanState {
  const ScanState({this.busy = false, this.last, this.recent = const []});
  final bool busy;
  final ScanResult? last;
  final List<ScanResult> recent;

  ScanState copyWith({bool? busy, ScanResult? last, List<ScanResult>? recent}) =>
      ScanState(busy: busy ?? this.busy, last: last ?? this.last, recent: recent ?? this.recent);
}

/// Scan logic lives here, not in the widget: one request at a time and the
/// same person is ignored for a few seconds (spec 8.3 / 8.4).
class ScanController extends Notifier<ScanState> {
  final _seen = <int, DateTime>{};

  @override
  ScanState build() => const ScanState();

  Future<void> submit(Uint8List frame) async {
    if (state.busy) return;
    state = state.copyWith(busy: true);
    try {
      final r = await ref.read(attendanceRepositoryProvider).scan(currentSessionId, frame);

      final id = r.person?.id;
      if (id != null) {
        final seen = _seen[id];
        if (seen != null &&
            DateTime.now().difference(seen).inSeconds < AppConstants.duplicateScanSeconds) {
          return; // same person again: ignore
        }
        _seen[id] = DateTime.now();
      }

      const listed = {
        ScanOutcome.recognized,
        ScanOutcome.alreadyCheckedIn,
        ScanOutcome.unknown,
        ScanOutcome.notInGroup,
      };
      state = state.copyWith(
        last: r,
        recent: listed.contains(r.outcome) ? [r, ...state.recent].take(8).toList() : state.recent,
      );
      if (r.outcome == ScanOutcome.recognized || r.outcome == ScanOutcome.unknown) {
        await ref.read(recordsProvider.notifier).reload();
      }
    } catch (_) {
      // A failed frame is not fatal; the next frame retries.
    } finally {
      state = state.copyWith(busy: false);
    }
  }
}

final scanControllerProvider = NotifierProvider<ScanController, ScanState>(ScanController.new);
