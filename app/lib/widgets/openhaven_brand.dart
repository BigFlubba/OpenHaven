import 'package:flutter/material.dart';

/// Theme-aware OpenHaven brand mark backed by the shared project assets.
class OpenHavenMark extends StatelessWidget {
  const OpenHavenMark({
    super.key,
    this.size = 88,
    this.brightness,
    this.semanticLabel = 'OpenHaven',
  });

  final double size;
  final Brightness? brightness;
  final String? semanticLabel;

  @override
  Widget build(BuildContext context) {
    final Brightness resolvedBrightness =
        brightness ?? Theme.of(context).brightness;
    final String asset = resolvedBrightness == Brightness.dark
        ? 'assets/branding/openhaven-icon-dark.png'
        : 'assets/branding/openhaven-icon.png';

    return Image.asset(
      asset,
      width: size,
      height: size,
      fit: BoxFit.contain,
      filterQuality: FilterQuality.high,
      semanticLabel: semanticLabel,
    );
  }
}
