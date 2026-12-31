import 'dart:async';

import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'accounts.dart';

/// Only these settings may leave the device, even during migration.
Map<String, dynamic> profileFields(
  SharedPreferences prefs,
  Member m,
  String lang,
) {
  T read<T extends Object>(String key, T fallback) {
    final value = prefs.get('${m.id}.$key');
    return value == null
        ? fallback
        : value is T
        ? value
        : throw const FormatException('Invalid local setting');
  }

  return checkedProfile({
    'nickname': read('nickname', m.name),
    'lang': read('lang', lang),
    'dark': read('dark', false),
    'large': read('large', false),
    'km': read('km', 15),
  });
}

bool validProfileName(String name) {
  final length = name.trim().runes.length;
  return length >= 2 && length <= 40;
}

/// Validate before writing any downloaded values into typed device preferences.
/// Unknown server fields are never copied to the phone.
Map<String, dynamic> checkedProfile(Map<String, dynamic> data) {
  final nickname = data['nickname'];
  final radius = data['km'];
  if (nickname is! String ||
      !validProfileName(nickname) ||
      nickname.runes.length > 40 ||
      !const {'en', 'kn', 'hi', 'ta', 'te', 'ml'}.contains(data['lang']) ||
      radius is! int ||
      !const {5, 15, 30}.contains(radius) ||
      data['dark'] is! bool ||
      data['large'] is! bool) {
    throw const FormatException('Invalid profile settings');
  }
  return {
    for (final key in ['nickname', 'lang', 'km', 'dark', 'large'])
      key: data[key],
  };
}

/// Older cloud members may have only the language marker. Missing optional
/// settings have safe local defaults and must not block offline diagnosis.
bool canRestoreProfile(SharedPreferences prefs, Member member) {
  if (!prefs.containsKey('${member.id}.lang')) return false;
  try {
    profileFields(prefs, member, 'en');
    return true;
  } on FormatException {
    return false;
  }
}

class Cloud {
  final FirebaseAuth auth;
  Cloud(this.auth);
  static Future<Cloud?> open() async {
    try {
      await Firebase.initializeApp();
      return Cloud(FirebaseAuth.instance);
    } on FirebaseException catch (e) {
      if (e.code == 'not-initialized') return null;
      rethrow;
    }
  }

  DocumentReference<Map<String, dynamic>> profile(String uid) =>
      FirebaseFirestore.instance.collection('profiles').doc(uid);

  Future<void> save(
    Accounts accounts,
    SharedPreferences prefs,
    Member member,
    String lang,
  ) async {
    final uid = auth.currentUser!.uid;
    await accounts.requireCloudOwner(
      member.id,
      auth.app.options.projectId,
      uid,
    );
    if (auth.currentUser?.uid != uid) throw StateError('Account changed');
    await profile(uid)
        .set(profileFields(prefs, member, lang))
        .timeout(const Duration(seconds: 12));
  }

  /// A restored Firebase identity can open its own device history offline.
  Future<Member> enter(
    Accounts accounts,
    SharedPreferences prefs,
    String lang, {
    Member? copy,
    bool create = false,
    bool restore = false,
  }) async {
    final user = auth.currentUser!;
    final document = profile(user.uid);
    final member = await accounts.cloudMember(
      auth.app.options.projectId,
      user.uid,
    );
    if (auth.currentUser?.uid != user.uid) throw StateError('Account changed');
    final prefix = '${member.id}.';
    if (restore && canRestoreProfile(prefs, member)) return member;
    final Map<String, dynamic> fields;
    if (create) {
      fields = profileFields(prefs, copy ?? member, lang);
      await document.set(fields).timeout(const Duration(seconds: 12));
    } else {
      final snapshot = await document
          .get(const GetOptions(source: Source.server))
          .timeout(const Duration(seconds: 10));
      if (snapshot.exists) {
        fields = checkedProfile(snapshot.data()!);
      } else {
        fields = profileFields(prefs, member, lang);
        await document.set(fields).timeout(const Duration(seconds: 12));
      }
    }
    for (final e in fields.entries) {
      final key = '$prefix${e.key}';
      switch (e.value) {
        case String v:
          await prefs.setString(key, v);
        case bool v:
          await prefs.setBool(key, v);
        case int v:
          await prefs.setInt(key, v);
      }
    }
    if (auth.currentUser?.uid != user.uid) throw StateError('Account changed');
    return member;
  }
}
