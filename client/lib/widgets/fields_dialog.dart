import 'package:flutter/material.dart';

class FieldSpec {
  const FieldSpec(this.key, this.label, {this.number = false});
  final String key, label;
  final bool number;
}

/// One reusable create/edit form for every CRUD screen (5.6).
/// Returns the trimmed values, or null when cancelled.
Future<Map<String, String>?> showFieldsDialog(
  BuildContext context, {
  required String title,
  required List<FieldSpec> fields,
  Map<String, String> initial = const {},
  String? Function(Map<String, String> values)? validate,
}) =>
    showDialog<Map<String, String>>(
      context: context,
      builder: (_) => _FieldsDialog(title: title, fields: fields, initial: initial, validate: validate),
    );

class _FieldsDialog extends StatefulWidget {
  const _FieldsDialog({required this.title, required this.fields, required this.initial, this.validate});
  final String title;
  final List<FieldSpec> fields;
  final Map<String, String> initial;
  final String? Function(Map<String, String>)? validate;

  @override
  State<_FieldsDialog> createState() => _FieldsDialogState();
}

class _FieldsDialogState extends State<_FieldsDialog> {
  late final Map<String, TextEditingController> _c = {
    for (final f in widget.fields) f.key: TextEditingController(text: widget.initial[f.key] ?? ''),
  };
  String? _error;

  @override
  void dispose() {
    for (final c in _c.values) {
      c.dispose();
    }
    super.dispose();
  }

  void _save() {
    final values = {for (final e in _c.entries) e.key: e.value.text.trim()};
    if (values.values.any((v) => v.isEmpty)) return setState(() => _error = 'All fields are required');
    final err = widget.validate?.call(values);
    if (err != null) return setState(() => _error = err);
    Navigator.pop(context, values);
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
        title: Text(widget.title),
        content: SizedBox(
          width: 420,
          child: SingleChildScrollView(
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              for (final f in widget.fields)
                Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: TextField(
                    controller: _c[f.key],
                    keyboardType: f.number ? TextInputType.number : null,
                    decoration: InputDecoration(labelText: f.label),
                  ),
                ),
              if (_error != null)
                Text(_error!, style: TextStyle(color: Theme.of(context).colorScheme.error)),
            ]),
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('Cancel')),
          FilledButton(onPressed: _save, child: const Text('Save')),
        ],
      );
}
