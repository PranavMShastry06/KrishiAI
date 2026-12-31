part of 'main.dart';

class Entry extends StatefulWidget {
  final SharedPreferences prefs;
  final Accounts? store;
  const Entry(this.prefs, {super.key, this.store});
  @override
  State<Entry> createState() => _EntryState();
}

class _EntryState extends State<Entry> with WidgetsBindingObserver {
  static const vault = FlutterSecureStorage();
  Accounts? accounts;
  Cloud? cloud;
  Member? migration;
  bool online = false, reveal = false, resetSent = false;
  String? validation;
  void clearFeedback(String _) {
    if (validation != null || error || resetSent) {
      setState(() {
        validation = null;
        error = resetSent = false;
      });
    }
  }

  void clearForm() {
    password.clear();
    reveal = error = resetSent = false;
    validation = null;
  }

  Member? member;
  bool languageChanged = false;
  bool boot = true,
      guest = false,
      busy = false,
      error = false,
      register = false;
  late String lang =
      supportedLanguage(widget.prefs.get('entryLang')) ??
      supportedLanguage(widget.prefs.get('lang')) ??
      'en';
  final name = TextEditingController(), password = TextEditingController();
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    start();
  }

  Future<void> start() async {
    try {
      accounts =
          widget.store ??
          await Accounts.open(databaseFactory, 'krishi_accounts.db');
      if (widget.store == null &&
          Platform.isAndroid &&
          await const MethodChannel('krishi/field')
                  .invokeMethod<bool>('firebaseConfigured') ==
              true) {
        cloud = await Cloud.open();
        online = cloud != null;
        if (cloud?.auth.currentUser != null) {
          member = await cloud!.enter(
            accounts!,
            widget.prefs,
            lang,
            restore: true,
          );
        }
      }
      if (member == null) {
        final token = await vault.read(key: 'session');
        if (token != null) {
          member = await accounts!.restore(token);
          if (member != null) online = false;
        }
      }
    } catch (_) {
      error = true;
    }
    await Future<void>.delayed(const Duration(milliseconds: 650));
    if (mounted) setState(() => boot = false);
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state != AppLifecycleState.resumed && reveal && mounted) {
      setState(() => reveal = false);
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    name.dispose();
    password.dispose();
    super.dispose();
  }

  Future<void> login(AppLocalizations t, {bool reset = false}) async {
    if (busy) return;
    reveal = false;
    final email = name.text.trim();
    String? problem;
    if (online && !RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$').hasMatch(email)) {
      problem = t.invalidEmail;
    } else if (!online && (email.length < 2 || email.length > 40)) {
      problem = t.userName;
    } else if (!reset &&
        (password.text.isEmpty ||
            ((!online || register) &&
                (password.text.length < 10 || password.text.length > 128)))) {
      problem = t.passHint;
    }
    if (problem != null) {
      setState(() {
        validation = problem;
        error = resetSent = false;
      });
      return;
    }
    validation = null;
    resetSent = false;
    setState(() {
      busy = true;
      error = false;
    });
    try {
      if (online) {
        final service = cloud!;
        if (reset) {
          await service.auth.sendPasswordResetEmail(email: email);
          resetSent = true;
          return;
        }
        if (register) {
          await service.auth.createUserWithEmailAndPassword(
            email: email,
            password: password.text,
          );
        } else {
          await service.auth.signInWithEmailAndPassword(
            email: email,
            password: password.text,
          );
        }
        member = await service.enter(
          accounts!,
          widget.prefs,
          lang,
          create: register,
          copy: migration,
        );
        migration = null;
        return;
      }
      if (cloud?.auth.currentUser != null) await cloud!.auth.signOut();
      final user = await accounts!.authenticate(
        name.text,
        password.text,
        register,
      );
      final token = randomToken();
      await accounts!.session(user.id, token);
      await vault.write(key: 'session', value: token);
      if (languageChanged || !widget.prefs.containsKey('${user.id}.lang')) {
        await widget.prefs.setString('${user.id}.lang', lang);
      }
      member = user;
    } catch (e) {
      error = true;
      if (e is FirebaseAuthException) {
        validation = switch (e.code) {
          'network-request-failed' => t.networkError,
          'invalid-email' => t.invalidEmail,
          'email-already-in-use' => t.emailTaken,
          'too-many-requests' => t.rateLimit,
          'weak-password' => t.passHint,
          _ => t.cloudError,
        };
      }
      // A failed profile read must not leave a newly authenticated session.
      if (online && !reset && cloud?.auth.currentUser != null) {
        await cloud!.auth.signOut();
      }
    } finally {
      reveal = false;
      if (mounted) {
        password.clear();
        setState(() => busy = false);
      }
    }
  }

  Future<void> logout() async {
    final current = member;
    if (online && cloud != null) await cloud!.auth.signOut();
    if (current != null && !online) {
      await accounts!.session(current.id, null);
      // The SQLite digest is already revoked. A vault error must not keep the account open.
      try {
        await vault.delete(key: 'session');
      } on PlatformException {
        error = true;
      }
    }
    name.clear();
    clearForm();
    migration = null;
    online = cloud != null;
    if (mounted) {
      setState(() {
        guest = false;
        member = null;
        languageChanged = false;
        register = false;
        error = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    if (guest || member != null) {
      return Krishi(
        widget.prefs,
        key: ValueKey(member?.id),
        member: member,
        accounts: accounts,
        logout: logout,
        cloud: online && member != null ? cloud : null,
        migrate: !online && cloud != null && member != null
            ? () async {
                final source = member!;
                // Validate while the local account is still open for corrections.
                // No Firebase identity should be created for an unusable copy.
                profileFields(widget.prefs, source, lang);
                await logout();
                if (mounted) {
                  setState(() {
                    migration = source;
                    online = register = true;
                  });
                }
              }
            : null,
      );
    }
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      locale: Locale(lang),
      supportedLocales: AppLocalizations.supportedLocales,
      localizationsDelegates: AppLocalizations.localizationsDelegates,
      theme: harvest(false),
      darkTheme: harvest(true),
      home: Builder(
        builder: (context) {
          final t = AppLocalizations.of(context)!;
          if (boot) {
            return Scaffold(
              body: Center(
                child: TweenAnimationBuilder<double>(
                  tween: Tween(begin: .65, end: 1),
                  duration: const Duration(milliseconds: 580),
                  builder: (_, s, child) =>
                      Transform.scale(scale: s, child: child),
                  child: const Brand(),
                ),
              ),
            );
          }
          return Scaffold(
            body: SafeArea(
              child: ListView(
                padding: const EdgeInsets.all(22),
                children: [
                  const Brand(),
                  const SizedBox(height: 12),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(24),
                    child: Image.asset(
                      'assets/field/rice.jpg',
                      fit: BoxFit.cover,
                      height: 94,
                      excludeFromSemantics: true,
                    ),
                  ),
                  const SizedBox(height: 14),
                  Semantics(
                    header: true,
                    child: Text(
                      register ? t.register : t.signIn,
                      style: Theme.of(context).textTheme.headlineSmall
                          ?.copyWith(fontWeight: FontWeight.w700),
                    ),
                  ),
                  const SizedBox(height: 6),
                  if (migration != null)
                    Text(t.migrationInfo)
                  else if (cloud != null)
                    Wrap(
                      spacing: 8,
                      children: [
                        for (final mode in [true, false])
                          ChoiceChip(
                            avatar: Icon(
                              mode ? Icons.cloud_outlined : Icons.phone_android,
                              size: 18,
                            ),
                            label: Text(
                              mode ? t.cloudAccount : t.deviceAccount,
                            ),
                            selected: online == mode,
                            onSelected: busy
                                ? null
                                : (_) => setState(() {
                                    clearForm();
                                    name.clear();
                                    online = mode;
                                  }),
                          ),
                      ],
                    )
                  else
                    Text(
                      t.shortLocal,
                      style: Theme.of(context).textTheme.titleMedium,
                    ),
                  const SizedBox(height: 12),
                  Wrap(
                    spacing: 8,
                    children: [
                      for (final e in names.entries)
                        ChoiceChip(
                          label: Text(
                            e.value,
                            style: const TextStyle(
                              fontFamilyFallback: [
                                'Noto Sans Kannada',
                                'Noto Sans Devanagari',
                                'Noto Sans Telugu',
                                'Noto Sans Tamil',
                                'Noto Sans Malayalam',
                              ],
                            ),
                          ),
                          selected: lang == e.key,
                          onSelected: busy
                              ? null
                              : (_) {
                                  widget.prefs.setString('entryLang', e.key);
                                  setState(() {
                                    lang = e.key;
                                    languageChanged = true;
                                  });
                                },
                        ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  TextField(
                    enabled: !busy,
                    controller: name,
                    onChanged: clearFeedback,
                    keyboardType: online
                        ? TextInputType.emailAddress
                        : TextInputType.text,
                    textInputAction: TextInputAction.next,
                    autocorrect: false,
                    decoration: InputDecoration(
                      labelText: online ? t.emailAddress : t.userName,
                      prefixIcon: Icon(
                        online ? Icons.mail_outline : Icons.person_outline,
                      ),
                    ),
                  ),
                  const SizedBox(height: 10),
                  TextField(
                    enabled: !busy,
                    controller: password,
                    onChanged: clearFeedback,
                    obscureText: !reveal,
                    onSubmitted: (_) => login(t),
                    enableSuggestions: false,
                    autocorrect: false,
                    decoration: InputDecoration(
                      labelText: online && !register
                          ? t.passwordLabel
                          : t.password,
                      suffixIcon: IconButton(
                        tooltip: reveal ? t.hidePass : t.showPass,
                        icon: Icon(
                          reveal
                              ? Icons.visibility_off_outlined
                              : Icons.visibility_outlined,
                        ),
                        onPressed: busy
                            ? null
                            : () => setState(() => reveal = !reveal),
                      ),
                      prefixIcon: const Icon(Icons.lock_outline),
                    ),
                  ),
                  if (online && !register)
                    Align(
                      alignment: Alignment.centerRight,
                      child: TextButton(
                        onPressed: busy ? null : () => login(t, reset: true),
                        child: Text(t.forgot),
                      ),
                    ),
                  if (resetSent)
                    Semantics(liveRegion: true, child: Text(t.resetSent)),
                  if (error || validation != null)
                    Semantics(
                      liveRegion: true,
                      child: Text(
                        validation ?? (online ? t.cloudError : t.loginError),
                        style: TextStyle(
                          color: Theme.of(context).colorScheme.error,
                        ),
                      ),
                    ),
                  const SizedBox(height: 16),
                  if (busy)
                    const LinearProgressIndicator()
                  else ...[
                    FilledButton(
                      onPressed: () => login(t),
                      child: Text(register ? t.register : t.signIn),
                    ),
                    TextButton(
                      onPressed: () => setState(() {
                        clearForm();
                        migration = null;
                        register = !register;
                        error = false;
                      }),
                      child: Text(register ? t.signIn : t.register),
                    ),
                    if (migration == null)
                      OutlinedButton(
                        onPressed: () async {
                          await widget.prefs.setString('lang', lang);
                          clearForm();
                          if (mounted) setState(() => guest = true);
                        },
                        child: Text(t.guest),
                      ),
                  ],
                  const SizedBox(height: 12),
                  if (migration == null)
                    Center(
                      child: Text(
                        t.guestNote,
                        style: Theme.of(context).textTheme.bodySmall,
                      ),
                    ),
                ],
              ),
            ),
          );
        },
      ),
    );
  }
}
