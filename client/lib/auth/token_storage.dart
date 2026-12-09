import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// Keeps the login token in the device's secure storage.
class TokenStorage {
  final _storage = const FlutterSecureStorage();
  Future<String?> read() => _storage.read(key: 'token');
  Future<void> write(String token) => _storage.write(key: 'token', value: token);
  Future<void> clear() => _storage.delete(key: 'token');
}
