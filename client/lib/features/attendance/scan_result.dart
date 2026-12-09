import '../people/person.dart';

/// Matches the "result" values of POST /attendance/scan in the spec.
enum ScanOutcome {
  recognized,
  alreadyCheckedIn,
  unknown,
  notInGroup,
  noFace,
  lowQuality,
  spoofSuspected;

  static ScanOutcome parse(String v) => switch (v) {
        'recognized' => recognized,
        'already_checked_in' => alreadyCheckedIn,
        'unknown' => unknown,
        'not_in_session_group' => notInGroup,
        'no_face' => noFace,
        'low_quality' => lowQuality,
        'spoof_suspected' => spoofSuspected,
        _ => unknown,
      };
}

class ScanResult {
  ScanResult({required this.outcome, this.person, this.confidence, DateTime? at})
      : at = at ?? DateTime.now();

  final ScanOutcome outcome;
  final Person? person;
  final double? confidence;
  final DateTime at;

  factory ScanResult.fromJson(Map<String, dynamic> j) {
    final p = j['person'] as Map<String, dynamic>?;
    return ScanResult(
      outcome: ScanOutcome.parse(j['result'] as String),
      person: p == null
          ? null
          : Person(
              id: p['id'] as int,
              code: p['code'] as String,
              name: p['name'] as String,
              group: p['group'] as String,
            ),
      confidence: (j['confidence'] as num?)?.toDouble(),
    );
  }
}
