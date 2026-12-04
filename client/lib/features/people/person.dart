class Person {
  const Person({
    required this.id,
    required this.code,
    required this.name,
    required this.group,
    this.photos = 0,
  });

  final int id; // 0 = not saved yet
  final String code; // e.g. e20240794
  final String name;
  final String group;
  final int photos;

  Person copyWith({int? id, String? code, String? name, String? group, int? photos}) => Person(
        id: id ?? this.id,
        code: code ?? this.code,
        name: name ?? this.name,
        group: group ?? this.group,
        photos: photos ?? this.photos,
      );
}
