import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart' show Scrollable, Semantics;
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
    'Offline IPM reaches narration and PDF without automatic chemicals',
    (tester) async {
      SharedPreferences.setMockInitialValues({'lang': 'en', 'dark': true});
      const channel = MethodChannel('krishi/field');
      const speech = MethodChannel('flutter_tts');
      final messenger = tester.binding.defaultBinaryMessenger;
      String? spoken, pdf;
      messenger.setMockMethodCallHandler(speech, (call) async {
        if (call.method == 'speak') spoken = call.arguments.toString();
        return 1;
      });
      messenger.setMockMethodCallHandler(channel, (call) async {
        switch (call.method) {
          case 'scan':
            return jsonEncode({
              'id': 'fixture',
              'crop': 'soybean',
              'pest': 'Caterpillar or semilooper',
              'damage_type': 'chewing',
              'status': 'completed',
              'confidence': .81,
            });
          case 'pdf':
            pdf = call.arguments['text'];
            return Uint8List.fromList(ascii.encode('%PDF-fixture'));
          case 'previewPdf':
            expect(call.arguments['bytes'], ascii.encode('%PDF-fixture'));
            return [
              base64Decode(
                'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=',
              ),
            ];

          default:
            throw UnsupportedError(call.method);
        }
      });
      addTearDown(() {
        messenger.setMockMethodCallHandler(speech, null);
        messenger.setMockMethodCallHandler(channel, null);
      });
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

      for (final label in [
        'Choose crop',
        'Soybean',
        'Gallery',
        'Analyse photo',
        'Listen to result',
        'PDF',
      ]) {
        await tap(label);
        if (label == 'Analyse photo') {
          expect(
            find.byWidgetPredicate(
              (w) =>
                  w is Semantics &&
                  w.properties.label == 'Model confidence' &&
                  w.properties.value == '81.0%' &&
                  w.excludeSemantics,
            ),
            findsOneWidget,
          );
        }
      }
      for (final output in [spoken, pdf]) {
        expect(output, contains('Recommended treatment'));
        expect(output, contains('ICAR-IISR'));
        expect(output, contains('No pesticide suggested'));
        expect(output, isNot(contains('Indoxacarb')));
      }
    },
  );

  for (final crop in ['Rice', 'Tea']) {
    testWidgets(
      '$crop device preview, abstention, comparison and delete require no server',
      (tester) async {
        SharedPreferences.setMockInitialValues({'lang': 'en'});
        const channel = MethodChannel('krishi/field');
        final messenger = tester.binding.defaultBinaryMessenger;
        final rows = [
          for (final id in ['current', 'older'])
            jsonEncode({
              'id': id,
              'crop': crop.toLowerCase(),
              'status': 'uncertain',
              'created_at': '2026-12-26',
            }),
        ];
        final calls = <String>[];
        const reports = MethodChannel('krishi/reports');
        bool saved = false;
        messenger.setMockMethodCallHandler(reports, (call) async {
          expect(call.method, 'save');
          expect(call.arguments['pdf'], ascii.encode('%PDF-fixture'));
          saved = true;
          return true;
        });
        addTearDown(() => messenger.setMockMethodCallHandler(reports, null));
        messenger.setMockMethodCallHandler(channel, (call) async {
          calls.add(call.method);
          switch (call.method) {
            case 'scan':
              expect(call.arguments['crop'], crop.toLowerCase());
              return rows.first;
            case 'history':
              return rows;
            case 'previewPdf':
              expect(call.arguments['bytes'], ascii.encode('%PDF-fixture'));
              return [
                base64Decode(
                  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=',
                ),
              ];
            case 'pdf':
              expect(call.arguments['text'], contains('#current'));
              expect(
                call.arguments['text'],
                isNot(contains('Recommended treatment')),
              );
              expect(call.arguments['text'], contains('Uncertain.'));
              if (crop == 'Tea') {
                expect(call.arguments['text'], contains('Place one tea leaf'));
              }
              expect(call.arguments['overlay'], isNull);
              return Uint8List.fromList(ascii.encode('%PDF-fixture'));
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
          await Scrollable.ensureVisible(
            tester.element(button),
            alignment: 0.5,
          );
          await tester.pumpAndSettle();
          expect(button.hitTestable(), findsOneWidget);
          await tester.tap(button);
          await tester.pumpAndSettle();
        }

        for (final label in ['Choose crop', crop, 'Gallery', 'Analyse photo']) {
          await tap(label);
        }
        expect(find.textContaining('Uncertain.'), findsOneWidget);
        expect(find.text('Grad-CAM'), findsNothing);
        // Reach the details tile so lazy report children have been built.
        await tester.scrollUntilVisible(
          find.text('Advanced details'),
          120,
          scrollable: find.byType(Scrollable).first,
        );
        await tester.pumpAndSettle();
        expect(find.text('Recommended treatment'), findsNothing);
        expect(find.text('Check an Indian label'), findsNothing);
        expect(find.text('Find farm shops'), findsOneWidget);
        await tap('PDF');
        await tap('Save');
        expect(saved, isTrue);
        await tester.pageBack();
        await tester.pumpAndSettle();
        await tap('Compare');
        expect(find.textContaining('#older'), findsOneWidget);
        await tester.pageBack();
        await tester.pumpAndSettle();
        await tap('Delete');
        await tap('Delete');
        expect(find.textContaining('#older'), findsOneWidget);
        expect(calls, [
          'scan',
          'pdf',
          'previewPdf',
          'history',
          'delete',
          'history',
        ]);
      },
    );
  }
}
