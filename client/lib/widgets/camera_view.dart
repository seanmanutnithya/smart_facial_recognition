import 'dart:async';
import 'dart:typed_data';
import 'package:camera/camera.dart';
import 'package:flutter/material.dart';
import '../core/constants/app_constants.dart';
import '../core/utils/image_utils.dart';

/// Live camera preview. Every ~0.8 s it grabs a frame, shrinks it and calls
/// [onFrame]. While [paused] (server still answering) it sends nothing.
/// No camera? It shows a "Simulate scan" button so the demo still works.
class CameraView extends StatefulWidget {
  const CameraView({super.key, required this.onFrame, this.paused = false});
  final void Function(Uint8List jpeg) onFrame;
  final bool paused;

  @override
  State<CameraView> createState() => _CameraViewState();
}

class _CameraViewState extends State<CameraView> {
  CameraController? _controller;
  Timer? _timer;
  bool _capturing = false;
  bool _failed = false;

  @override
  void initState() {
    super.initState();
    _init();
  }

  Future<void> _init() async {
    try {
      final cams = await availableCameras();
      if (cams.isEmpty) throw CameraException('none', 'No camera found');
      final cam = cams.firstWhere((c) => c.lensDirection == CameraLensDirection.front,
          orElse: () => cams.first);
      final c = CameraController(cam, ResolutionPreset.medium, enableAudio: false);
      await c.initialize();
      if (!mounted) {
        await c.dispose();
        return;
      }
      setState(() => _controller = c);
      _timer = Timer.periodic(const Duration(milliseconds: AppConstants.scanIntervalMs), (_) => _capture());
    } catch (_) {
      if (mounted) setState(() => _failed = true);
    }
  }

  Future<void> _capture() async {
    final c = _controller;
    if (widget.paused || _capturing || c == null || !c.value.isInitialized) return;
    _capturing = true;
    try {
      final shot = await c.takePicture();
      widget.onFrame(await prepareFrame(await shot.readAsBytes()));
    } catch (_) {
      // skip this frame
    } finally {
      _capturing = false;
    }
  }

  @override
  void dispose() {
    _timer?.cancel();
    _controller?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final c = _controller;
    if (c != null) return ColoredBox(color: Colors.black, child: Center(child: CameraPreview(c)));
    return ColoredBox(
      color: const Color(0xFF1A1A1A),
      child: Center(
        child: _failed
            ? Column(mainAxisSize: MainAxisSize.min, children: [
                const Icon(Icons.videocam_off_outlined, color: Colors.white70, size: 40),
                const SizedBox(height: 8),
                const Text('Camera not available', style: TextStyle(color: Colors.white70)),
                const SizedBox(height: 12),
                FilledButton(
                    onPressed: () => widget.onFrame(Uint8List(0)), child: const Text('Simulate scan')),
              ])
            : const CircularProgressIndicator(),
      ),
    );
  }
}
