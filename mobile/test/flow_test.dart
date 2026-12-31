import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/main.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  test('Every selectable language maps to a unique API language', () {
    expect(apiLanguages.keys.toSet(), names.keys.toSet());
    expect(apiLanguages.values.toSet(), hasLength(names.length));
    expect(apiLanguages['ta'], 'Tamil');
    expect(apiLanguages['te'], 'Telugu');
  });
  test('Restore supported regional tags and ignore broken language values', () {
    expect(supportedLanguage('KN-in'), 'kn');
    expect(supportedLanguage(' hi_IN '), 'hi');
    for (final tag in ['', null, 42, 'unsupported']) {
      expect(supportedLanguage(tag), isNull);
    }
  });
  testWidgets('A malformed saved locale does not block the dashboard', (
    tester,
  ) async {
    SharedPreferences.setMockInitialValues({'lang': 42});
    await tester.pumpWidget(Krishi(await SharedPreferences.getInstance()));
    await tester.pumpAndSettle();
    expect(find.text('Choose crop'), findsOneWidget);
  });
  for (final words in const [
    [
      "English",
      "Get started",
      "Choose crop",
      "Rice",
      "Maize",
      "Tea",
      "Soybean",
      "Camera",
      "Gallery",
    ],
    [
      "ಕನ್ನಡ",
      "ಪ್ರಾರಂಭಿಸಿ",
      "ಬೆಳೆ ಆಯ್ಕೆ",
      "ಭತ್ತ",
      "ಮೆಕ್ಕೆಜೋಳ",
      "ಚಹಾ",
      "ಸೋಯಾಬೀನ್",
      "ಕ್ಯಾಮೆರಾ",
      "ಚಿತ್ರಗಳು",
    ],
    [
      "हिन्दी",
      "शुरू करें",
      "फसल चुनें",
      "धान",
      "मक्का",
      "चाय",
      "सोयाबीन",
      "कैमरा",
      "गैलरी",
    ],
    [
      "తెలుగు",
      "ప్రారంభించండి",
      "పంట ఎంచుకోండి",
      "వరి",
      "మొక్కజొన్న",
      "తేయాకు",
      "సోయాబీన్",
      "కెమెరా",
      "గ్యాలరీ",
    ],
    [
      "தமிழ்",
      "தொடங்கவும்",
      "பயிரைத் தேர்ந்தெடுக்கவும்",
      "நெல்",
      "மக்காச்சோளம்",
      "தேயிலை",
      "சோயா",
      "கேமரா",
      "படங்கள்",
    ],
    [
      "മലയാളം",
      "തുടങ്ങുക",
      "വിള തിരഞ്ഞെടുക്കുക",
      "നെല്ല്",
      "ചോളം",
      "തേയില",
      "സോയാബീൻ",
      "ക്യാമറ",
      "ചിത്രങ്ങൾ",
    ],
  ]) {
    testWidgets('Capture in ${words.first}', (tester) async {
      SharedPreferences.setMockInitialValues({});
      await tester.pumpWidget(Krishi(await SharedPreferences.getInstance()));
      await tester.pumpAndSettle();
      for (final title in words.take(3)) {
        await tester.ensureVisible(find.text(title));
        await tester.tap(find.text(title));
        await tester.pumpAndSettle();
      }
      for (final name in words.sublist(3, 7)) {
        expect(find.text(name), findsOneWidget);
      }
      await tester.tap(find.text(words[3]));
      await tester.pumpAndSettle();
      expect(find.text(words[7]), findsOneWidget);
      expect(find.text(words[8]), findsOneWidget);
    });
  }
}
