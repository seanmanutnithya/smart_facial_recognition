import 'package:flutter/material.dart';
import '../core/theme/app_theme.dart';
import '../core/utils/responsive.dart';

/// Title + subtitle + action buttons on top, content below. Shows a back
/// arrow automatically when the page was pushed.
class PageScaffold extends StatelessWidget {
  const PageScaffold({
    super.key,
    required this.title,
    this.subtitle = '',
    this.actions = const [],
    required this.child,
  });
  final String title, subtitle;
  final List<Widget> actions;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final pad = isDesktop(context) ? 32.0 : 20.0;
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: EdgeInsets.all(pad),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(children: [
              if (Navigator.of(context).canPop())
                IconButton(
                    tooltip: 'Back',
                    onPressed: () => Navigator.of(context).maybePop(),
                    icon: const Icon(Icons.arrow_back)),
              Expanded(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(title,
                      style: Theme.of(context).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w700)),
                  if (subtitle.isNotEmpty)
                    Text(subtitle, style: const TextStyle(color: AppColors.muted)),
                ]),
              ),
              for (final a in actions) Padding(padding: const EdgeInsets.only(left: 12), child: a),
            ]),
            const SizedBox(height: 20),
            Expanded(child: child),
          ]),
        ),
      ),
    );
  }
}
