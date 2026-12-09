import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/constants/app_constants.dart';
import '../features/data_providers.dart';
import 'token_storage.dart';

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
      if (user.isEmpty || password.isEmpty) throw Exception('Enter your details');
      return 'demo-token'; // demo mode: any non-empty details work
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
