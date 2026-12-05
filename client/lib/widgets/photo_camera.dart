import 'dart:typed_data';
import 'package:camera/camera.dart';
import 'package:flutter/material.dart';
import '../core/utils/image_utils.dart';

/// Camera preview with a takePhoto() method (used by Register student).
/// Use it with a GlobalKey<PhotoCameraState>.
class PhotoCamera extends StatefulWidget {
  const PhotoCamera({super.key});

  @override
  State<PhotoCamera> createState() => PhotoCameraState();
}

class PhotoCameraState extends State<PhotoCamera> {
  CameraController? _controller;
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
    } catch (_) {
      if (mounted) setState(() => _failed = true);
    }
  }

  /// Returns a resized JPEG, or null when there is no working camera.
  Future<Uint8List?> takePhoto() async {
    final c = _controller;
    if (c == null || !c.value.isInitialized) return null;
    try {
      final shot = await c.takePicture();
      return await prepareFrame(await shot.readAsBytes());
    } catch (_) {
      return null;
    }
  }

  @override
  void dispose() {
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
            ? const Column(mainAxisSize: MainAxisSize.min, children: [
                Icon(Icons.videocam_off_outlined, color: Colors.white70, size: 40),
                SizedBox(height: 8),
                Text('Camera not available', style: TextStyle(color: Colors.white70)),
              ])
            : const CircularProgressIndicator(),
      ),
    );
  }
}
