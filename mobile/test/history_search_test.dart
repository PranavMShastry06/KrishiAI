import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart' show TextFormField;
import 'package:shared_preferences/shared_preferences.dart';
import 'package:krishi_ai/main.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/history_search.dart';

void main() {
  testWidgets('History distinguishes no filter matches from no saved scans', (
    tester,
  ) async {
    SharedPreferences.setMockInitialValues({'lang': 'en'});
    const channel = MethodChannel('krishi/field');
    final messenger = tester.binding.defaultBinaryMessenger;
    messenger.setMockMethodCallHandler(
      channel,
      (call) async => [
        jsonEncode({
          'id': 'example',
          'crop': 'maize',
          'created_at': '2026-12-31',
          'status': 'uncertain',
        }),
      ],
    );
    addTearDown(() => messenger.setMockMethodCallHandler(channel, null));
    await tester.pumpWidget(Krishi(await SharedPreferences.getInstance()));
    await tester.pumpAndSettle();
    await tester.tap(find.text('My farm'));
    await tester.pumpAndSettle();
    expect(find.text('Search saved scans'), findsOneWidget);
    await tester.enterText(find.byType(TextFormField), 'nothing');
    await tester.pumpAndSettle();
    expect(find.text('No scans match these filters.'), findsOneWidget);
    expect(find.text('No records'), findsNothing);
    await tester.tap(find.text('Rice'));
    await tester.pumpAndSettle();
    await tester.tap(find.byTooltip('Clear search and filters'));
    await tester.pumpAndSettle();
    expect(find.textContaining('#example'), findsOneWidget);
    expect(find.byTooltip('Clear search and filters'), findsNothing);
  });
  test('Search combines localized terms, dates and identifiers without indexing private fields', () {
    final scans = [
      {
        'id': 1,
        'crop': 'tea',
        'created_at': '2026-12-31',
        'status': 'completed',
        'photo': 'private.jpg',
      },
      {'id': 2, 'crop': 'tea', 'status': 'uncertain'},
      {'id': 3, 'crop': 'maize', 'status': 'completed'},
    ];
    List<Map> results(String query, {String? crop}) => historyMatches(
      scans,
      crop,
      query,
      (c) => c == 'tea' ? 'ಚಹಾ' : c,
      (_) => 'Tea mosquito bug',
    );
    expect(results('  BUG  #1 ಚಹಾ 2026 '), [scans.first]);
    expect(results('mosquito', crop: 'tea'), [scans.first]);
    expect(results('private'), isEmpty);
    expect(results('tea', crop: 'tea'), scans.take(2));
    expect(results('#2 BUG'), isEmpty);
    expect(results(''), scans);
  });
}
