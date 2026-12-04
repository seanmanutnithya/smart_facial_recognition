import 'person.dart';

abstract class PeopleRepository {
  Future<List<Person>> all();
  Future<Person> save(Person person); // id 0 = create, otherwise update
  Future<void> delete(int id);
}

/// In-memory sample data so the UI runs without a server.
class MockPeopleRepository implements PeopleRepository {
  final List<Person> _items = [
    const Person(id: 1, code: 'e20240794', name: 'TANG SOVANOUDOM', group: 'CS-Y3-A', photos: 5),
    const Person(id: 2, code: 'e20240555', name: 'TAING CHAN DARA', group: 'CS-Y3-A', photos: 4),
    const Person(id: 3, code: 'e20240612', name: 'VANNA PHAL', group: 'CS-Y3-A', photos: 3),
    const Person(id: 4, code: 'e20240733', name: 'RITH SOK', group: 'CS-Y3-A', photos: 5),
    const Person(id: 5, code: 'e20240801', name: 'CHENDA LIM', group: 'CS-Y3-A', photos: 0),
    const Person(id: 6, code: 'e20240416', name: 'BOPHA HENG', group: 'CS-Y3-A', photos: 4),
    const Person(id: 7, code: 'e20240929', name: 'SOKHA MEAS', group: 'CS-Y3-B', photos: 5),
    const Person(id: 8, code: 'e20240368', name: 'PICH NARITH', group: 'CS-Y3-B', photos: 3),
  ];
  int _nextId = 100;

  @override
  Future<List<Person>> all() async => List.unmodifiable(_items);

  @override
  Future<Person> save(Person p) async {
    if (p.id == 0) {
      final created = p.copyWith(id: _nextId++);
      _items.add(created);
      return created;
    }
    final i = _items.indexWhere((e) => e.id == p.id);
    if (i >= 0) {
      _items[i] = p;
    } else {
      _items.add(p);
    }
    return p;
  }

  @override
  Future<void> delete(int id) async => _items.removeWhere((e) => e.id == id);
}
