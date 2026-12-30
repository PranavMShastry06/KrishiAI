import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/main.dart';
import 'package:krishi_ai/l10n/app_localizations.dart';
import 'package:image_picker/image_picker.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:material_ui/material_ui.dart' show ValueKey, Size, Scrollable;

void main() {
  for (final locale in AppLocalizations.supportedLocales) {
    testWidgets('Photo first and member scope in ${locale.languageCode}', (
      tester,
    ) async {
      final t = await AppLocalizations.delegate.load(locale);
      tester.view.physicalSize = const Size(360, 740);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      SharedPreferences.setMockInitialValues({
        '1.lang': locale.languageCode,
        '1.large': true,
        '1.dark': true,
        '2.lang': locale.languageCode,
        'offline': false,
        'server': 'http://127.0.0.1:8000',
      });
      final prefs = await SharedPreferences.getInstance();
      const channel = MethodChannel('krishi/field');
      final ids = <int>[];
      final messenger = tester.binding.defaultBinaryMessenger;
      messenger.setMockMethodCallHandler(channel, (call) async {
        final id = call.arguments['owner'] as int;
        ids.add(id);
        if (call.method == 'history') return <String>[];
        expect(call.method, 'scan');
        expect(call.arguments['crop'], 'rice');
        return jsonEncode({
          'id': 'fixture',
          'crop': 'rice',
          'status': 'uncertain',
        });
      });
      addTearDown(() => messenger.setMockMethodCallHandler(channel, null));
      Future<void> tap(String text) async {
        await tester.scrollUntilVisible(
          find.text(text).hitTestable(),
          100,
          scrollable: find.byType(Scrollable).first,
        );
        await tester.pumpAndSettle();
        await tester.tap(find.text(text));
        await tester.pumpAndSettle();
      }

      for (final id in [1, 2]) {
        await tester.pumpWidget(
          Krishi(
            prefs,
            key: ValueKey(id),
            member: (id: id, name: 'QA'),
            pick: (_) async => XFile('fixture.jpg'),
          ),
        );
        await tester.pumpAndSettle();
        expect(find.text(t.onDevice), findsOneWidget);
        await tap(t.gallery);
        expect(ids.length, id - 1);
        await tap(t.rice);
        await tap(t.analysePhoto);
        expect(find.textContaining(t.uncertain), findsOneWidget);
      }
      expect(ids, [1, 2]);
    });
  }
}
