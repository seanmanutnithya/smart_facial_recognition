import 'package:flutter/material.dart';
import '../core/theme/app_theme.dart';
import '../core/utils/responsive.dart';

/// Big title + subtitle + action buttons on top, content below.
/// A back arrow appears automatically on pushed pages.
class PageScaffold extends StatelessWidget {
  const PageScaffold({
    super.key,
    required this.title,
    this.subtitle = '',
    this.eyebrow = '',
    this.actions = const [],
    required this.child,
  });
  final String title, subtitle, eyebrow;
  final List<Widget> actions;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final desktop = isDesktop(context);
    // Only pages pushed on top of the app shell get a back arrow.
    final showBack = ModalRoute.of(context)?.isFirst == false;
    final titleStyle = desktop
        ? Theme.of(context).textTheme.headlineMedium
        : Theme.of(context).textTheme.headlineSmall;
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: EdgeInsets.fromLTRB(desktop ? 24 : 20, desktop ? 8 : 12, desktop ? 24 : 20, 20),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(children: [
              if (showBack)
                IconButton(
                    tooltip: 'Back',
                    onPressed: () => Navigator.of(context).maybePop(),
                    icon: const Icon(Icons.arrow_back)),
              Expanded(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  if (eyebrow.isNotEmpty)
                    Text(eyebrow, style: const TextStyle(fontSize: 12, color: AppColors.muted)),
                  Text(title,
                      style: titleStyle?.copyWith(fontWeight: FontWeight.w700, color: AppColors.ink)),
                  if (subtitle.isNotEmpty)
                    Padding(
                      padding: const EdgeInsets.only(top: 4),
                      child: Text(subtitle, style: const TextStyle(color: AppColors.muted)),
                    ),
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
