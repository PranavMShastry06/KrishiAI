import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:krishi_ai/main.dart';
import 'package:krishi_ai/service_map.dart';
import 'package:krishi_ai/l10n/app_localizations.dart';

void main() {
  testWidgets('Map safely handles refreshed and empty search results', (
    tester,
  ) async {
    final shops = [
      for (final name in ['First', 'Second'])
        {
          'tags': {'name': name},
          'distance': 500.0,
          'bearing': 90.0,
        },
    ];
    Future<void> render(List rows) async {
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: ServiceMap(
              places: rows,
              radius: 5,
              fallback: 'Shop',
              navigate: (_) {},
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
    }

    await render(shops);
    await tester.tap(find.byTooltip('Next shop'));
    await tester.pumpAndSettle();
    expect(find.text('Second'), findsOneWidget);
    await render(shops.take(1).toList());
    expect(find.text('First'), findsOneWidget);
    await render([]);
    expect(find.byTooltip('Next shop'), findsNothing);
  });
  test("Prefer Indian speech locales and decline absent languages", () {
    expect(preferredSpeechLocale("en", ["en_US", "en-IN"]), "en-IN");
    expect(preferredSpeechLocale("kn", ["hi-IN", "kn_IN"]), "kn_IN");
    expect(preferredSpeechLocale("te", ["ta-IN"]), isNull);
  });
  test(
    'Weather codes distinguish clear, overcast, thunder and missing data',
    () {
      expect(weatherSymbol(0), '☀️');
      expect(weatherSymbol(3), '☁️');
      expect(weatherSymbol(95), '⛈️');
      expect(weatherSymbol(null), isEmpty);
    },
  );

  test(
    'Speech commands tolerate punctuation and retain regional scripts',
    () async {
      expect(speechKey('Hey Krishi,   OPEN CAMERA!'), 'open camera');
      for (final locale in AppLocalizations.supportedLocales) {
        final t = await AppLocalizations.delegate.load(locale);
        final actions = [
          t.tea,
          t.maize,
          t.rice,
          t.soybean,
          t.openGallery,
          t.listenResult,
          t.treatment,
          t.findShops,
          t.voiceScan,
          t.voiceCamera,
          t.voicePhoto,
          t.voiceAnalyse,
          t.voiceExplain,
          t.voiceAdvice,
          t.voiceWeather,
          t.voiceShops,
          t.voiceHistory,
          t.voiceLanguage,
          t.voiceBack,
          t.voiceCrop,
        ];
        expect(actions.map(speechKey).toSet(), hasLength(actions.length));
        for (final action in actions) {
          expect(speechKey('$action।'), speechKey(action));
          expect(speechKey('Hey Crop Sentry, $action!'), speechKey(action));
        }
      }
    },
  );

  testWidgets(
    'North-up service markers select the matching navigation destination',
    (tester) async {
      Map? chosen;
      final points = [
        {
          'tags': {'name': 'A'},
          'distance': 2500.0,
          'bearing': 0.0,
        },
        {
          'tags': {'name': 'B'},
          'distance': 3000.0,
          'bearing': 90.0,
        },
      ];
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: SizedBox(
              width: 320,
              child: ServiceMap(
                places: points,
                radius: 5,
                fallback: 'Service',
                navigate: (row) => chosen = row,
              ),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      for (final action in ['Previous shop', 'Next shop', 'Reset map view']) {
        expect(find.byTooltip(action), findsOneWidget);
      }
      // The map surface stays pale under either application theme.
      expect(
        tester.widget<Text>(find.text('5 km')).style?.color,
        const Color(0xff164532),
      );
      final a = find.byKey(const ValueKey('place-0')),
          b = find.byKey(const ValueKey('place-1'));
      expect(tester.getCenter(a).dy, lessThan(tester.getCenter(b).dy));
      expect(tester.getCenter(a).dx, lessThan(tester.getCenter(b).dx));
      await tester.tap(b);
      await tester.pumpAndSettle();
      await tester.tap(find.text('B'));
      expect(chosen, same(points.last));
      await tester.tap(find.byIcon(Icons.chevron_right));
      await tester.pumpAndSettle();
      expect(find.text('A'), findsOneWidget);
    },
  );
}
