import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../features/people/person.dart';
import '../features/people/people_provider.dart';
import '../widgets/app_table.dart';
import '../widgets/async_view.dart';
import '../widgets/fields_dialog.dart';
import '../widgets/page_scaffold.dart';

/// 5.6 Students CRUD: ID, Name, Group, Photos.
class StudentsScreen extends ConsumerWidget {
  const StudentsScreen({super.key});

  Future<void> _edit(BuildContext context, WidgetRef ref, List<Person> all, [Person? p]) async {
    final v = await showFieldsDialog(
      context,
      title: p == null ? 'Add student' : 'Edit student',
      fields: const [
        FieldSpec('code', 'ID'),
        FieldSpec('name', 'Name'),
        FieldSpec('group', 'Group'),
        FieldSpec('photos', 'Photos (count)', number: true),
      ],
      initial: p == null ? const {} : {'code': p.code, 'name': p.name, 'group': p.group, 'photos': '${p.photos}'},
      validate: (v) {
        if (int.tryParse(v['photos']!) == null) return 'Photos must be a number';
        final dup = all.any((e) => e.code.toLowerCase() == v['code']!.toLowerCase() && e.id != p?.id);
        return dup ? 'This ID already exists' : null;
      },
    );
    if (v == null) return;
    await ref.read(peopleProvider.notifier).save(Person(
          id: p?.id ?? 0,
          code: v['code']!,
          name: v['name']!.toUpperCase(),
          group: v['group']!,
          photos: int.parse(v['photos']!),
        ));
  }

  Future<void> _delete(BuildContext context, WidgetRef ref, Person p) async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (_) => AlertDialog(
        title: Text('Delete ${p.name}?'),
        content: const Text('The student will be removed from the list.'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('Cancel')),
          FilledButton(onPressed: () => Navigator.pop(context, true), child: const Text('Delete')),
        ],
      ),
    );
    if (ok == true) await ref.read(peopleProvider.notifier).delete(p.id);
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final people = ref.watch(peopleProvider);
    return PageScaffold(
      title: 'Students',
      subtitle: 'ID, Name, Group, Photos',
      actions: [
        FilledButton(
          onPressed: () => _edit(context, ref, people.valueOrNull ?? const []),
          child: const Text('+ Add student'),
        ),
      ],
      child: AsyncView(
        value: people,
        onRetry: () => ref.invalidate(peopleProvider),
        builder: (list) => SingleChildScrollView(
          child: AppTable(
            headers: const ['ID', 'NAME', 'GROUP', 'PHOTOS', 'ACTIONS'],
            flex: const [2, 3, 2, 1, 3],
            rows: [
              for (final p in list)
                [
                  Text(p.code),
                  Text(p.name, style: const TextStyle(fontWeight: FontWeight.w600)),
                  Text(p.group),
                  Text('${p.photos}'),
                  Row(mainAxisSize: MainAxisSize.min, children: [
                    TextButton(onPressed: () => _edit(context, ref, list, p), child: const Text('Edit')),
                    TextButton(onPressed: () => _delete(context, ref, p), child: const Text('Delete')),
                  ]),
                ],
            ],
          ),
        ),
      ),
    );
  }
}
