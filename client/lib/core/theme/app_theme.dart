import 'package:flutter/material.dart';

/// Light grey + white + black, with orange highlights.
class AppColors {
  static const bg = Color(0xFFF3F3F3); // page background
  static const surface = Color(0xFFFFFFFF); // cards
  static const panel = Color(0xFFF6F6F6); // inner grey panels, table header
  static const sidebar = Color(0xFFBDBDBD); // outlines of empty slots
  static const tile = Color(0xFFE8E8E8); // avatars
  static const ink = Color(0xFF111111); // text, black buttons
  static const muted = Color(0xFF6B6B6B); // secondary text
  static const border = Color(0xFFE6E6E6);
  static const accent = Color(0xFF111111); // primary buttons (black)
  static const orange = Color(0xFFF26A2E); // highlights, charts
  static const orangeDark = Color(0xFFE8531C);
}

OutlineInputBorder _outline(Color color, [double width = 1]) => OutlineInputBorder(
      borderRadius: BorderRadius.circular(16),
      borderSide: BorderSide(color: color, width: width),
    );

ThemeData buildTheme() {
  final scheme = ColorScheme.fromSeed(seedColor: AppColors.orange).copyWith(
    primary: AppColors.accent,
    onPrimary: Colors.white,
    surface: AppColors.surface,
    onSurface: AppColors.ink,
    // Neutral surfaces: dialogs, menus and pickers use these (no orange tint).
    surfaceContainerLowest: AppColors.surface,
    surfaceContainerLow: AppColors.surface,
    surfaceContainer: AppColors.surface,
    surfaceContainerHigh: AppColors.surface,
    surfaceContainerHighest: AppColors.tile,
    outline: const Color(0xFF9A9A9A),
  );
  final shape = RoundedRectangleBorder(borderRadius: BorderRadius.circular(16));
  return ThemeData(
    useMaterial3: true,
    scaffoldBackgroundColor: AppColors.bg,
    colorScheme: scheme,
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: AppColors.surface,
      // One shape for every field (text fields and dropdowns).
      border: _outline(AppColors.border),
      enabledBorder: _outline(const Color(0xFFCFCFCF)),
      focusedBorder: _outline(AppColors.ink, 1.5),
    ),
    dialogTheme: DialogThemeData(
      backgroundColor: AppColors.surface,
      surfaceTintColor: Colors.transparent,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(22)),
    ),
    popupMenuTheme: const PopupMenuThemeData(
      color: AppColors.surface,
      surfaceTintColor: Colors.transparent,
    ),
    datePickerTheme: const DatePickerThemeData(
      backgroundColor: AppColors.surface,
      surfaceTintColor: Colors.transparent,
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(minimumSize: const Size(88, 48), shape: shape),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        minimumSize: const Size(88, 48),
        shape: shape,
        backgroundColor: AppColors.panel,
        foregroundColor: AppColors.ink,
        side: const BorderSide(color: AppColors.border),
      ),
    ),
    chipTheme: ChipThemeData(
      backgroundColor: AppColors.surface,
      selectedColor: AppColors.ink,
      side: const BorderSide(color: AppColors.border),
      shape: const StadiumBorder(),
      labelStyle: const TextStyle(color: AppColors.ink, fontWeight: FontWeight.w600),
      secondaryLabelStyle: const TextStyle(color: Colors.white, fontWeight: FontWeight.w600),
      checkmarkColor: Colors.white,
    ),
    segmentedButtonTheme: SegmentedButtonThemeData(
      style: ButtonStyle(
        backgroundColor: WidgetStateProperty.resolveWith(
            (s) => s.contains(WidgetState.selected) ? AppColors.ink : AppColors.surface),
        foregroundColor: WidgetStateProperty.resolveWith(
            (s) => s.contains(WidgetState.selected) ? Colors.white : AppColors.ink),
      ),
    ),
    navigationBarTheme: const NavigationBarThemeData(
      backgroundColor: AppColors.surface,
      indicatorColor: AppColors.tile,
      labelBehavior: NavigationDestinationLabelBehavior.onlyShowSelected,
    ),
  );
}
