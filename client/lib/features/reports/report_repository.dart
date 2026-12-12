import '../people/people_repository.dart';
import '../people/person.dart';
import 'report_models.dart';

abstract class ReportRepository {
  Future<ReportSummary> summary(ReportPeriod period);
}

class MockReportRepository implements ReportRepository {
  MockReportRepository(this._people);
  final PeopleRepository _people;

  static const _sampleCount = 8; // the demo students with ids 1..8

  PersonSummary _sample(Person p, int i, int k) => PersonSummary(
        person: p,
        present: (26 - i * 2) * k,
        late: (i % 3 + 1) * k,
        absent: ((i * 3) % 6 + (i > 3 ? 2 : 0)) * k,
        excused: (i % 2) * k,
      );

  @override
  Future<ReportSummary> summary(ReportPeriod period) async {
    final k = period == ReportPeriod.year ? 2 : 1;
    final people = await _people.all();
    return ReportSummary([
      for (final p in people)
        if (p.id >= 1 && p.id <= _sampleCount)
          _sample(p, p.id - 1, k)
        else // registered later: no sessions yet, so a clean report
          PersonSummary(person: p, present: 0, late: 0, absent: 0, excused: 0),
    ]);
  }
}
