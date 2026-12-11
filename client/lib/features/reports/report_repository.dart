import '../people/people_repository.dart';
import 'report_models.dart';

abstract class ReportRepository {
  Future<ReportSummary> summary(ReportPeriod period);
}

class MockReportRepository implements ReportRepository {
  MockReportRepository(this._people);
  final PeopleRepository _people;

  @override
  Future<ReportSummary> summary(ReportPeriod period) async {
    final k = period == ReportPeriod.year ? 2 : 1;
    final people = await _people.all();
    return ReportSummary([
      for (var i = 0; i < people.length; i++)
        PersonSummary(
          person: people[i],
          present: (26 - i * 2) * k,
          late: (i % 3 + 1) * k,
          absent: ((i * 3) % 6 + (i > 3 ? 2 : 0)) * k,
          excused: (i % 2) * k,
        ),
    ]);
  }
}
