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
    await (FontLoader(
      'MaterialIcons',
    )..addFont(rootBundle.load('fonts/MaterialIcons-Regular.otf'))).load();
    SharedPreferences.setMockInitialValues({'lang': 'en'});
    await tester.pumpWidget(Krishi(await SharedPreferences.getInstance()));
    Future<void> shot(String key) async {
      await tester.pumpAndSettle();
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 500)),
      );
      await tester.pumpAndSettle();
      await expectLater(
        find.byType(Krishi),
        matchesGoldenFile('../../artifacts/final/$key.png'),
      );
    }

    await shot('after');
    await tester.tap(find.text('Choose crop'));
    await shot('crops');
    await tester.tap(find.text('Tea'));
    await shot('camera');
    await tester.pageBack();
    await tester.pumpAndSettle();
    await tester.pageBack();
    await tester.pumpAndSettle();
    await tester.tap(find.text('Profile'));
    await shot('profile');
  }, skip: !const bool.fromEnvironment('SHOTS'));
}
