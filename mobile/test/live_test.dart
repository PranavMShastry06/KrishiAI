import 'package:krishi_ai/l10n/app_localizations.dart';

import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart' show Scrollable;

import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/main.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:image_picker/image_picker.dart';

void main() {
  const url = String.fromEnvironment('KRISHI_URL');
  const path = String.fromEnvironment('KRISHI_PHOTO');
  for (final locale in AppLocalizations.supportedLocales) {
    testWidgets(
      '[$locale] Real maize upload through Flutter gallery workflow',
      (tester) async {
        final t = await AppLocalizations.delegate.load(locale);
        final original = HttpOverrides.current;
        HttpOverrides.global = null;
        addTearDown(() {
          HttpOverrides.global = original;
        });
        SharedPreferences.setMockInitialValues({
          'server': url,
          'lang': locale.languageCode,
        });
        await tester.pumpWidget(
          Krishi(
            await SharedPreferences.getInstance(),
            pick: (source) async => XFile(path),
          ),
        );
        await tester.pumpAndSettle();
        for (final label in [t.crop, t.maize]) {
          await tester.tap(find.text(label));
          await tester.pumpAndSettle();
        }
        await tester.ensureVisible(find.text(t.gallery));
        await tester.runAsync(() async {
          await tester.tap(find.text(t.gallery));
          for (var i = 0; i < 120; i++) {
            await Future<void>.delayed(const Duration(milliseconds: 250));
            await tester.pump();
            if (find.text(t.report).evaluate().isNotEmpty) break;
          }
        });
        await tester.pumpAndSettle();
        expect(find.textContaining(t.armyworm), findsOneWidget);
        expect(find.textContaining(t.score), findsOneWidget);
        expect(find.text('Grad-CAM'), findsOneWidget);
        const channel = MethodChannel('krishi/reports');
        final messenger = tester.binding.defaultBinaryMessenger;
        String? saved;
        messenger.setMockMethodCallHandler(channel, (call) async {
          expect(call.method, 'save');
          saved = call.arguments['text'];
          return true;
        });
        addTearDown(() => messenger.setMockMethodCallHandler(channel, null));
        await tester.scrollUntilVisible(
          find.text(t.save).hitTestable(),
          100,
          scrollable: find.byType(Scrollable).first,
        );
        await tester.tap(find.text(t.save));
        await tester.pumpAndSettle();
        expect(saved, contains(t.armyworm));
        expect(saved, contains(t.score));
      },
      skip: url.isEmpty || path.isEmpty,
    );
  }
}
