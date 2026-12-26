import 'dart:convert';

import 'package:flutter/services.dart' show MethodChannel;

import 'package:material_ui/material_ui.dart';
import 'package:http/http.dart' as http;
import 'package:image_picker/image_picker.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:speech_to_text/speech_to_text.dart';
import 'package:geolocator/geolocator.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:share_plus/share_plus.dart';

import 'l10n/app_localizations.dart';

const names = {
  'en': 'English',
  'kn': 'ಕನ್ನಡ',
  'hi': 'हिन्दी',
  'te': 'తెలుగు',
  'ta': 'தமிழ்',
  'ml': 'മലയാളം',
};
const languages = [
  'English',
  'Kannada',
  'Hindi',
  'Telugu',
  'Tamil',
  'Malayalam',
];
const crops = ['rice', 'maize', 'wheat', 'soybean'];
void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(Krishi(await SharedPreferences.getInstance()));
}

class Krishi extends StatefulWidget {
  final Future<XFile?> Function(ImageSource)? pick;
  final SharedPreferences prefs;
  const Krishi(this.prefs, {super.key, this.pick});
  @override
  State<Krishi> createState() => _KrishiState();
}

class _KrishiState extends State<Krishi> {
  late String code = widget.prefs.getString('lang') ?? 'en';
  late final host = TextEditingController(
    text: widget.prefs.getString('server') ?? 'http://127.0.0.1:8000',
  );
  late String page = widget.prefs.containsKey('lang') ? 'home' : 'intro';
  final speech = SpeechToText();
  final audio = FlutterTts();
  final messenger = GlobalKey<ScaffoldMessengerState>();
  String crop = 'rice', back = 'home';
  bool busy = false;
  String? activity;
  Map report = {};
  List records = [], shops = [];
  String forecast = '';
  ({String location, DateTime at, dynamic data})? weatherCache;
  String historyQuery = '';
  bool shopLookupFailed = false;
  late Uri shopSearch;

  Future<void> openMap(Uri uri) => run(() async {
    if (!await launchUrl(uri, mode: LaunchMode.externalApplication)) {
      throw Exception();
    }
  });
  late AppLocalizations t;
  List<String> get labels => [t.rice, t.maize, t.wheat, t.soybean];
  String local(String key) =>
      crops.contains(key) ? labels[crops.indexOf(key)] : key;
  void go(String next) => setState(() => page = next);
  void previous() => go(switch (page) {
    'capture' => 'crop',
    'report' => back,
    'cam' => 'report',
    _ => 'home',
  });
  void fail() =>
      messenger.currentState?.showSnackBar(SnackBar(content: Text(t.failed)));
  Future<void> run(Future<void> Function() task, {String? label}) async {
    if (busy) return;
    activity = label;
    setState(() => busy = true);
    try {
      await task();
    } catch (_) {
      fail();
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  String get base =>
      (widget.prefs.getString('server') ?? 'http://127.0.0.1:8000')
          .trim()
          .replaceFirst(RegExp(r'/+$'), '');
  Future<dynamic> getJson(Uri uri) async {
    final r = await http
        .get(uri, headers: {'User-Agent': 'KrishiAI/0.1 academic field demo'})
        .timeout(const Duration(seconds: 30));
    if (r.statusCode != 200) throw Exception();
    return jsonDecode(utf8.decode(r.bodyBytes));
  }

  Future<void> capture(ImageSource source) => run(() async {
    final image = widget.pick != null
        ? await widget.pick!(source)
        : await ImagePicker().pickImage(
            source: source,
            maxWidth: 1600,
            maxHeight: 1600,
            imageQuality: 92,
          );
    if (image == null) return;
    final req = http.MultipartRequest('POST', Uri.parse('$base/scan/'));
    req.fields.addAll({
      'crop': crop,
      'language': languages[names.keys.toList().indexOf(code)],
    });
    req.files.add(await http.MultipartFile.fromPath('image', image.path));
    req.followRedirects = false;
    final response = await req.send().timeout(const Duration(seconds: 60));
    if (response.statusCode != 200) {
      await response.stream.drain<void>().timeout(const Duration(seconds: 20));
      if ([400, 413, 422].contains(response.statusCode)) {
        messenger.currentState?.showSnackBar(
          SnackBar(content: Text(t.invalidPhoto)),
        );
        return;
      }
      throw Exception();
    }
    report = jsonDecode(
      await response.stream.bytesToString().timeout(
        const Duration(seconds: 20),
      ),
    );
    back = 'home';
    go('report');
  });
  Future<void> history() => run(() async {
    historyQuery = '';
    records = await getJson(Uri.parse('$base/history/'));
    go('history');
  }, label: t.history);
  Future<void> nearby(bool weather) => run(() async {
    var perm = await Geolocator.checkPermission();
    if (perm == LocationPermission.denied) {
      perm = await Geolocator.requestPermission();
    }
    if (perm == LocationPermission.denied ||
        perm == LocationPermission.deniedForever ||
        !await Geolocator.isLocationServiceEnabled()) {
      throw Exception();
    }
    final pos = await Geolocator.getCurrentPosition().timeout(
      const Duration(seconds: 25),
    );
    final lat = pos.latitude.toStringAsFixed(3),
        lon = pos.longitude.toStringAsFixed(3);
    if (weather) {
      final cached = weatherCache;
      final location = '$lat,$lon';
      final now = DateTime.now();
      final dynamic data;
      if (cached != null &&
          cached.location == location &&
          !now.isBefore(cached.at) &&
          now.difference(cached.at).inMinutes < 15 &&
          now.day == cached.at.day) {
        data = cached.data;
      } else {
        data = await getJson(
          Uri.https('api.open-meteo.com', '/v1/forecast', {
            'latitude': lat,
            'longitude': lon,
            'current': 'temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m',
            'timezone': 'auto',
            'daily': 'temperature_2m_min,temperature_2m_max,precipitation_sum',
            'forecast_days': '7',
          }),
        );
      }
      final c = data['current'];
      forecast =
          "${c['time']}\n\n🌡  ${c['temperature_2m']} °C\n💧  ${c['relative_humidity_2m']} %\n🌧  ${c['precipitation']} mm\n🍃  ${c['wind_speed_10m']} km/h";
      final daily = data['daily'];
      forecast += '\n\n${t.forecastTitle}';
      for (var i = 0; i < daily['time'].length; i++) {
        forecast +=
            "\n${daily['time'][i]}\n${daily['temperature_2m_min'][i]}–${daily['temperature_2m_max'][i]} °C  ·  ${daily['precipitation_sum'][i]} mm";
      }
      if (cached?.data != data) {
        weatherCache = (location: location, at: now, data: data);
      }
      go('weather');
    } else {
      final query =
          '[out:json][timeout:20];nwr["shop"~"^(agrarian|agricultural_supplies|pesticide)\$"](around:15000,$lat,$lon);out center 40;';
      shopSearch = Uri.https('www.google.com', '/maps/search/', {
        'api': '1',
        'query': 'agricultural pesticide shops near $lat,$lon',
      });
      shopLookupFailed = false;
      shops = [];
      for (final host in ['overpass-api.de', 'overpass.kumi.systems']) {
        try {
          final response = await getJson(
            Uri.https(host, '/api/interpreter', {'data': query}),
          ).timeout(const Duration(seconds: 10));
          if (response['remark'] != null) throw const FormatException();
          shops = response['elements'] as List;
          shopLookupFailed = false;
          break;
        } catch (_) {
          shopLookupFailed = true;
        }
      }
      go('shops');
    }
  }, label: weather ? t.weather : t.shops);
  String get summary {
    final d = report['damage_type'];
    final label = switch (d) {
      'healthy' => t.healthy,
      'non_insect' => t.other,
      'chewing' => t.chewing,
      'dead_heart' => t.deadHeart,
      'white_head' => t.whiteHead,
      _ => t.uncertain,
    };
    final pest = switch (report['pest']) {
      'Fall armyworm' => t.armyworm,
      'Stem borer' => t.borer,
      'Caterpillar or semilooper' => t.caterpillar,
      _ => '',
    };
    final cause = pest.isEmpty ? '' : '\n${t.probable} · $pest';
    final result = switch (report['status']) {
      'completed' =>
        '$label$cause\n${t.score} · ${(report["confidence"] * 100).toStringAsFixed(1)}%',
      'uncertain' => t.uncertain,
      'unsupported' => t.unsupported,
      _ => t.pending,
    };
    if (report['status'] == 'unsupported') {
      return "${local(report['crop'])} · #${report['id'] ?? report['scan_id']}\n$result";
    }
    return "#${report['id'] ?? report['scan_id']}   ·   ${local(report['crop'])}\n${report['created_at'] ?? ''}\n${t.pilot}\n$result\n\n${d == 'healthy' ? t.monitor : t.advice}";
  }

  Future<void> speak(String text) => run(() async {
    if (await audio.setLanguage('$code-IN') != 1) throw Exception();
    if (await audio.speak(text) != 1) throw Exception();
  });
  Widget row(IconData icon, String title, VoidCallback action) => ListTile(
    contentPadding: const EdgeInsets.symmetric(vertical: 6, horizontal: 4),
    leading: Icon(icon, color: const Color(0xff236045)),
    title: Text(title),
    trailing: const Icon(Icons.chevron_right),
    onTap: action,
  );
  Widget primary(String text, VoidCallback action) => FilledButton(
    style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(60)),
    onPressed: action,
    child: Text(text),
  );
  Widget heading(String text) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 18),
    child: Text(
      text,
      style: const TextStyle(
        fontSize: 30,
        height: 1.16,
        fontWeight: FontWeight.w700,
        color: Color(0xff173f31),
      ),
    ),
  );
  Widget get language => Wrap(
    spacing: 10,
    children: [
      for (final n in names.entries)
        ChoiceChip(
          label: Text(n.value),
          selected: code == n.key,
          onSelected: (_) => setState(() => code = n.key),
        ),
    ],
  );
  Map<String, VoidCallback> get commands => {
    t.scan: () => go('crop'),
    t.history: history,
    t.weather: () => nearby(true),
    t.shops: () => nearby(false),
    for (final key in crops)
      local(key): () {
        crop = key;
        go('capture');
      },
    if (page == 'capture') t.gallery: () => capture(ImageSource.gallery),
    if (page == 'capture') t.camera: () => capture(ImageSource.camera),
  };
  Future<void> listen() => run(() async {
    if (!await speech.initialize(onError: (_) => fail())) throw Exception();
    final ids = await speech.locales();
    final id = ids.firstWhere((e) => e.localeId.startsWith(code)).localeId;
    await speech.listen(
      listenOptions: SpeechListenOptions(localeId: id),
      onResult: (r) {
        if (!r.finalResult) return;
        final words = r.recognizedWords.trim().toLowerCase();
        for (final e in commands.entries) {
          if (words == e.key.toLowerCase()) {
            e.value();
            return;
          }
        }
        fail();
      },
    );
  });

  List<Widget> body() {
    switch (page) {
      case 'intro':
        return [
          const SizedBox(height: 48),
          const Align(
            alignment: Alignment.centerLeft,
            child: Icon(Icons.grass, size: 90, color: Color(0xff286449)),
          ),
          heading(t.intro),
          language,
          const SizedBox(height: 32),
          primary(t.start, () {
            widget.prefs.setString('lang', code);
            go('home');
          }),
        ];
      case 'crop':
        return [
          heading(t.crop),
          for (final key in crops)
            row(Icons.eco_outlined, local(key), commands[local(key)]!),
        ];
      case 'capture':
        return [
          heading(local(crop)),
          Text(t.pilot),
          Text(t.intro),
          const SizedBox(height: 28),
          primary(t.camera, () => capture(ImageSource.camera)),
          row(
            Icons.photo_library_outlined,
            t.gallery,
            () => capture(ImageSource.gallery),
          ),
          Text(base),
        ];
      case 'history':
        return [
          heading(t.history),
          if (records.isEmpty) Text(t.empty),
          if (records.isNotEmpty)
            TextFormField(
              initialValue: historyQuery,
              decoration: InputDecoration(
                prefixIcon: const Icon(Icons.search),
                labelText: t.history,
              ),
              onChanged: (value) => setState(() => historyQuery = value),
            ),
          for (final r in records)
            if ("${local(r['crop'])} #${r['id']} ${r['created_at']}"
                .toLowerCase()
                .contains(historyQuery.trim().toLowerCase()))
              row(
                Icons.article_outlined,
                "${local(r['crop'])}  ·  #${r['id']}\n${r['created_at'].toString().split('T').first}",
                () {
                  report = r;
                  back = 'history';
                  go('report');
                },
              ),
        ];
      case 'report':
        return [
          heading(t.report),
          SelectableText(
            summary,
            style: const TextStyle(fontSize: 20, height: 1.55),
          ),
          const Divider(height: 44),
          if (report['status'] == 'completed')
            row(Icons.layers_outlined, 'Grad-CAM', () => go('cam')),
          row(Icons.volume_up_outlined, t.report, () => speak(summary)),
          row(
            Icons.download_outlined,
            t.save,
            () => run(() async {
              await const MethodChannel('krishi/reports')
                  .invokeMethod<bool>('save', {'text': 'Krishi AI\n$summary'});
            }),
          ),
          row(
            Icons.share_outlined,
            t.share,
            () => run(() async {
              await SharePlus.instance.share(
                ShareParams(text: 'Krishi AI\n$summary'),
              );
            }, label: t.share),
          ),
        ];
      case 'cam':
        return [
          heading('Grad-CAM'),
          Image.network(
            "$base/history/${report['id'] ?? report['scan_id']}/explanation",
            errorBuilder: (_, e, s) => Text(t.failed),
          ),
          Text(t.focus),
        ];
      case 'settings':
        return [
          heading(t.settings),
          language,
          const SizedBox(height: 24),
          TextField(
            controller: host,
            decoration: InputDecoration(
              labelText: t.server,
              border: const OutlineInputBorder(),
            ),
          ),
          const SizedBox(height: 20),
          primary(t.save, () {
            final address = host.text.trim().replaceFirst(RegExp(r'/+$'), '');
            final u = Uri.tryParse(address);
            if (u == null ||
                !u.hasAuthority ||
                u.host.isEmpty ||
                u.userInfo.isNotEmpty ||
                u.hasQuery ||
                u.hasFragment ||
                !(u.scheme == 'https' ||
                    (u.scheme == 'http' &&
                        [
                          '127.0.0.1',
                          'localhost',
                          '192.168.31.239',
                        ].contains(u.host)))) {
              fail();
              return;
            }
            widget.prefs.setString('server', address);
            widget.prefs.setString('lang', code);
            go('home');
          }),
        ];
      case 'help':
        return [
          heading(t.help),
          Text(
            '${t.intro}\n\n${t.advice}\n\n${t.focus}\n\n${t.voice}\n${commands.keys.join(" · ")}',
          ),
          row(Icons.volume_up, t.help, () => speak(t.intro)),
        ];
      case 'weather':
        return [
          heading(t.weather),
          Text(forecast, style: const TextStyle(fontSize: 22, height: 1.8)),
          row(
            Icons.open_in_new,
            'Open-Meteo · CC BY 4.0',
            () => openMap(Uri.parse('https://open-meteo.com/')),
          ),
        ];
      case 'shops':
        return [
          heading(t.shops),
          Text(t.unverified),
          const Text('15 km · © OpenStreetMap contributors · Overpass'),
          if (shops.isEmpty) Text(shopLookupFailed ? t.failed : t.empty),
          row(Icons.map_outlined, 'Google Maps', () => openMap(shopSearch)),
          for (final item in shops)
            row(
              Icons.directions_outlined,
              item['tags']['name'] ?? item['tags']['shop'],
              () {
                final p = item['center'] ?? item;
                openMap(
                  Uri.https('www.google.com', '/maps/dir/', {
                    'api': '1',
                    'destination': "${p['lat']},${p['lon']}",
                  }),
                );
              },
            ),
        ];
      default:
        return [
          Container(
            padding: const EdgeInsets.all(24),
            margin: const EdgeInsets.only(bottom: 22),
            decoration: BoxDecoration(
              color: const Color(0xffdeedcf),
              borderRadius: BorderRadius.circular(26),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Icon(
                  Icons.filter_center_focus,
                  size: 44,
                  color: Color(0xff205537),
                ),
                heading(t.scan),
                Text(t.intro),
                const SizedBox(height: 24),
                primary(t.crop, () => go('crop')),
              ],
            ),
          ),
          row(Icons.history, t.history, history),
          const Divider(),
          row(Icons.cloud_outlined, t.weather, () => nearby(true)),
          row(Icons.storefront, t.shops, () => nearby(false)),
          row(Icons.settings_outlined, t.settings, () => go('settings')),
          row(Icons.help_outline, t.help, () => go('help')),
        ];
    }
  }

  @override
  Widget build(BuildContext context) => MaterialApp(
    scaffoldMessengerKey: messenger,
    debugShowCheckedModeBanner: false,
    locale: Locale(code),
    localizationsDelegates: AppLocalizations.localizationsDelegates,
    supportedLocales: AppLocalizations.supportedLocales,
    theme: ThemeData(
      colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xff18583d)),
      scaffoldBackgroundColor: const Color(0xfffafbf5),
    ),
    home: Builder(
      builder: (context) {
        t = AppLocalizations.of(context)!;
        final root = ['home', 'intro'].contains(page);
        return PopScope(
          canPop: root && !busy,
          onPopInvokedWithResult: (didPop, result) {
            if (!didPop && !busy && !root) previous();
          },
          child: Scaffold(
            appBar: AppBar(
              backgroundColor: Colors.transparent,
              leading: root
                  ? null
                  : BackButton(onPressed: busy ? null : previous),
              title: const Text(
                'Krishi AI',
                style: TextStyle(fontWeight: FontWeight.bold),
              ),
              actions: [
                if (!busy && ['home', 'crop', 'capture'].contains(page))
                  IconButton(
                    tooltip: t.voice,
                    onPressed: listen,
                    icon: const Icon(Icons.mic_none),
                  ),
              ],
            ),
            body: SafeArea(
              child: ListView(
                key: ValueKey((page, busy)),
                padding: const EdgeInsets.all(22),
                children: busy
                    ? [
                        const LinearProgressIndicator(),
                        heading(
                          activity ?? (page == 'capture' ? t.analysis : '…'),
                        ),
                      ]
                    : body(),
              ),
            ),
          ),
        );
      },
    ),
  );
}
