import 'package:material_ui/material_ui.dart';

const forest = Color(0xff10251e),
    emerald = Color(0xff286344),
    ivory = Color(0xfff5f2e7),
    mint = Color(0xffa7e6ba),
    gold = Color(0xffd4aa55);

ThemeData harvest(bool dark) {
  final bg = dark ? forest : ivory;
  final surface = dark ? const Color(0xff1b372c) : Colors.white;
  final scheme =
      ColorScheme.fromSeed(
        seedColor: emerald,
        brightness: dark ? Brightness.dark : Brightness.light,
      ).copyWith(
        primary: dark ? mint : emerald,
        onPrimary: dark ? forest : Colors.white,
        surface: surface,
        onSurface: dark ? ivory : forest,
      );
  final shape = RoundedRectangleBorder(borderRadius: BorderRadius.circular(22));
  return ThemeData(
    colorScheme: scheme,
    scaffoldBackgroundColor: bg,
    appBarTheme: AppBarTheme(
      backgroundColor: bg,
      scrolledUnderElevation: 0,
      foregroundColor: scheme.onSurface,
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: surface,
      border: OutlineInputBorder(
        borderSide: BorderSide.none,
        borderRadius: BorderRadius.circular(16),
      ),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        minimumSize: const Size(48, 54),
        textStyle: const TextStyle(
          fontFamily: 'Roboto',
          fontWeight: FontWeight.w700,
          fontSize: 16,
        ),
      ),
    ),
    cardTheme: CardThemeData(
      color: surface,
      elevation: 0,
      shape: shape,
      margin: const EdgeInsets.symmetric(vertical: 5),
    ),
    listTileTheme: ListTileThemeData(
      iconColor: scheme.primary,
      shape: shape,
      titleTextStyle: TextStyle(
        fontFamily: 'Roboto',
        fontSize: 16,
        fontWeight: FontWeight.w600,
        color: scheme.onSurface,
      ),
    ),
  );
}

class HarvestBanner extends StatelessWidget {
  final String title, caption, button;
  final VoidCallback onTap;
  const HarvestBanner(
    this.title,
    this.caption,
    this.button,
    this.onTap, {
    super.key,
  });
  @override
  Widget build(BuildContext context) => ClipRRect(
    borderRadius: BorderRadius.circular(26),
    child: Stack(
      children: [
        Positioned.fill(
          child: Image.asset(
            'assets/field/rice.jpg',
            fit: BoxFit.cover,
            excludeFromSemantics: true,
          ),
        ),
        const Positioned.fill(
          child: DecoratedBox(
            decoration: BoxDecoration(
              gradient: LinearGradient(
                colors: [forest, Color(0xcb10251e), Color(0x3410251e)],
                stops: [0, .52, 1],
              ),
            ),
          ),
        ),
        Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                title,
                style: const TextStyle(
                  color: Colors.white,
                  fontWeight: FontWeight.w800,
                  fontSize: 28,
                  letterSpacing: -.7,
                ),
              ),
              const SizedBox(height: 6),
              FractionallySizedBox(
                widthFactor: .8,
                child: Text(
                  caption,
                  style: const TextStyle(
                    color: Colors.white,
                    fontSize: 15,
                    height: 1.35,
                  ),
                ),
              ),
              const SizedBox(height: 18),
              FilledButton.icon(
                onPressed: onTap,
                style: FilledButton.styleFrom(
                  backgroundColor: mint,
                  foregroundColor: forest,
                ),
                icon: const Icon(Icons.center_focus_strong),
                label: Text(button),
              ),
            ],
          ),
        ),
      ],
    ),
  );
}

class Brand extends StatelessWidget {
  const Brand({super.key});
  @override
  Widget build(BuildContext context) => const Row(
    mainAxisSize: MainAxisSize.min,
    children: [
      CircleAvatar(
        backgroundColor: emerald,
        radius: 18,
        child: Icon(Icons.spa_rounded, color: mint),
      ),
      SizedBox(width: 9),
      Flexible(
        child: Text(
          'CropSentry',
          style: TextStyle(
            fontSize: 21,
            fontWeight: FontWeight.w800,
            letterSpacing: -.6,
          ),
        ),
      ),
    ],
  );
}
