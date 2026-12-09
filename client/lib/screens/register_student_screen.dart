import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/constants/app_constants.dart';
import '../core/theme/app_theme.dart';
import '../core/utils/responsive.dart';
import '../features/people/people_provider.dart';
import '../features/people/person.dart';
import '../widgets/app_card.dart';
import '../widgets/page_scaffold.dart';
import '../widgets/photo_camera.dart';

const _requiredPhotos = 3;
const _photoLabels = ['Front', 'Left', 'Right'];

/// Register student: ID, name, group + 3 to 5 face photos from the camera.
class RegisterStudentScreen extends ConsumerStatefulWidget {
  const RegisterStudentScreen({super.key});

  @override
  ConsumerState<RegisterStudentScreen> createState() => _RegisterStudentScreenState();
}

class _RegisterStudentScreenState extends ConsumerState<RegisterStudentScreen> {
  final _camera = GlobalKey<PhotoCameraState>();
  final _code = TextEditingController();
  final _name = TextEditingController();
  final List<Uint8List> _photos = [];
  String? _group;
  String? _error;
  bool _saving = false;

  @override
  void dispose() {
    _code.dispose();
    _name.dispose();
    super.dispose();
  }

  Future<void> _capture() async {
    if (_photos.length >= _requiredPhotos) return;
    final bytes = await _camera.currentState?.takePhoto();
    if (!mounted) return;
    if (bytes != null) {
      setState(() => _photos.add(bytes));
    } else if (AppConstants.useMock) {
      setState(() => _photos.add(Uint8List(0))); // demo placeholder photo
    } else {
      setState(() => _error = 'Camera not available');
    }
  }

  Future<void> _save() async {
    final code = _code.text.trim();
    final name = _name.text.trim();
    final people = ref.read(peopleProvider).valueOrNull ?? const <Person>[];
    String? err;
    if (code.isEmpty || name.isEmpty || _group == null) {
      err = 'Fill in ID, name and group';
    } else if (_photos.length < _requiredPhotos) {
      err = 'Take $_requiredPhotos face photos (front, left, right)';
    } else if (people.any((p) => p.code.toLowerCase() == code.toLowerCase())) {
      err = 'This ID already exists';
    }
    if (err != null) return setState(() => _error = err);

    setState(() {
      _saving = true;
      _error = null;
    });
    try {
      await ref.read(peopleProvider.notifier).register(
            Person(id: 0, code: code, name: name.toUpperCase(), group: _group!),
            _photos,
          );
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('${name.toUpperCase()} registered')));
      _code.clear();
      _name.clear();
      setState(() {
        _photos.clear();
        _group = null;
      });
    } catch (_) {
      if (mounted) setState(() => _error = 'Could not save. Try again.');
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final groups = ref.watch(groupsProvider);

    final cameraCard = AppCard(
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        ClipRRect(
          borderRadius: BorderRadius.circular(16),
          child: SizedBox(height: 320, child: PhotoCamera(key: _camera)),
        ),
        const SizedBox(height: 12),
        Row(children: [
          for (var i = 0; i < _requiredPhotos; i++)
            Padding(
              padding: const EdgeInsets.only(right: 12),
              child: Column(children: [
                _PhotoSlot(
                  bytes: i < _photos.length ? _photos[i] : null,
                  onRemove: () => setState(() => _photos.removeAt(i)),
                ),
                const SizedBox(height: 4),
                Text(_photoLabels[i], style: const TextStyle(fontSize: 12, color: AppColors.muted)),
              ]),
            ),
        ]),
        const SizedBox(height: 8),
        Text(
          '${_photos.length} / $_requiredPhotos photos · front, left and right. Tap a photo to remove it.',
          style: const TextStyle(color: AppColors.muted, fontSize: 12),
        ),
        const SizedBox(height: 12),
        FilledButton.icon(
          onPressed: _photos.length >= _requiredPhotos ? null : _capture,
          icon: const Icon(Icons.camera_alt_outlined),
          label: const Text('Capture photo'),
        ),
      ]),
    );

    final formCard = AppCard(
      padding: const EdgeInsets.all(20),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        const Text('Student details', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
        const SizedBox(height: 16),
        TextField(controller: _code, decoration: const InputDecoration(labelText: 'ID (e.g. e20240794)')),
        const SizedBox(height: 14),
        TextField(controller: _name, decoration: const InputDecoration(labelText: 'Full name')),
        const SizedBox(height: 14),
        // Same InputDecoration as the text fields, so radius, height and border match.
        DropdownButtonFormField<String>(
          key: ValueKey(_group),
          initialValue: _group,
          isExpanded: true,
          borderRadius: BorderRadius.circular(16),
          decoration: const InputDecoration(labelText: 'Group'),
          items: [for (final g in groups) DropdownMenuItem(value: g, child: Text(g))],
          onChanged: (v) => setState(() => _group = v),
        ),
        if (_error != null)
          Padding(
            padding: const EdgeInsets.only(top: 12),
            child: Text(_error!, style: TextStyle(color: Theme.of(context).colorScheme.error)),
          ),
        const SizedBox(height: 20),
        FilledButton(
          onPressed: (_saving || _photos.length < _requiredPhotos) ? null : _save,
          child: _saving
              ? const SizedBox(
                  width: 22,
                  height: 22,
                  child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
              : const Text('Save student'),
        ),
      ]),
    );

    return PageScaffold(
      title: 'Register student',
      subtitle: 'Add details and capture face photos',
      child: isDesktop(context)
          ? Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Expanded(child: SingleChildScrollView(child: cameraCard)),
              const SizedBox(width: 24),
              SizedBox(width: 380, child: SingleChildScrollView(child: formCard)),
            ])
          : ListView(children: [cameraCard, const SizedBox(height: 16), formCard]),
    );
  }
}

class _PhotoSlot extends StatelessWidget {
  const _PhotoSlot({required this.bytes, required this.onRemove});
  final Uint8List? bytes;
  final VoidCallback onRemove;

  @override
  Widget build(BuildContext context) {
    final b = bytes;
    return GestureDetector(
      onTap: b == null ? null : onRemove,
      child: Container(
        width: 72,
        height: 72,
        clipBehavior: Clip.antiAlias,
        decoration: BoxDecoration(
          color: AppColors.tile,
          borderRadius: BorderRadius.circular(14),
          border: b == null ? Border.all(color: AppColors.sidebar, width: 2) : null,
        ),
        child: b == null
            ? null
            : (b.isEmpty
                ? const Icon(Icons.face, color: AppColors.ink)
                : Image.memory(b, fit: BoxFit.cover)),
      ),
    );
  }
}
