import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart' show Scrollable;
import 'package:flutter_test/flutter_test.dart';
import 'package:image_picker/image_picker.dart';
import 'package:krishi_ai/main.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  test('Each regional catalog has every English key and a value', () {
    Map read(String code) =>
        jsonDecode(File('lib/l10n/app_$code.arb').readAsStringSync());
    for (final code in names.keys) {
      final catalog = read(code);
      expect(catalog.keys.toSet(), read('en').keys.toSet());
      expect(
        catalog.values.every((value) => value.toString().trim().isNotEmpty),
        isTrue,
      );
    }
  });

  testWidgets(
    'Device preview, abstention, comparison and delete require no server',
    (tester) async {
      SharedPreferences.setMockInitialValues({'lang': 'en'});
      const channel = MethodChannel('krishi/field');
      final messenger = tester.binding.defaultBinaryMessenger;
      final rows = [
        for (final id in ['current', 'older'])
          jsonEncode({
            'id': id,
            'crop': 'rice',
            'status': 'uncertain',
            'created_at': '2026-12-26',
          }),
      ];
      final calls = <String>[];
      messenger.setMockMethodCallHandler(channel, (call) async {
        calls.add(call.method);
        switch (call.method) {
          case 'scan':
            expect(call.arguments['crop'], 'rice');
            return rows.first;
          case 'history':
            return rows;
          case 'delete':
            expect(call.arguments['id'], 'current');
            rows.removeAt(0);
            return true;
          default:
            throw UnsupportedError(call.method);
        }
      });
      addTearDown(() => messenger.setMockMethodCallHandler(channel, null));
      await tester.pumpWidget(
        Krishi(
          await SharedPreferences.getInstance(),
          pick: (_) async => XFile('missing.jpg'),
        ),
      );
      await tester.pumpAndSettle();
      Future<void> tap(String label) async {
        final button = find.text(label);
        await tester.scrollUntilVisible(
          button,
          180,
          scrollable: find.byType(Scrollable).first,
        );
        await tester.pumpAndSettle();
        await Scrollable.ensureVisible(tester.element(button), alignment: 0.5);
        await tester.pumpAndSettle();
        expect(button.hitTestable(), findsOneWidget);
        await tester.tap(button);
        await tester.pumpAndSettle();
      }

      for (final label in ['Choose crop', 'Rice', 'Gallery', 'Analyse photo']) {
        await tap(label);
      }
      expect(find.textContaining('Uncertain.'), findsOneWidget);
      expect(find.text('Grad-CAM'), findsNothing);
      await tap('Compare');
      expect(find.textContaining('#older'), findsOneWidget);
      await tester.pageBack();
      await tester.pumpAndSettle();
      await tap('Delete');
      await tap('Delete');
      expect(find.textContaining('#older'), findsOneWidget);
      expect(calls, ['scan', 'history', 'delete', 'history']);
    },
  );
}
