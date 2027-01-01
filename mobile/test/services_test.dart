import 'dart:convert';
import 'dart:async';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:krishi_ai/main.dart';
import 'package:material_ui/material_ui.dart' show Icons, ListTile, Semantics;
import 'package:shared_preferences/shared_preferences.dart';

Future<void> home(WidgetTester tester) async {
  SharedPreferences.setMockInitialValues({'lang': 'en'});
  await tester.pumpWidget(Krishi(await SharedPreferences.getInstance()));
  await tester.pumpAndSettle();
}

void main() {
  testWidgets('Busy pages announce the pending action while history loads', (
    tester,
  ) async {
    const field = MethodChannel('krishi/field');
    final messenger = tester.binding.defaultBinaryMessenger;
    final pending = Completer<List<String>>();
    messenger.setMockMethodCallHandler(field, (call) async => pending.future);
    addTearDown(() => messenger.setMockMethodCallHandler(field, null));
    await home(tester);
    await tester.tap(find.text('My farm'));
    await tester.pump();
    expect(
      find.ancestor(
        of: find.text('Scan history'),
        matching: find.byWidgetPredicate(
          (w) => w is Semantics && w.properties.liveRegion == true,
        ),
      ),
      findsOneWidget,
    );
    pending.complete([]);
    await tester.pumpAndSettle();
    expect(find.text('No records'), findsOneWidget);
  });
  testWidgets('Stalled language discovery times out and ignores late results', (
    tester,
  ) async {
    const channel = MethodChannel('plugin.csdcorp.com/speech_to_text');
    final messenger = tester.binding.defaultBinaryMessenger;
    final locales = Completer<List<String>>();
    bool started = false;
    messenger.setMockMethodCallHandler(channel, (call) async {
      if (call.method == 'locales') return locales.future;
      if (call.method == 'listen') started = true;
      return true;
    });
    addTearDown(() => messenger.setMockMethodCallHandler(channel, null));
    SharedPreferences.setMockInitialValues({'lang': 'en', 'micNotice': true});
    await tester.pumpWidget(Krishi(await SharedPreferences.getInstance()));
    await tester.pumpAndSettle();
    await tester.tap(find.byIcon(Icons.mic_none));
    await tester.pumpAndSettle();
    await tester.pump(const Duration(seconds: 31));
    await tester.pumpAndSettle();
    expect(find.byIcon(Icons.mic_none), findsOneWidget);
    locales.complete(['en_IN:English']);
    await tester.pumpAndSettle();
    expect(started, isFalse);
  });
  testWidgets('Forecast requests seven days and reuses the location cache', (
    tester,
  ) async {
    final messenger = tester.binding.defaultBinaryMessenger;
    for (final name in [
      'flutter.baseflow.com/geolocator',
      'flutter.baseflow.com/geolocator_android',
    ]) {
      final channel = MethodChannel(name);
      messenger.setMockMethodCallHandler(channel, (call) async {
        if (call.method == 'checkPermission') return 2;
        if (call.method == 'isLocationServiceEnabled') return true;
        return {'latitude': 12.97012, 'longitude': 77.59012};
      });
      addTearDown(() => messenger.setMockMethodCallHandler(channel, null));
    }
    await home(tester);
    final requests = <Uri>[];
    for (var i = 0; i < 2; i++) {
      final tile = tester.widget<ListTile>(
        find.widgetWithText(ListTile, 'Weather'),
      );
      http.runWithClient(
        () => tile.onTap!(),
        () => MockClient((req) async {
          requests.add(req.url);
          return http.Response(
            jsonEncode({
              'current': {
                'time': 'sample-time',
                'temperature_2m': 20,
                'relative_humidity_2m': 50,
                'precipitation': 0,
                'wind_speed_10m': 1,
              },
              'daily': {
                'time': List.generate(7, (i) => 'sample-day-$i'),
                'temperature_2m_min': List.filled(7, 18),
                'temperature_2m_max': List.filled(7, 23),
                'precipitation_sum': List.filled(7, 0),
              },
            }),
            200,
          );
        }),
      );
      await tester.pumpAndSettle();
      expect(find.textContaining('sample-day-6'), findsOneWidget);
      await tester.pageBack();
      await tester.pumpAndSettle();
    }
    expect(requests.single.host, 'api.open-meteo.com');
    expect(requests.single.queryParameters['forecast_days'], '7');
  });

  testWidgets('A final voice command opens crop selection', (tester) async {
    final messenger = tester.binding.defaultBinaryMessenger;
    const channel = MethodChannel('plugin.csdcorp.com/speech_to_text');
    messenger.setMockMethodCallHandler(channel, (call) async {
      if (call.method == 'locales') return ['en_IN:English'];
      return true;
    });
    addTearDown(() => messenger.setMockMethodCallHandler(channel, null));
    await home(tester);
    await tester.tap(find.byIcon(Icons.mic_none));
    await tester.pumpAndSettle();
    expect(find.textContaining('may send audio online'), findsOneWidget);
    await tester.tap(find.text('Speak a menu option').last);
    await tester.pumpAndSettle();
    for (final status in ['listening', 'notListening']) {
      await messenger.handlePlatformMessage(
        channel.name,
        channel.codec.encodeMethodCall(MethodCall('notifyStatus', status)),
        (_) {},
      );
      await tester.pumpAndSettle();
      expect(
        find.ancestor(
          of: find.text(
            status == 'listening' ? 'Listening…' : 'Processing speech…',
          ),
          matching: find.byWidgetPredicate(
            (w) => w is Semantics && w.properties.liveRegion == true,
          ),
        ),
        findsOneWidget,
      );
    }
    await tester.tap(find.byIcon(Icons.stop_circle_outlined));
    await tester.pumpAndSettle();
    expect(find.text('Processing speech…'), findsNothing);
    await tester.tap(find.byIcon(Icons.mic_none));
    await tester.pumpAndSettle();
    final result = jsonEncode({
      'alternates': [
        {'recognizedWords': 'Hey Crop Sentry, scan crop!', 'confidence': -1.0},
      ],
      'resultType': 2,
    });
    await messenger.handlePlatformMessage(
      channel.name,
      channel.codec.encodeMethodCall(MethodCall('textRecognition', result)),
      (_) {},
    );
    await tester.pumpAndSettle();
    expect(find.text('Rice'), findsOneWidget);
    await messenger.handlePlatformMessage(
      channel.name,
      channel.codec.encodeMethodCall(const MethodCall('notifyStatus', 'done')),
      (_) {},
    );
    await tester.pump(const Duration(seconds: 65));
  });

  for (final outage in [true, false]) {
    testWidgets('Map handoff with provider outage = $outage', (tester) async {
      final messenger = tester.binding.defaultBinaryMessenger;
      for (final name in [
        'flutter.baseflow.com/geolocator',
        'flutter.baseflow.com/geolocator_android',
      ]) {
        final channel = MethodChannel(name);
        messenger.setMockMethodCallHandler(channel, (call) async {
          if (call.method == 'checkPermission') return 2;
          if (call.method == 'isLocationServiceEnabled') return true;
          return {'latitude': 12.97012, 'longitude': 77.59012};
        });
        addTearDown(() => messenger.setMockMethodCallHandler(channel, null));
      }
      const launcher = MethodChannel('plugins.flutter.io/url_launcher');
      Uri? launched;
      messenger.setMockMethodCallHandler(launcher, (call) async {
        launched = Uri.parse(call.arguments['url']);
        return true;
      });
      addTearDown(() => messenger.setMockMethodCallHandler(launcher, null));
      await home(tester);
      await tester.scrollUntilVisible(
        find.text('Nearby farm shops').hitTestable(),
        120,
      );
      await tester.pumpAndSettle();
      expect(find.text('Nearby farm shops').hitTestable(), findsOneWidget);
      final tile = tester.widget<ListTile>(
        find.widgetWithText(ListTile, 'Nearby farm shops'),
      );
      Uri? requested;
      final hosts = <String>[];
      http.runWithClient(
        () => tile.onTap!(),
        () => MockClient((req) async {
          requested = req.url;
          hosts.add(req.url.host);
          if (outage) return http.Response('', 503);
          return http.Response(
            jsonEncode({
              'elements': [
                null,
                {'center': 'invalid'},
                {
                  'lat': 95,
                  'lon': 77,
                  'tags': {'shop': 'seeds'},
                },
                {
                  'tags': {'name': 'Test fixture', 'shop': 'seeds'},
                  'center': {'lat': 12.98, 'lon': 77.58},
                },
              ],
            }),
            200,
          );
        }),
      );
      await tester.pumpAndSettle();
      expect(hosts, ['overpass-api.de', if (outage) 'overpass.kumi.systems']);
      expect(
        requested?.queryParameters['data'],
        contains('15000,12.970,77.590'),
      );
      expect(
        find.text('Check stock and licence before visiting.'),
        findsOneWidget,
      );
      await tester.tap(find.text(outage ? 'Google Maps' : 'Test fixture'));
      await tester.pumpAndSettle();
      expect(launched?.host, 'www.google.com');
      expect(
        launched?.queryParameters[outage ? 'query' : 'destination'],
        contains(outage ? '12.970,77.590' : '12.98,77.58'),
      );
    });
  }
}
