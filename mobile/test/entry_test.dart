import 'package:material_ui/material_ui.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/accounts.dart';
import 'package:krishi_ai/main.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';

void main() {
  testWidgets(
    'Local form validates, hides input and clears it on registration switch',
    (tester) async {
      tester.view.physicalSize = const Size(412, 980);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      FlutterSecureStorage.setMockInitialValues({});
      SharedPreferences.setMockInitialValues({});
      sqfliteFfiInit();
      final a = (await tester.runAsync(
        () => Accounts.open(databaseFactoryFfi, inMemoryDatabasePath),
      ))!;
      addTearDown(a.db.close);
      await tester.pumpWidget(
        Entry(await SharedPreferences.getInstance(), store: a),
      );
      await tester.pump(const Duration(seconds: 1));
      await tester.pump(const Duration(seconds: 1));
      await tester.pumpAndSettle();
      expect(find.text("CropSentry"), findsOneWidget);
      final secret = find.byType(TextField).last;
      expect(tester.widget<TextField>(secret).obscureText, isTrue);
      await tester.enterText(find.byType(TextField).first, 'QA');
      await tester.enterText(secret, 'short');
      await tester.tap(find.byTooltip('Show password'));
      await tester.pumpAndSettle();
      expect(tester.widget<TextField>(secret).obscureText, isFalse);
      tester.binding.handleAppLifecycleStateChanged(AppLifecycleState.inactive);
      tester.binding.handleAppLifecycleStateChanged(AppLifecycleState.resumed);
      await tester.pumpAndSettle();
      expect(tester.widget<TextField>(secret).obscureText, isTrue);
      expect(tester.widget<TextField>(secret).controller!.text, 'short');
      await tester.tap(find.byTooltip('Show password'));
      await tester.pumpAndSettle();
      await tester.tap(find.widgetWithText(FilledButton, 'Sign in'));
      await tester.pumpAndSettle();
      expect(find.text('Use 10–128 characters.'), findsOneWidget);
      expect(tester.widget<TextField>(secret).obscureText, isTrue);
      expect(
        find.ancestor(
          of: find.text('Use 10–128 characters.'),
          matching: find.byWidgetPredicate(
            (w) => w is Semantics && w.properties.liveRegion == true,
          ),
        ),
        findsOneWidget,
      );
      await tester.enterText(secret, 'corrected input');
      await tester.pumpAndSettle();
      expect(find.text('Use 10–128 characters.'), findsNothing);
      await tester.tap(find.text('Create account'));
      await tester.pumpAndSettle();
      expect(tester.widget<TextField>(secret).obscureText, isTrue);
      expect(tester.widget<TextField>(secret).controller!.text, isEmpty);
      expect(find.text('Forgot password?'), findsNothing);
    },
  );
}
