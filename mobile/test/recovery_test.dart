import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/forecast.dart';
import 'package:krishi_ai/main.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  final valid = {
    'current': {
      'time': '09:00',
      'temperature_2m': 21,
      'relative_humidity_2m': 71,
      'precipitation': 0,
      'wind_speed_10m': 4,
    },
    'daily': {
      'time': List.generate(7, (i) => 'day $i'),
      for (final key in [
        'temperature_2m_min',
        'temperature_2m_max',
        'precipitation_sum',
      ])
        key: List.filled(7, 1),
    },
  };
  test(
    'Broken response never replaces a good forecast or crosses locations',
    () async {
      final cache = ForecastCache();
      final start = DateTime(2026, 12, 30, 9);
      final later = start.add(const Duration(minutes: 16));
      await cache.read('farm', start, () async => valid);
      final old = await cache.read('farm', later, () async => []);
      expect(old.stale, isTrue);
      expect(old.data, valid);
      await expectLater(
        cache.read('other', later, () async => {}),
        throwsFormatException,
      );
      await expectLater(
        cache.read(
          'farm',
          start.add(const Duration(hours: 2)),
          () async => throw Exception('offline'),
        ),
        throwsException,
      );
    },
  );
  test('Invalid observations fall back to the same farm', () async {
    final start = DateTime(2026, 12, 31, 10);
    final cache = ForecastCache();
    await cache.read('farm', start, () async => valid);
    for (final bad in [
      {'relative_humidity_2m': 101},
      {'temperature_2m': double.nan},
      {'wind_speed_10m': -3},
      {'precipitation': -1},
    ]) {
      final result = await cache.read(
        'farm',
        start.add(const Duration(minutes: 16)),
        () async => {
          ...valid,
          'current': {...valid['current'] as Map, ...bad},
        },
      );
      expect(result.stale, isTrue);
      expect(cache.timestamp, start);
    }
  });
  test('Invalid last day rejects the entire week', () async {
    for (final key in ['temperature_2m_max', 'precipitation_sum']) {
      final week = List.filled(7, 1)..last = -1;
      await expectLater(
        ForecastCache().read(
          'farm',
          DateTime(2026),
          () async => {
            ...valid,
            'daily': {...valid['daily'] as Map, key: week},
          },
        ),
        throwsFormatException,
      );
    }
  });
  test('Cache follows the newest request even if it finishes first', () async {
    final cache = ForecastCache();
    final first = Completer<Map>();
    final now = DateTime(2026);
    final pending = cache.read('old', now, () => first.future);
    await cache.read('new', now, () async => valid);
    first.complete(valid);
    await pending;
    expect(
      (await cache.read('new', now, () async => fail('new farm evicted'))).data,
      valid,
    );
  });
  test(
    'Explicit refresh bypasses cache without discarding a usable forecast',
    () async {
      final cache = ForecastCache();
      final now = DateTime(2026, 12, 31, 12);
      await cache.read('farm', now, () async => valid);
      final next = now.add(const Duration(minutes: 1));
      final offline = await cache.read(
        'farm',
        next,
        () async => throw Exception('offline'),
        refresh: true,
      );
      expect(offline.stale, isTrue);
      expect(cache.timestamp, now);
      final updated = await cache.read(
        'farm',
        next,
        () async => valid,
        refresh: true,
      );
      expect(updated.stale, isFalse);
      expect(cache.timestamp, next);
      expect(
        (await cache.read(
          'farm',
          next,
          () async => fail('cache bypassed'),
        )).stale,
        isFalse,
      );
    },
  );
  test('No stale fallback after midnight or clock reversal', () async {
    final cache = ForecastCache();
    final start = DateTime(2026, 12, 30, 23, 55);
    await cache.read('farm', start, () async => valid);
    for (final minutes in [-1, 10]) {
      await expectLater(
        cache.read(
          'farm',
          start.add(Duration(minutes: minutes)),
          () async => null,
        ),
        throwsFormatException,
      );
    }
  });
  testWidgets('Microphone notice can be declined', (tester) async {
    SharedPreferences.setMockInitialValues({'lang': 'en'});
    final prefs = await SharedPreferences.getInstance();
    await tester.pumpWidget(Krishi(prefs));
    await tester.pumpAndSettle();
    await tester.tap(find.byIcon(Icons.mic_none));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Back'));
    await tester.pumpAndSettle();
    expect(prefs.containsKey('micNotice'), isFalse);
    expect(find.byIcon(Icons.mic_none), findsOneWidget);
  });
  testWidgets('Appearance controls persist and tea capture scope is clear', (
    tester,
  ) async {
    SharedPreferences.setMockInitialValues({'lang': 'en'});
    final prefs = await SharedPreferences.getInstance();
    await tester.pumpWidget(Krishi(prefs));
    await tester.pumpAndSettle();
    for (final label in ['Settings', 'Dark theme', 'Larger text']) {
      await tester.scrollUntilVisible(
        find.text(label).hitTestable(),
        100,
        scrollable: find.byType(Scrollable).first,
      );
      await tester.tap(find.text(label));
      await tester.pumpAndSettle();
    }
    expect(prefs.getBool('dark'), isTrue);
    expect(prefs.getBool('large'), isTrue);
    await tester.pageBack();
    await tester.pumpAndSettle();
    await tester.ensureVisible(find.text('Choose crop'));
    await tester.tap(find.text('Choose crop'));
    await tester.pumpAndSettle();
    expect(find.textContaining('Place one tea leaf'), findsOneWidget);
  });
}
