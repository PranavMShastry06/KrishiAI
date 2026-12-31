import 'dart:convert';
import 'dart:math';

import 'package:cryptography/cryptography.dart';
import 'package:flutter/foundation.dart';
import 'package:sqflite/sqflite.dart';

typedef Member = ({int id, String name});
String randomToken() {
  final random = Random.secure();
  return base64Url.encode(List.generate(32, (_) => random.nextInt(256)));
}

Future<String> digest(String token) async =>
    base64Encode((await Sha256().hash(utf8.encode(token))).bytes);

Future<Uint8List> derive((String, String) input) async {
  final key =
      await Pbkdf2(
        macAlgorithm: Hmac.sha256(),
        iterations: 600000,
        bits: 256,
      ).deriveKeyFromPassword(
        password: input.$1,
        nonce: base64Url.decode(input.$2),
      );
  return Uint8List.fromList(await key.extractBytes());
}

/// Password verifiers stay in SQLite. The bearer token belongs only in secure storage.
class Accounts {
  final Database db;
  Accounts(this.db);
  static Future<Accounts> open(DatabaseFactory factory, String path) async {
    final db = await factory.openDatabase(
      path,
      options: OpenDatabaseOptions(
        version: 2,
        onConfigure: (db) => db.execute('PRAGMA foreign_keys=ON'),
        onCreate: (db, v) async {
          await db.execute(
            'CREATE TABLE members(id INTEGER PRIMARY KEY AUTOINCREMENT, handle TEXT UNIQUE NOT NULL, name TEXT NOT NULL, salt TEXT NOT NULL, verifier BLOB NOT NULL, session TEXT UNIQUE)',
          );
          await upgrade(db, 1, v);
        },
        onUpgrade: upgrade,
      ),
    );
    return Accounts(db);
  }

  static Future<void> upgrade(Database db, int from, int to) async {
    if (from < 2) {
      await db.execute(
        'CREATE TABLE feedback(owner INTEGER REFERENCES members(id), scan TEXT NOT NULL, PRIMARY KEY(owner,scan))',
      );
    }
  }

  Future<Member> authenticate(
    String input,
    String password,
    bool create,
  ) async {
    final name = input.trim(), handle = name.toLowerCase();
    if (name.length < 2 ||
        name.length > 40 ||
        password.length < 10 ||
        password.length > 128) {
      throw const FormatException();
    }
    final rows = await db.query(
      'members',
      where: 'handle=?',
      whereArgs: [handle],
    );
    final salt = rows.isEmpty ? randomToken() : rows.single['salt'] as String;
    final bytes = await compute(derive, (password, salt));
    if (create && rows.isEmpty) {
      final id = await db.insert('members', {
        'handle': handle,
        'name': name,
        'salt': salt,
        'verifier': bytes,
      });
      return (id: id, name: name);
    }
    if (create || rows.isEmpty) throw const FormatException();
    final row = rows.single;
    final saved = row['verifier'] as Uint8List;
    if (saved.length != bytes.length) throw const FormatException();
    var different = 0;
    for (int i = 0; i < bytes.length; i++) {
      different |= bytes[i] ^ saved[i];
    }
    if (different != 0) throw const FormatException();
    return (id: row['id'] as int, name: row['name'] as String);
  }

  /// Reserve a namespace longer than any legal local handle. Never merge by
  /// email, nickname or matching numeric IDs from another installation.
  Future<String> _cloudHandle(String project, String uid) async =>
      'firebase:${await digest(jsonEncode([project, uid]))}';

  /// Check an existing binding without allocating a new device account.
  Future<void> requireCloudOwner(int id, String project, String uid) async {
    final rows = await db.query(
      'members',
      columns: ['id'],
      where: 'id=? AND handle=?',
      whereArgs: [id, await _cloudHandle(project, uid)],
    );
    if (rows.isEmpty) throw StateError('Account changed');
  }

  Future<Member> cloudMember(String project, String uid) async {
    final handle = await _cloudHandle(project, uid);
    return db.transaction((tx) async {
      final rows = await tx.query(
        'members',
        where: 'handle=?',
        whereArgs: [handle],
      );
      if (rows.isNotEmpty) {
        return (id: rows.single['id'] as int, name: 'Grower');
      }
      final id = await tx.insert('members', {
        'handle': handle,
        'name': 'Grower',
        'salt': randomToken(),
        'verifier': Uint8List(0),
      });
      return (id: id, name: 'Grower');
    });
  }

  Future<void> session(int id, String? token) async {
    await db.update(
      'members',
      {'session': token == null ? null : await digest(token)},
      where: 'id=?',
      whereArgs: [id],
    );
  }

  Future<Member?> restore(String token) async {
    final rows = await db.query(
      'members',
      columns: ['id', 'name'],
      where: 'session=?',
      whereArgs: [await digest(token)],
    );
    return rows.isEmpty
        ? null
        : (id: rows.single['id'] as int, name: rows.single['name'] as String);
  }

  Future<void> flag(int id, String scan) async {
    await db.insert('feedback', {
      'owner': id,
      'scan': scan,
    }, conflictAlgorithm: ConflictAlgorithm.ignore);
  }
}
