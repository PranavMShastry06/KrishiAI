import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/main.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:image_picker/image_picker.dart';

void main() {
  const url = String.fromEnvironment('KRISHI_URL');
  const path = String.fromEnvironment('KRISHI_PHOTO');
  testWidgets('Real maize upload through Flutter gallery workflow', (
    tester,
  ) async {
    final original = HttpOverrides.current;
    HttpOverrides.global = null;
    addTearDown(() {
      HttpOverrides.global = original;
    });
    SharedPreferences.setMockInitialValues({'server': url, 'lang': 'en'});
    await tester.pumpWidget(
      Krishi(
        await SharedPreferences.getInstance(),
        pick: (source) async => XFile(path),
      ),
    );
    await tester.pumpAndSettle();
    for (final label in ['Choose crop', 'Maize']) {
      await tester.tap(find.text(label));
      await tester.pumpAndSettle();
    }
    await tester.ensureVisible(find.text('Gallery'));
    await tester.runAsync(() async {
      await tester.tap(find.text('Gallery'));
      for (var i = 0; i < 120; i++) {
        await Future<void>.delayed(const Duration(milliseconds: 250));
        await tester.pump();
        if (find.text('Scan report').evaluate().isNotEmpty) break;
      }
    });
    await tester.pumpAndSettle();
    expect(find.textContaining('Fall armyworm'), findsOneWidget);
    expect(find.textContaining('Model score'), findsOneWidget);
    expect(find.text('Grad-CAM'), findsOneWidget);
  }, skip: url.isEmpty || path.isEmpty);
}
