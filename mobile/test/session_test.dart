import 'package:flutter/services.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/accounts.dart';
import 'package:krishi_ai/main.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';

void main() {
  testWidgets(
    'Restore member, sign out, enter guest and isolate history requests',
    (tester) async {
      sqfliteFfiInit();
      final db = (await tester.runAsync(() async {
        final a = await Accounts.open(databaseFactoryFfi, inMemoryDatabasePath);
        await a.db.insert('members', {
          'name': 'Demo',
          'handle': 'demo',
          'salt': 'fixture',
          'verifier': Uint8List(32),
        });
        await a.session(1, 'test-token');
        return a;
      }))!;
      addTearDown(db.db.close);
      FlutterSecureStorage.setMockInitialValues({'session': 'test-token'});
      SharedPreferences.setMockInitialValues({'1.lang': 'en'});
      final messenger = tester.binding.defaultBinaryMessenger;
      const channel = MethodChannel('krishi/field');
      final owners = <int>[];
      messenger.setMockMethodCallHandler(channel, (call) async {
        owners.add(call.arguments['owner']);
        return <String>[];
      });
      addTearDown(() => messenger.setMockMethodCallHandler(channel, null));
      final prefs = await SharedPreferences.getInstance();
      await tester.runAsync(() async {
        await tester.pumpWidget(Entry(prefs, store: db));
        await Future<void>.delayed(const Duration(seconds: 1));
      });
      await tester.pumpAndSettle();
      expect(find.textContaining('Welcome, Demo'), findsOneWidget);
      await tester.tap(find.text('Profile'));
      await tester.pumpAndSettle();
      await tester.runAsync(() async {
        await tester.tap(find.text('Sign out'));
        await Future<void>.delayed(const Duration(milliseconds: 400));
        expect(await db.restore('test-token'), isNull);
      });
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.text('Continue as guest'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Continue as guest'));
      await tester.pumpAndSettle();
      expect(owners, [1, 0]);
    },
  );
}
