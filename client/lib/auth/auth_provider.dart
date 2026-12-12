import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/constants/app_constants.dart';
import '../features/data_providers.dart';
import 'token_storage.dart';

/// Demo accounts (Staff ID -> password). Staff IDs are not case-sensitive.
const _demoAccounts = {
  'teacher': '1234',
  'admin': 'admin1234',
};

final tokenStorageProvider = Provider((_) => TokenStorage());

/// null = signed out, otherwise the token.
class AuthController extends AsyncNotifier<String?> {
  @override
  Future<String?> build() => ref.read(tokenStorageProvider).read();

  Future<void> login(String user, String password) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(() async {
      final token = await _requestToken(user, password);
      await ref.read(tokenStorageProvider).write(token);
      return token;
    });
  }

  Future<String> _requestToken(String user, String password) async {
    if (AppConstants.useMock) {
      // Demo mode accepts only the accounts listed in _demoAccounts.
      final id = user.trim().toLowerCase();
      if (_demoAccounts[id] != password) {
        throw Exception('Wrong Staff ID/email or password');
      }
      return 'demo-token-$id';
    }
    final Response res =
        await ref.read(dioProvider).post('/auth/login', data: {'email': user, 'password': password});
    return res.data['access_token'] as String;
  }

  Future<void> logout() async {
    await ref.read(tokenStorageProvider).clear();
    state = const AsyncData(null);
  }
}

final authControllerProvider = AsyncNotifierProvider<AuthController, String?>(AuthController.new);
