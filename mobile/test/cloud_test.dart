import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/accounts.dart';
import 'package:krishi_ai/cloud.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';

void main() {
  test('Profile length uses Unicode code points before saving or syncing', () {
    expect(validProfileName(' 🍃 '), isFalse);
    expect(validProfileName('🌱' * 40), isTrue);
    expect(validProfileName('🌱' * 41), isFalse);
    expect(validProfileName('ರೈತ'), isTrue);
  });
  test(
    'Migration can retry a corrected local profile without removing history',
    () async {
      SharedPreferences.setMockInitialValues({
        '4.nickname': ' ',
        '4.lang': 'ml',
        '4.scan': 'private',
      });
      final prefs = await SharedPreferences.getInstance();
      Map prepare() => profileFields(prefs, (id: 4, name: 'Grower'), 'en');
      expect(prepare, throwsFormatException);
      await prefs.setString('4.nickname', 'Farm');
      expect(prepare()['lang'], 'ml');
      expect(prepare(), isNot(contains('scan')));
      expect(prefs.getString('4.scan'), 'private');
    },
  );
  test('Offline restore accepts missing optional preferences but rejects invalid types', () async {
    const member = (id: 8, name: 'Grower');
    SharedPreferences.setMockInitialValues({
      '8.lang': 'te',
      '9.nickname': 'Other',
    });
    final prefs = await SharedPreferences.getInstance();
    expect(canRestoreProfile(prefs, member), isTrue);
    expect(canRestoreProfile(prefs, (id: 9, name: 'Other')), isFalse);
    await prefs.setString('8.large', 'invalid');
    expect(canRestoreProfile(prefs, member), isFalse);
    await prefs.setString('8.nickname', 'Grower');
    await prefs.setBool('8.dark', true);
    await prefs.setBool('8.large', false);
    await prefs.setInt('8.km', 15);
    expect(canRestoreProfile(prefs, member), isTrue);
    await prefs.setString('8.lang', 'unknown');
    expect(canRestoreProfile(prefs, member), isFalse);
  });
  test(
    'A changed Firebase identity cannot save a previous member profile',
    () async {
      sqfliteFfiInit();
      final a = await Accounts.open(databaseFactoryFfi, inMemoryDatabasePath);
      addTearDown(a.db.close);
      final user = await a.cloudMember('alpha', 'one');
      await a.requireCloudOwner(user.id, 'alpha', 'one');
      await expectLater(
        a.requireCloudOwner(user.id, 'beta', 'one'),
        throwsStateError,
      );
      await expectLater(
        a.requireCloudOwner(user.id, 'alpha', 'two'),
        throwsStateError,
      );
      expect(await a.db.query('members'), hasLength(1));
    },
  );
  test(
    'Invalid local types and unsupported radii never enter uploads',
    () async {
      SharedPreferences.setMockInitialValues({'7.km': '5'});
      final prefs = await SharedPreferences.getInstance();
      Map read() => profileFields(prefs, (id: 7, name: 'Grower'), 'en');
      expect(read, throwsFormatException);
      await prefs.setInt('7.km', -1);
      expect(read, throwsFormatException);
      await prefs.setInt('7.km', 30);
      expect(read()['km'], 30);
    },
  );
  test('Malformed profiles cannot change typed preferences', () {
    final valid = {
      'nickname': 'Farm',
      'lang': 'kn',
      'km': 5,
      'large': true,
      'dark': false,
    };
    expect(checkedProfile({...valid, 'server': 'private'}), valid);
    for (final change in [
      {'lang': 'other'},
      {'large': 1},
      {'dark': 'yes'},
      {'km': 5.0},
      {'km': 16},
      {'nickname': '  '},
      {'nickname': 'x' * 41},
    ]) {
      expect(
        () => checkedProfile({...valid, ...change}),
        throwsFormatException,
      );
    }
  });
  test(
    'Cloud identity is stable per project and isolated from local handles',
    () async {
      sqfliteFfiInit();
      final a = await Accounts.open(databaseFactoryFfi, inMemoryDatabasePath);
      addTearDown(a.db.close);
      final m = await a.cloudMember('a', 'user');
      expect(await a.cloudMember('a', 'user'), m);
      expect(await a.cloudMember('a', 'User'), isNot(m));
      expect(await a.cloudMember('b', 'user'), isNot(m));
      final handle = (await a.db.query('members')).first['handle'] as String;
      await expectLater(
        a.authenticate(handle, randomToken(), false),
        throwsFormatException,
      );
    },
  );
  test(
    'Migration allowlist excludes scans, tokens, endpoints and other owners',
    () async {
      SharedPreferences.setMockInitialValues({
        '5.nickname': 'Farm',
        '5.lang': 'hi',
        '5.server': 'private',
        '5.photo': 'private',
        '5.session': 'private',
        '6.dark': true,
        'password': 'private',
      });
      final p = await SharedPreferences.getInstance();
      expect(profileFields(p, (id: 5, name: 'Local'), 'en'), {
        'nickname': 'Farm',
        'lang': 'hi',
        'large': false,
        'dark': false,
        'km': 15,
      });
    },
  );
}
