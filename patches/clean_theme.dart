import 'package:flutter/widgets.dart';
import 'package:prism_ui/color.dart';
import 'package:prism_ui/theme_data.dart';

/// Restrained, low-tint light & neutral dark overrides for FlClash.
///
/// Applied right after `seededColorScheme(...).toPureBlack(pureBlack)` in
/// `lib/providers/state/theme.dart` so every screen, card, sheet, and dialog
/// inherits the palette without patching individual views.
extension CleanThemeColorSchemeExt on ColorScheme {
  ColorScheme toCleanTheme() {
    if (brightness == Brightness.dark) {
      return _toCleanDark();
    }
    return _toCleanLight();
  }

  ColorScheme _toCleanLight() {
    const pureWhite = Color(0xFFFFFFFF);
    const pageGray = Color(0xFFF4F5F7);
    const lowGray = Color(0xFFF8F9FB);
    const blockGray = Color(0xFFECEEF2);
    const insetGray = Color(0xFFE4E7EC);
    const inkPrimary = Color(0xFF181C20);
    const inkSecondary = Color(0xFF5B6470);
    const borderSoft = Color(0xFFCBD2DA);
    const borderSubtle = Color(0xFFE5E8ED);

    final softPrimaryContainer = Color.alphaBlend(
      primary.withValues(alpha: 0.10),
      pureWhite,
    );
    final readableOnPrimaryContainer = Color.alphaBlend(
      inkPrimary.withValues(alpha: 0.16),
      primary,
    );

    return copyWith(
      primaryContainer: softPrimaryContainer,
      onPrimaryContainer: readableOnPrimaryContainer,
      secondary: const Color(0xFF475569),
      secondaryContainer: const Color(0xFFEDF1F7),
      onSecondaryContainer: const Color(0xFF27313F),
      tertiary: const Color(0xFF526071),
      tertiaryContainer: const Color(0xFFF0F2F5),
      onTertiaryContainer: const Color(0xFF333D4B),
      surface: pureWhite,
      surfaceBright: pureWhite,
      surfaceContainerLowest: pureWhite,
      surfaceContainerLow: lowGray,
      surfaceContainer: pageGray,
      surfaceContainerHigh: blockGray,
      surfaceContainerHighest: insetGray,
      onSurface: inkPrimary,
      onSurfaceVariant: inkSecondary,
      outline: borderSoft,
      outlineVariant: borderSubtle,
      shadow: const Color(0x14000000),
      scrim: const Color(0x33000000),
      inverseSurface: const Color(0xFF1F242B),
      onInverseSurface: const Color(0xFFF8FAFC),
      glyphFills: GlyphFills(
        (tone) => switch (tone) {
          GlyphTone.connection => (
            softPrimaryContainer,
            readableOnPrimaryContainer,
          ),
          GlyphTone.data ||
          GlyphTone.settings ||
          GlyphTone.system => const (Color(0xFFEEF1F5), Color(0xFF3B4554)),
        },
      ),
    );
  }

  ColorScheme _toCleanDark() {
    final isPureBlack = surface == Colors.black;
    final baseSurface = isPureBlack ? Colors.black : const Color(0xFF111316);
    final cardSurface = isPureBlack
        ? const Color(0xFF121417)
        : const Color(0xFF191D22);
    final blockSurface = isPureBlack
        ? const Color(0xFF1A1E24)
        : const Color(0xFF21262D);
    final insetSurface = isPureBlack
        ? const Color(0xFF232830)
        : const Color(0xFF2A3038);

    final softPrimaryContainer = Color.alphaBlend(
      primary.withValues(alpha: 0.18),
      cardSurface,
    );
    final readableOnPrimaryContainer = Color.alphaBlend(
      Colors.white.withValues(alpha: 0.84),
      primary,
    );

    return copyWith(
      primaryContainer: softPrimaryContainer,
      onPrimaryContainer: readableOnPrimaryContainer,
      secondaryContainer: const Color(0xFF222831),
      onSecondaryContainer: const Color(0xFFD6DEE8),
      tertiaryContainer: const Color(0xFF252B34),
      onTertiaryContainer: const Color(0xFFCBD5E1),
      surface: baseSurface,
      surfaceBright: blockSurface,
      surfaceContainerLowest: baseSurface,
      surfaceContainerLow: isPureBlack
          ? const Color(0xFF0C0E11)
          : const Color(0xFF15181C),
      surfaceContainer: cardSurface,
      surfaceContainerHigh: blockSurface,
      surfaceContainerHighest: insetSurface,
      onSurface: const Color(0xFFECEFF4),
      onSurfaceVariant: const Color(0xFF9AA4B2),
      outline: const Color(0xFF3D4550),
      outlineVariant: const Color(0xFF272D35),
      glyphFills: GlyphFills(
        (tone) => switch (tone) {
          GlyphTone.connection => (
            softPrimaryContainer,
            readableOnPrimaryContainer,
          ),
          GlyphTone.data ||
          GlyphTone.settings ||
          GlyphTone.system => const (Color(0xFF232932), Color(0xFFC8D1DC)),
        },
      ),
    );
  }
}
