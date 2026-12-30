part of 'main.dart';

class Entry extends StatefulWidget {
  final SharedPreferences prefs;
  final Accounts? store;
  const Entry(this.prefs, {super.key, this.store});
  @override
  State<Entry> createState() => _EntryState();
}

class _EntryState extends State<Entry> {
  static const vault = FlutterSecureStorage();
  Accounts? accounts;
  Member? member;
  bool languageChanged = false;
  bool boot = true,
      guest = false,
      busy = false,
      error = false,
      register = false;
  late String lang =
      widget.prefs.getString('entryLang') ??
      widget.prefs.getString('lang') ??
      'en';
  final name = TextEditingController(), password = TextEditingController();
  @override
  void initState() {
    super.initState();
    start();
  }

  Future<void> start() async {
    try {
      accounts =
          widget.store ??
          await Accounts.open(databaseFactory, 'krishi_accounts.db');
      final token = await vault.read(key: 'session');
      if (token != null) member = await accounts!.restore(token);
    } catch (_) {
      error = true;
    }
    await Future<void>.delayed(const Duration(milliseconds: 650));
    if (mounted) setState(() => boot = false);
  }

  @override
  void dispose() {
    name.dispose();
    password.dispose();
    super.dispose();
  }

  Future<void> login() async {
    if (busy) return;
    setState(() {
      busy = true;
      error = false;
    });
    try {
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
    } catch (_) {
      error = true;
    } finally {
      password.clear();
      if (mounted) setState(() => busy = false);
    }
  }

  Future<void> logout() async {
    final current = member;
    if (current != null) {
      await accounts!.session(current.id, null);
      // The SQLite digest is already revoked. A vault error must not keep the account open.
      try {
        await vault.delete(key: 'session');
      } on PlatformException {
        error = true;
      }
    }
    name.clear();
    password.clear();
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
                  const SizedBox(height: 20),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(24),
                    child: Image.asset(
                      'assets/field/rice.jpg',
                      fit: BoxFit.cover,
                      height: 132,
                      excludeFromSemantics: true,
                    ),
                  ),
                  const SizedBox(height: 14),
                  Text(t.intro, style: Theme.of(context).textTheme.titleLarge),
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
                    decoration: InputDecoration(
                      labelText: t.userName,
                      prefixIcon: const Icon(Icons.person_outline),
                    ),
                  ),
                  const SizedBox(height: 10),
                  TextField(
                    enabled: !busy,
                    controller: password,
                    obscureText: true,
                    enableSuggestions: false,
                    autocorrect: false,
                    decoration: InputDecoration(
                      labelText: t.password,
                      prefixIcon: const Icon(Icons.lock_outline),
                    ),
                  ),
                  if (error)
                    Text(
                      t.loginError,
                      style: TextStyle(
                        color: Theme.of(context).colorScheme.error,
                      ),
                    ),
                  const SizedBox(height: 16),
                  if (busy)
                    const LinearProgressIndicator()
                  else ...[
                    FilledButton(
                      onPressed: login,
                      child: Text(register ? t.register : t.signIn),
                    ),
                    TextButton(
                      onPressed: () => setState(() {
                        register = !register;
                        error = false;
                      }),
                      child: Text(register ? t.signIn : t.register),
                    ),
                    OutlinedButton(
                      onPressed: () async {
                        await widget.prefs.setString('lang', lang);
                        password.clear();
                        if (mounted) setState(() => guest = true);
                      },
                      child: Text(t.guest),
                    ),
                  ],
                  const SizedBox(height: 12),
                  Text(t.localOnly),
                ],
              ),
            ),
          );
        },
      ),
    );
  }
}
