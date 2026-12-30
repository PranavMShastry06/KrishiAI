import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/accounts.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';

void main() {
  test('Migrate v1, preserve members and revoke sessions', () async {
    sqfliteFfiInit();
    final f = databaseFactoryFfi;
    final a = await Accounts.open(f, inMemoryDatabasePath);
    addTearDown(a.db.close);
    final password = randomToken();
    final m = await a.authenticate('Grower', password, true);
    final token = randomToken();
    await a.session(m.id, token);
    expect(await a.restore(token), m);
    expect(await a.restore('other'), isNull);
    expect(await a.authenticate('grower', password, false), m);
    await expectLater(
      a.authenticate('grower', randomToken(), false),
      throwsFormatException,
    );
    await a.db.execute('DROP TABLE feedback');
    await Accounts.upgrade(a.db, 1, 2);
    await a.flag(m.id, 'scan');
    expect(await a.restore(token), m);
    await a.session(m.id, null);
    expect(await a.restore(token), isNull);
    expect(
      (await a.db.query('members')).single.values,
      isNot(contains(password)),
    );
  }, timeout: const Timeout(Duration(minutes: 3)));
}
