import 'package:material_ui/material_ui.dart';
import 'package:flutter_dotenv/flutter_dotenv.dart';
import 'package:provider/provider.dart';
import 'providers/app_provider.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Load environment variables from client/.env before initializing API clients.
  await dotenv.load(fileName: '.env');

  runApp(
    ChangeNotifierProvider<AppProvider>(
      create: (_) => AppProvider.create(),
      child: const SmartFacialApp(),
    ),
  );
}

/// Root widget for the Smart Facial System client application.
class SmartFacialApp extends StatelessWidget {
  const SmartFacialApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Smart Facial System',
      debugShowCheckedModeBanner: false,
      home: const Scaffold(
        body: Center(
          child: Text('Smart Facial System Ready'),
        ),
      ),
    );
  }
}