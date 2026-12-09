import 'dart:math';
import 'dart:typed_data';
import 'package:flutter/foundation.dart';
import 'package:image/image.dart' as img;
import '../constants/app_constants.dart';

/// Shrinks a camera frame (max 640 px, JPEG ~80%) off the UI thread.
Future<Uint8List> prepareFrame(Uint8List bytes) => compute(_resize, bytes);

Uint8List _resize(Uint8List bytes) {
  final im = img.decodeImage(bytes);
  if (im == null) return bytes;
  final longSide = max(im.width, im.height);
  final out = longSide <= AppConstants.maxImageSide
      ? im
      : img.copyResize(im, width: (im.width * AppConstants.maxImageSide / longSide).round());
  return Uint8List.fromList(img.encodeJpg(out, quality: 80));
}
