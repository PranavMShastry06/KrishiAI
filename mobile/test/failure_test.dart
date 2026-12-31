import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/main.dart';
import 'package:material_ui/material_ui.dart' show Icons, Size;
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  const failed = 'Unavailable. Check connection, settings and permissions.';

  for (final feature in ['Live weather', 'Nearby farm shops', 'Voice']) {
    testWidgets('Denied permission for $feature on a compact screen', (
      tester,
    ) async {
      tester.view.physicalSize = const Size(360, 640);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      final messenger = tester.binding.defaultBinaryMessenger;
      final calls = <String>[];
      for (final name in [
        'flutter.baseflow.com/geolocator',
        'flutter.baseflow.com/geolocator_android',
        'plugin.csdcorp.com/speech_to_text',
      ]) {
        final channel = MethodChannel(name);
        messenger.setMockMethodCallHandler(channel, (call) async {
          calls.add(call.method);
          if (call.method == 'initialize') return false;
          return 0;
        });
        addTearDown(() => messenger.setMockMethodCallHandler(channel, null));
      }
      SharedPreferences.setMockInitialValues({'lang': 'en'});
      await tester.pumpWidget(Krishi(await SharedPreferences.getInstance()));
      await tester.pumpAndSettle();
      final button = feature == 'Voice'
          ? find.byIcon(Icons.mic_none)
          : find.text(feature == 'Live weather' ? 'Weather' : feature);
      await tester.scrollUntilVisible(button.hitTestable(), 100);
      await tester.tap(button);
      await tester.pumpAndSettle();
      if (feature == 'Voice') {
        expect(calls, isNot(contains('initialize')));
        await tester.tap(find.text('Speak a menu option').last);
        await tester.pumpAndSettle();
      }
      expect(
        find.text(
          feature == 'Voice'
              ? 'Check microphone permission and speech service.'
              : failed,
        ),
        findsOneWidget,
      );
      expect(
        calls,
        contains(feature == 'Voice' ? 'initialize' : 'requestPermission'),
      );
      expect(calls, isNot(contains('getCurrentPosition')));
    });
  }

  for (final slow in [true, false]) {
    testWidgets(
      slow
          ? 'Stalled history request times out'
          : 'HTTP 503 returns to dashboard',
      (tester) async {
        final original = HttpOverrides.current;
        HttpOverrides.global = null;
        late HttpServer server;
        var received = false;
        await tester.runAsync(() async {
          server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
          server.listen((request) async {
            received = true;
            if (!slow) {
              request.response.statusCode = 503;
              await request.response.close();
            }
          });
        });
        addTearDown(() async {
          HttpOverrides.global = original;
          await server.close(force: true);
        });
        SharedPreferences.setMockInitialValues({
          'lang': 'en',
          'server': 'http://127.0.0.1:${server.port}',
        });
        await tester.pumpWidget(Krishi(await SharedPreferences.getInstance()));
        await tester.pumpAndSettle();
        await tester.tap(find.text('Scan history'));
        await tester.pump();
        for (var i = 0; i < 50; i++) {
          await tester.runAsync(
            () => Future<void>.delayed(const Duration(milliseconds: 20)),
          );
          await tester.pump();
          if (received && (slow || find.text(failed).evaluate().isNotEmpty)) {
            break;
          }
        }
        expect(received, isTrue);
        if (slow) await tester.pump(const Duration(seconds: 31));
        await tester.pumpAndSettle();
        expect(find.text(failed), findsOneWidget);
        expect(find.text('Choose crop'), findsOneWidget);
      },
    );
  }
}
