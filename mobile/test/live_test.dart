import 'package:krishi_ai/l10n/app_localizations.dart';

import 'dart:io';

import 'package:material_ui/material_ui.dart' show Icons;

import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart' show Scrollable, Locale;

import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/main.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:image_picker/image_picker.dart';

void main() {
  const url = String.fromEnvironment('KRISHI_URL');
  const path = String.fromEnvironment('KRISHI_PHOTO');
  const fixtures = String.fromEnvironment('KRISHI_FIXTURES');
  for (final (locale, scenario) in [
    for (final loc in AppLocalizations.supportedLocales) (loc, 'maize'),
    for (final loc in AppLocalizations.supportedLocales) (loc, 'tea'),
    for (final loc in AppLocalizations.supportedLocales) (loc, 'soybean'),
    for (final key in ['rice', 'blank', 'invalid']) (const Locale('en'), key),
  ]) {
    testWidgets('[$locale] Real $scenario upload through Flutter', (
      tester,
    ) async {
      final t = await AppLocalizations.delegate.load(locale);
      final (crop, expected) = switch (scenario) {
        'rice' => (t.rice, t.borer),
        'soybean' => (t.soybean, t.caterpillar),
        'tea' => (t.tea, t.teaBug),
        'blank' => (t.maize, t.uncertain),
        'invalid' => (t.maize, t.invalidPhoto),
        _ => (t.maize, t.armyworm),
      };
      final photo = scenario == 'maize' ? path : '$fixtures/$scenario.jpg';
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
          pick: (source) async => XFile(photo),
        ),
      );
      await tester.pumpAndSettle();
      for (final label in [t.crop, crop]) {
        await tester.tap(find.text(label));
        await tester.pumpAndSettle();
      }
      final button = scenario == 'rice' ? t.camera : t.gallery;
      await tester.ensureVisible(find.text(button));
      await tester.runAsync(() async {
        await tester.tap(find.text(button));
        for (var i = 0; i < 120; i++) {
          await Future<void>.delayed(const Duration(milliseconds: 250));
          await tester.pump();
          if (find.text(t.report).evaluate().isNotEmpty ||
              find.text(t.invalidPhoto).evaluate().isNotEmpty) {
            break;
          }
        }
      });
      await tester.pumpAndSettle();
      expect(find.textContaining(expected), findsOneWidget);
      if (['invalid', 'blank'].contains(scenario)) {
        expect(find.textContaining(t.score), findsNothing);
        expect(find.text('Grad-CAM'), findsNothing);
        return;
      }
      expect(find.text(t.confidenceLabel), findsOneWidget);
      expect(find.textContaining('%'), findsOneWidget);
      if (scenario == 'soybean') {
        expect(find.textContaining(t.soyWarning), findsOneWidget);
      }
      if (scenario == 'tea') {
        expect(find.textContaining(t.checkTea), findsOneWidget);
        expect(find.textContaining(t.probable), findsOneWidget);
      }
      expect(find.textContaining(t.advice), findsOneWidget);
      expect(find.text('Grad-CAM'), findsNothing);
      await tester.scrollUntilVisible(
        find.text(t.details).hitTestable(),
        100,
        scrollable: find.byType(Scrollable).first,
      );
      await tester.tap(find.text(t.details));
      await tester.pumpAndSettle();
      expect(find.textContaining(t.score), findsOneWidget);
      // Longer translations can place this row beyond the ListView cache.
      await tester.scrollUntilVisible(
        find.text('Grad-CAM').hitTestable(),
        100,
        scrollable: find.byType(Scrollable).first,
      );
      expect(find.text('Grad-CAM'), findsOneWidget);
      const channel = MethodChannel('krishi/reports');
      final messenger = tester.binding.defaultBinaryMessenger;
      const speech = MethodChannel('flutter_tts');
      String? spoken;
      messenger.setMockMethodCallHandler(speech, (call) async {
        if (call.method == 'speak') spoken = call.arguments.toString();
        return 1;
      });
      addTearDown(() => messenger.setMockMethodCallHandler(speech, null));
      final audio = find.byIcon(Icons.volume_up_outlined);
      await tester.scrollUntilVisible(
        audio.hitTestable(),
        -100,
        scrollable: find.byType(Scrollable).first,
      );
      await tester.tap(audio);
      await tester.pumpAndSettle();
      expect(spoken, contains(expected));
      expect(spoken, contains(t.treatment));
      expect(spoken, contains(t.ipmHold));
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
      expect(saved, contains(expected));
      expect(saved, contains(t.score));
      const share = MethodChannel('dev.fluttercommunity.plus/share');
      String? shared;
      messenger.setMockMethodCallHandler(share, (call) async {
        shared = call.arguments['text'];
        return null;
      });
      addTearDown(() => messenger.setMockMethodCallHandler(share, null));
      await tester.scrollUntilVisible(
        find.text(t.share).hitTestable(),
        100,
        scrollable: find.byType(Scrollable).first,
      );
      await tester.tap(find.text(t.share));
      await tester.pumpAndSettle();
      expect(shared, saved);
      await tester.binding.handlePopRoute();
      await tester.pumpAndSettle();
      await tester.scrollUntilVisible(
        find.text(t.history).hitTestable(),
        100,
        scrollable: find.byType(Scrollable).first,
      );
      final id = RegExp(r'#\d+').firstMatch(saved!)!.group(0)!;
      await tester.runAsync(() async {
        await tester.tap(find.text(t.history));
        for (var i = 0; i < 80; i++) {
          await Future<void>.delayed(const Duration(milliseconds: 100));
          await tester.pump();
          if (find.textContaining(id).evaluate().isNotEmpty) break;
        }
      });
      await tester.pumpAndSettle();
      await tester.tap(find.textContaining(id).first);
      await tester.pumpAndSettle();
      expect(find.text(expected), findsOneWidget);
      await tester.scrollUntilVisible(
        find.text(t.treatment).hitTestable(),
        100,
        scrollable: find.byType(Scrollable).first,
      );
      await tester.pumpAndSettle();
      expect(find.text("${t.probable} · $expected"), findsOneWidget);
    }, skip: url.isEmpty || path.isEmpty);
  }
}
