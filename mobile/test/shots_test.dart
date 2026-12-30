import 'package:flutter/widgets.dart'
    show FileImage, ResizeImage, precacheImage;

import 'dart:convert';

import 'package:material_ui/material_ui.dart' show ValueKey, SizedBox;
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:krishi_ai/accounts.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';
import 'package:image_picker/image_picker.dart';

import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/main.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  testWidgets('Capture phone layouts with bundled assets', (tester) async {
    tester.view.physicalSize = const Size(412, 915);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    final font = FontLoader('Roboto')
      ..addFont(
        Future.value(
          ByteData.sublistView(
            File('/System/Library/Fonts/Supplemental/Arial.ttf')
                .readAsBytesSync(),
          ),
        ),
      );
    await font.load();
    for (final script in [
      'Kannada',
      'Devanagari',
      'Telugu',
      'Tamil',
      'Malayalam',
    ]) {
      final data = File(
        '/System/Library/Fonts/Supplemental/$script Sangam MN.ttc',
      ).readAsBytesSync();
      await (FontLoader(
        'Noto Sans $script',
      )..addFont(Future.value(ByteData.sublistView(data)))).load();
    }
    await (FontLoader(
      'MaterialIcons',
    )..addFont(rootBundle.load('fonts/MaterialIcons-Regular.otf'))).load();
    SharedPreferences.setMockInitialValues({'lang': 'en'});
    final prefs = await SharedPreferences.getInstance();
    const photo = 'assets/field/tea.jpg';
    Future<void> home(bool dark) async {
      await prefs.setBool('dark', dark);
      await tester.pumpWidget(
        Krishi(
          prefs,
          key: ValueKey(dark),
          pick: (_) async => XFile(photo),
          logout: () async {},
        ),
      );
      await tester.pumpAndSettle();
    }

    const channel = MethodChannel('krishi/field');
    final messenger = tester.binding.defaultBinaryMessenger;
    messenger.setMockMethodCallHandler(channel, (call) async {
      if (call.method == 'history') return <String>[];
      if (call.method == 'scan') {
        return jsonEncode({
          'id': 'UI fixture',
          'status': 'uncertain',
          'crop': 'tea',
          'photo': photo,
        });
      }
      throw UnsupportedError(call.method);
    });
    addTearDown(() => messenger.setMockMethodCallHandler(channel, null));
    await home(false);
    await tester.runAsync(
      () => precacheImage(
        ResizeImage(FileImage(File(photo)), width: 800),
        tester.element(find.byType(Krishi)),
      ),
    );
    Future<void> shot(String key) async {
      await tester.pumpAndSettle();
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 500)),
      );
      await tester.pumpAndSettle();
      await expectLater(
        find.byType(key == 'signin' || key == 'registration' ? Entry : Krishi),
        matchesGoldenFile('../../artifacts/final/$key.png'),
      );
    }

    await shot('after');
    await tester.tap(find.text('Choose crop'));
    await shot('crops');
    await tester.tap(find.text('Tea'));
    await shot('camera');
    await tester.tap(find.text('Gallery'));
    await shot('preview');
    await tester.ensureVisible(find.text('Analyse photo'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Analyse photo'));
    await shot('uncertain');
    await tester.pageBack();
    await tester.pumpAndSettle();
    await tester.tap(find.text('Profile'));
    await shot('profile');
    await home(true);
    await shot('dark');
    await tester.tap(find.text('My farm'));
    await shot('history');
    await tester.pumpWidget(const SizedBox());
    FlutterSecureStorage.setMockInitialValues({});
    sqfliteFfiInit();
    final db = (await tester.runAsync(
      () => Accounts.open(databaseFactoryFfi, inMemoryDatabasePath),
    ))!;
    addTearDown(db.db.close);
    await tester.pumpWidget(Entry(prefs, store: db));
    await tester.pump(const Duration(seconds: 1));
    await tester.pump(const Duration(seconds: 1));
    await shot('signin');
    await tester.tap(find.text('Create account'));
    await shot('registration');
  }, skip: !const bool.fromEnvironment('SHOTS'));
}
