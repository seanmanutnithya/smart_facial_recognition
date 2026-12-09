import '../people/person.dart';

enum ReportPeriod { semester, year }

class PersonSummary {
  const PersonSummary({
    required this.person,
    required this.present,
    required this.late,
    required this.absent,
    required this.excused,
  });
  final Person person;
  final int present, late, absent, excused;

  int get total => present + late + absent + excused;
  double get rate => total == 0 ? 0 : (present + late) / total;
}

class ReportSummary {
  const ReportSummary(this.people);
  final List<PersonSummary> people;

  double get averageRate =>
      people.isEmpty ? 0 : people.map((p) => p.rate).reduce((a, b) => a + b) / people.length;
  int get attended => people.fold(0, (s, p) => s + p.present + p.late);
  int get absent => people.fold(0, (s, p) => s + p.absent);
}
