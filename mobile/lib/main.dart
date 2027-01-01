import 'dart:async';

import 'supplier.dart';
import 'diagnostics.dart';
import 'history_search.dart';
import 'treatment.dart';
import 'forecast.dart';
import 'accounts.dart';
import 'cloud.dart';

import 'package:firebase_auth/firebase_auth.dart' show FirebaseAuthException;

import 'harvest.dart';

import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:sqflite/sqflite.dart' show databaseFactory;
import 'package:flutter/services.dart' show rootBundle, MissingPluginException;

import 'dart:convert';

import 'dart:io';
import 'dart:typed_data';

import 'package:flutter/services.dart' show MethodChannel, PlatformException;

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
import 'service_map.dart';
import 'field_header.dart';

part 'entry.dart';

/// Ignore punctuation and optional spoken activation words after the mic is tapped.
String speechKey(String words) => words
    .toLowerCase()
    .replaceAll(RegExp(r'[.,!?।]+'), ' ')
    .trim()
    .replaceAll(RegExp(r'\s+'), ' ')
    .replaceFirst(RegExp(r'^(?:hey )?(?:krishi|crop ?sentry) '), '');

/// Prefer the Indian dialect. Never silently listen in another language.
String? preferredSpeechLocale(String language, Iterable<String> available) {
  String? fallback;
  for (final raw in available) {
    final parts = raw.toLowerCase().split(RegExp('[-_]'));
    if (parts.first != language) continue;
    if (parts.contains('in')) return raw;
    fallback ??= raw;
  }
  return fallback;
}

String weatherSymbol(dynamic code) => switch (code) {
  0 => '☀️',
  1 || 2 => '🌤️',
  3 => '☁️',
  45 || 48 => '🌫️',
  71 || 73 || 75 || 77 || 85 || 86 => '🌨️',
  95 || 96 || 99 => '⛈️',
  51 ||
  53 ||
  55 ||
  56 ||
  57 ||
  61 ||
  63 ||
  65 ||
  66 ||
  67 ||
  80 ||
  81 ||
  82 => '🌧️',
  _ => '',
};

const names = {
  'en': 'English',
  'kn': 'ಕನ್ನಡ',
  'hi': 'हिन्दी',
  'te': 'తెలుగు',
  'ta': 'தமிழ்',
  'ml': 'മലയാളം',
};

/// Older installations can store regional language tags or obsolete values.
String? supportedLanguage(Object? value) {
  if (value is! String) return null;
  final code = value.trim().toLowerCase().split(RegExp('[-_]')).first;
  return names.containsKey(code) ? code : null;
}

/// The API uses English names even when the user sees native script.
const apiLanguages = {
  'en': 'English',
  'hi': 'Hindi',
  'kn': 'Kannada',
  'ml': 'Malayalam',
  'ta': 'Tamil',
  'te': 'Telugu',
};
const crops = ['maize', 'rice', 'soybean', 'tea'];
void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(Entry(await SharedPreferences.getInstance()));
}

class Krishi extends StatefulWidget {
  final Future<XFile?> Function(ImageSource)? pick;
  final SharedPreferences prefs;
  final Member? member;
  final Accounts? accounts;
  final Future<void> Function()? logout;
  final Cloud? cloud;
  final Future<void> Function()? migrate;
  const Krishi(
    this.prefs, {
    super.key,
    this.pick,
    this.member,
    this.accounts,
    this.logout,
    this.cloud,
    this.migrate,
  });
  @override
  State<Krishi> createState() => _KrishiState();
}

class _KrishiState extends State<Krishi> with WidgetsBindingObserver {
  int get owner => widget.member?.id ?? 0;
  String pref(String key) => owner == 0 ? key : '$owner.$key';
  static const field = MethodChannel('krishi/field');
  // Keep existing configured servers. Fresh installations never upload implicitly.
  late bool offline =
      owner > 0 ||
      (widget.prefs.getBool(pref('offline')) ??
          !widget.prefs.containsKey(pref('server')));
  XFile? pendingPhoto;
  Uint8List? pdfBytes;
  List<Uint8List> pdfPages = [];
  String? recentServerPhoto;
  String? get reportPhoto => offline ? report['photo'] : recentServerPhoto;
  Map? comparison;
  String? filter;
  bool listening = false;
  bool processingVoice = false;
  Timer? voiceTimeout;
  bool get micActive => listening || processingVoice;
  bool narrated = false;
  String heard = '';
  int attempt = 0;
  Future<void> stopVoice() async {
    attempt++;
    voiceTimeout?.cancel();
    if (mounted) {
      setState(() {
        listening = processingVoice = false;
        heard = '';
      });
    }
    try {
      await speech.cancel();
    } on PlatformException {
      /* Session already invalidated. */
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.paused ||
        state == AppLifecycleState.hidden) {
      if (micActive) {
        stopVoice();
      } else {
        attempt++;
      }
      if (narrated) audio.stop().catchError((_) => null);
    }
  }

  bool manual = false;
  late bool dark = widget.prefs.getBool(pref('dark')) ?? false;
  late bool large = widget.prefs.getBool(pref('large')) ?? false;
  bool stale = false;
  final town = TextEditingController();
  String locality = 'GPS', weatherPlace = 'GPS';
  String weatherTime = '';
  late int radius = widget.prefs.getInt(pref('km')) ?? 15;

  ({String key, DateTime time, List rows})? supplierCache;

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    nickname.dispose();
    host.dispose();
    town.dispose();
    historySearch.dispose();
    voiceTimeout?.cancel();
    if (micActive) speech.cancel();
    super.dispose();
  }

  late String code = supportedLanguage(widget.prefs.get(pref('lang'))) ?? 'en';
  late final host = TextEditingController(
    text: widget.prefs.getString(pref('server')) ?? 'http://127.0.0.1:8000',
  );
  late String page = widget.prefs.containsKey(pref('lang')) ? 'home' : 'intro';
  final speech = SpeechToText();
  final audio = FlutterTts();
  final messenger = GlobalKey<ScaffoldMessengerState>();
  late final nickname = TextEditingController(
    text: widget.prefs.getString(pref('nickname')) ?? widget.member?.name ?? '',
  );
  String crop = 'rice', back = 'home';
  bool busy = false;
  String? activity;
  Map _report = {};
  Map get report => _report;
  Diagnosis? _confirmed;
  bool _localReview = false;
  set report(Map value) {
    _report = value;
    _confirmed = null;
    _localReview = false;
  }

  Treatment? get treatment => treatmentFor(
    t,
    report,
    DateTime.now(),
    confirmed: _confirmed,
    localReview: _localReview,
  );
  List records = [], shops = [];
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    if (widget.logout != null && offline) refreshFarm();
  }

  Future<void> refreshFarm() async {
    try {
      final data = await loadRecords();
      if (mounted && offline) setState(() => records = data);
    } on PlatformException {
      if (mounted) fail();
    }
  }

  String forecast = '';
  final weatherCache = ForecastCache();
  final historySearch = TextEditingController();
  bool shopLookupFailed = false;
  late Uri shopSearch;

  Future<void> openMap(Uri uri) => run(() async {
    if (!await launchUrl(uri, mode: LaunchMode.externalApplication)) {
      throw Exception();
    }
  });
  late AppLocalizations t;
  List<String> get labels => [t.maize, t.rice, t.soybean, t.tea];
  String local(String key) => key == 'wheat'
      ? t.wheat
      : crops.contains(key)
      ? labels[crops.indexOf(key)]
      : key;
  void go(String next) => setState(() {
    if (micActive) stopVoice();
    if (!['preview', 'confirm'].contains(next)) pendingPhoto = null;
    if (next != 'report') heard = '';
    if (next != 'pdf') {
      pdfBytes = null;
      pdfPages = [];
    }
    page = next;
  });
  void previous() => go(switch (page) {
    'preview' => 'capture',
    'map' => 'shops',
    'compare' || 'pdf' || 'remove' => 'report',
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
      (widget.prefs.getString(pref('server')) ?? 'http://127.0.0.1:8000')
          .trim()
          .replaceFirst(RegExp(r'/+$'), '');
  Future<dynamic> getJson(Uri uri) async {
    final r = await http
        .get(
          uri,
          headers: {'User-Agent': 'CropSentry/0.3.1 academic field demo'},
        )
        .timeout(const Duration(seconds: 30));
    if (r.statusCode != 200) throw Exception();
    return jsonDecode(utf8.decode(r.bodyBytes));
  }

  Future<void> capture(ImageSource source, {bool photoFirst = false}) =>
      run(() async {
        final image = widget.pick != null
            ? await widget.pick!(source)
            : await ImagePicker().pickImage(
                source: source,
                maxWidth: 1600,
                maxHeight: 1600,
                imageQuality: 92,
              );
        if (image == null) return;
        if (offline) {
          pendingPhoto = image;
          go(photoFirst ? 'confirm' : 'preview');
          return;
        }
        final req = http.MultipartRequest('POST', Uri.parse('$base/scan/'));
        req.fields.addAll({'crop': crop, 'language': apiLanguages[code]!});
        req.files.add(await http.MultipartFile.fromPath('image', image.path));
        req.followRedirects = false;
        final response = await req.send().timeout(const Duration(seconds: 60));
        if (response.statusCode != 200) {
          await response.stream.drain<void>().timeout(
            const Duration(seconds: 20),
          );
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
        recentServerPhoto = image.path;
        report['created_at'] ??= DateTime.now().toIso8601String();
        back = 'home';
        go('report');
      });
  Future<void> analyse() => run(() async {
    try {
      final raw = await field.invokeMethod<String>('scan', {
        'owner': owner,
        'path': pendingPhoto!.path,
        'crop': crop,
        'timestamp': DateTime.now().toIso8601String(),
      });
      report = jsonDecode(raw!);
      records = [report, ...records];
      pendingPhoto = null;
      back = 'home';
      go('report');
    } on PlatformException catch (error) {
      messenger.currentState?.showSnackBar(
        SnackBar(
          content: Text(
            error.code == 'invalid' ? t.invalidPhoto : t.modelMissing,
          ),
        ),
      );
    }
  }, label: t.analysis);

  Future<void> openSaved(Map saved, String origin) => run(() async {
    final view = Map.of(saved);
    if (offline &&
        saved['status'] == 'uncertain' &&
        saved['rejection'] == null &&
        saved['id'] is String &&
        saved['photo'] != null) {
      try {
        final raw = await field.invokeMethod<String>('recheck', {
          'owner': owner,
          'id': saved['id'],
        });
        if (raw != null) view.addAll(jsonDecode(raw) as Map);
      } on PlatformException {
        // A missing photo or model must not hide a historical scan.
      } on MissingPluginException {
        // Older Field packages do not support a read-only recheck.
      }
    }
    if (!mounted) return;
    recentServerPhoto = null;
    report = view;
    back = origin;
    go('report');
  });

  Future<List> loadRecords() async {
    if (!offline) return await getJson(Uri.parse('$base/history/'));
    final rows = await field.invokeListMethod<String>('history', {
      'owner': owner,
    });
    return rows!.map((row) => jsonDecode(row)).toList();
  }

  Future<void> history() => run(() async {
    historySearch.clear();
    filter = null;
    records = await loadRecords();
    go('history');
  }, label: t.history);
  Future<void> nearby(bool weather, {bool refresh = false}) => run(() async {
    double north, east;
    if (manual) {
      final name = town.text.trim();
      if (name.length < 2) throw const FormatException();
      final reply = await getJson(
        Uri.https('geocoding-api.open-meteo.com', '/v1/search', {
          'name': name,
          'count': '1',
          'language': code,
        }),
      );
      final point = reply['results'][0];
      north = (point['latitude'] as num).toDouble();
      east = (point['longitude'] as num).toDouble();
      locality = [
        point['name'],
        point['admin1'],
        point['country'],
      ].whereType<String>().join(', ');
    } else {
      locality = "GPS";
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
      north = pos.latitude;
      east = pos.longitude;
    }
    // GPS and manual geocoding must pass the same checks before disclosure.
    if (!validCoordinates(north, east)) throw const FormatException();
    final lat = north.toStringAsFixed(3), lon = east.toStringAsFixed(3);
    if (weather) {
      final reading = await weatherCache.read(
        '$lat,$lon',
        DateTime.now(),
        () => getJson(
          Uri.https('api.open-meteo.com', '/v1/forecast', {
            'latitude': lat,
            'longitude': lon,
            'current': 'temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code',
            'timezone': 'auto',
            'daily': 'temperature_2m_min,temperature_2m_max,precipitation_sum,weather_code',
            'forecast_days': '7',
          }),
        ),
        refresh: refresh,
      );
      stale = reading.stale;
      weatherPlace = locality;
      weatherTime =
          weatherCache.timestamp?.toLocal().toString().split('.').first ?? '';
      final data = reading.data;
      final c = data['current'];
      forecast =
          "${weatherSymbol(c['weather_code'])}  ${c['time']}\n\n🌡  ${c['temperature_2m']} °C\n💧  ${c['relative_humidity_2m']} %\n🌧  ${c['precipitation']} mm\n🍃  ${c['wind_speed_10m']} km/h";
      final daily = data['daily'];
      forecast += '\n\n${t.forecastTitle}';
      for (var i = 0; i < daily['time'].length; i++) {
        forecast +=
            "\n${weatherSymbol(daily['weather_code']?[i])}  ${daily['time'][i]}\n${daily['temperature_2m_min'][i]}–${daily['temperature_2m_max'][i]} °C  ·  ${daily['precipitation_sum'][i]} mm";
      }
      go('weather');
    } else {
      final query = supplierQuery(radius, lat, lon);
      shopSearch = Uri.https('www.google.com', '/maps/search/', {
        'api': '1',
        'query': 'agricultural pesticide shops near $lat,$lon',
      });
      shopLookupFailed = false;
      final cached = supplierCache;
      if (cached != null &&
          cached.key == query &&
          !DateTime.now().isBefore(cached.time) &&
          DateTime.now().difference(cached.time).inMinutes < 15) {
        shops = cached.rows;
        go('shops');
        return;
      }
      shops = [];
      for (final host in ['overpass-api.de', 'overpass.kumi.systems']) {
        try {
          final response = await getJson(
            Uri.https(host, '/api/interpreter', {'data': query}),
          ).timeout(const Duration(seconds: 10));
          if (response['remark'] != null) throw const FormatException();
          final candidates = <Map>[];
          for (final item in response['elements'] as List) {
            if (item is! Map) continue;
            final point = item['center'] ?? item;
            if (point is! Map ||
                !validCoordinates(point['lat'], point['lon']) ||
                item['tags'] is! Map ||
                !isSupplier(item['tags']) ||
                (item['tags']['name'] != null &&
                    item['tags']['name'] is! String)) {
              continue;
            }
            final distance = Geolocator.distanceBetween(
              north,
              east,
              (point['lat'] as num).toDouble(),
              (point['lon'] as num).toDouble(),
            );
            if (!distance.isFinite || distance > radius * 1000) continue;
            final bearing = Geolocator.bearingBetween(
              north,
              east,
              (point['lat'] as num).toDouble(),
              (point['lon'] as num).toDouble(),
            );
            candidates.add({...item, 'distance': distance, 'bearing': bearing});
          }
          shops = candidates;
          shops.sort(
            (a, b) => (a['distance'] as double).compareTo(b['distance']),
          );
          supplierCache = (key: query, time: DateTime.now(), rows: shops);
          shopLookupFailed = false;
          break;
        } catch (_) {
          shopLookupFailed = true;
        }
      }
      go('shops');
    }
  }, label: weather ? t.weather : t.shops);
  String get summary => [
    describe(report),
    if (treatment case final plan?) plan.text(t),
  ].join('\n\n');
  String pestName(Map report) => switch (report['pest']) {
    'Fall armyworm' => t.armyworm,
    'Stem borer' => t.borer,
    'Tea mosquito bug' => t.teaBug,
    'Caterpillar or semilooper' => t.caterpillar,
    _ => '',
  };
  String inspectionFor(Map report) => switch (report['damage_type']) {
    'chewing' => t.checkLeaves,
    'punctures' => t.checkTea,
    _
        when report['crop'] == 'tea' &&
            report['status'] == 'uncertain' &&
            report['rejection'] != 'backing' =>
      t.teaPhoto,
    'dead_heart' || 'white_head' => t.checkShoot,
    _ => '',
  };
  String describe(Map report) {
    final d = report['damage_type'];
    final label = symptomLabel(t, d);
    final pest = pestName(report);
    final species = report['pest'] == 'Fall armyworm'
        ? ' (Spodoptera frugiperda)'
        : '';
    final cause = pest.isEmpty ? '' : '\n${t.probable} · $pest$species';
    final result = switch (report['status']) {
      'completed' =>
        '$label$cause\n${t.score} · ${confidenceText(report['confidence'])}',
      'uncertain' => rejectionText(t, report),
      'unsupported' => t.unsupported,
      _ => t.pending,
    };
    if (report['status'] == 'unsupported') {
      return "${local(report['crop'])} · #${report['id'] ?? report['scan_id']}\n$result";
    }
    final warning = report['crop'] == 'soybean' ? "\n${t.soyWarning}" : "";
    final inspection = inspectionFor(report);
    return "#${report['id'] ?? report['scan_id']}   ·   ${local(report['crop'])}\n${report['created_at'] ?? ''}\n${t.pilot}\n$result$warning\n\n${inspection.isEmpty ? '' : '$inspection\n'}${d == 'healthy' ? t.monitor : t.advice}";
  }

  /// Android renders localized text with system fonts and returns a real PDF.
  Future<void> previewPdf() => run(() async {
    Uint8List? overlay;
    if (!offline && report['status'] == 'completed') {
      try {
        final response = await http
            .get(
              Uri.parse(
                "$base/history/${report['id'] ?? report['scan_id']}/explanation",
              ),
            )
            .timeout(const Duration(seconds: 8));
        if (response.statusCode == 200) overlay = response.bodyBytes;
      } catch (_) {
        // A missing explanation should not prevent exporting the written report.
      }
    }
    final bytes = await field.invokeMethod<Uint8List>('pdf', {
      'text': overlay == null ? summary : '$summary\n\nGrad-CAM · ${t.focus}',
      'photo': reportPhoto,
      'overlay': overlay,
    });
    if (bytes == null ||
        bytes.length < 5 ||
        ascii.decode(bytes.take(5).toList()) != '%PDF-') {
      throw const FormatException();
    }
    pdfPages =
        await field.invokeListMethod<Uint8List>('previewPdf', {
          'bytes': bytes,
        }) ??
        [];
    if (pdfPages.isEmpty) throw const FormatException();
    pdfBytes = bytes;
    go('pdf');
  });

  Future<void> exportPdf(bool share) => run(() async {
    final bytes = pdfBytes!;
    if (share) {
      await SharePlus.instance.share(
        ShareParams(
          files: [XFile.fromData(bytes, mimeType: 'application/pdf')],
          fileNameOverrides: ['CropSentry.pdf'],
        ),
      );
    } else {
      await const MethodChannel('krishi/reports')
          .invokeMethod<bool>('save', {'pdf': bytes});
    }
  });

  Widget photograph(String path, {double height = 220}) => ClipRRect(
    borderRadius: BorderRadius.circular(18),
    child: Image.file(
      File(path),
      cacheWidth: 800,
      height: height,
      fit: BoxFit.contain,
      errorBuilder: (_, e, s) => Text(t.invalidPhoto),
    ),
  );

  Future<void> speak(String text) => run(() async {
    if (micActive) await stopVoice();
    if (await audio.setLanguage('$code-IN') != 1) throw Exception();
    narrated = true;
    if (await audio.speak(text) != 1) throw Exception();
  });
  Widget row(
    IconData icon,
    String title,
    VoidCallback action, {
    String? detail,
    String? thumbnail,
  }) => ListTile(
    subtitle: detail == null ? null : Text(detail),
    contentPadding: const EdgeInsets.symmetric(vertical: 3, horizontal: 14),
    leading: thumbnail == null
        ? Icon(
            icon,
            color: dark ? const Color(0xffade5bd) : const Color(0xff236045),
          )
        : ClipRRect(
            borderRadius: BorderRadius.circular(10),
            child: Image.file(
              File(thumbnail),
              width: 48,
              height: 48,
              cacheWidth: 112,
              fit: BoxFit.cover,
              errorBuilder: (_, e, s) => Icon(icon),
            ),
          ),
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
      style: TextStyle(
        fontSize: 30,
        height: 1.16,
        fontWeight: FontWeight.w700,
        color: dark ? const Color(0xffdef6dc) : const Color(0xff173f31),
      ),
    ),
  );
  Widget get language => Wrap(
    spacing: 10,
    children: [
      for (final n in names.entries)
        ChoiceChip(
          label: Text(
            n.value,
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
          selected: code == n.key,
          onSelected: (_) => setState(() => code = n.key),
        ),
    ],
  );
  Map<String, VoidCallback> get commands => {
    t.homeTab: () => go('home'),
    t.farmTab: history,
    t.shopTab: () => nearby(false),
    t.profile: () => go('settings'),
    t.scanTab: () => go('crop'),
    if (code == 'en') ...{
      'nearby shops': () => nearby(false),
      'find farm shops': () => nearby(false),
      'open scan history': history,
      if (page == 'report') 'read result': () => speak(narration),
    },
    t.voiceScan: () => go('crop'),
    t.voiceCrop: () => go('crop'),
    t.voiceHistory: history,
    t.voiceWeather: () => nearby(true),
    t.findShops: () => nearby(false),
    t.voiceShops: () => nearby(false),
    t.voiceLanguage: () => go('settings'),
    t.voiceBack: previous,
    t.voiceCamera: openCamera,
    t.voicePhoto: openCamera,
    if (page == 'preview') t.voiceAnalyse: analyse,
    if (page == 'report') ...{
      t.listenResult: () => speak(narration),
      if (treatment != null) t.treatment: () => speak(treatment!.text(t)),
      t.voiceExplain: () => speak(narration),
      t.voiceAdvice: () => speak(narration),
    },
    t.scan: () => go('crop'),
    t.crop: () => go('crop'),
    t.settings: () => go('settings'),
    t.languageLabel: () => go('settings'),
    if (page != 'home') t.backLabel: previous,
    if (page == 'preview') t.analysePhoto: analyse,
    if (page == 'report') t.report: () => speak(narration),
    for (final entry in names.entries)
      entry.value: () {
        widget.prefs.setString(pref('lang'), entry.key);
        setState(() => code = entry.key);
      },
    t.history: history,
    t.weather: () => nearby(true),
    t.shops: () => nearby(false),
    for (final key in crops)
      local(key): () {
        crop = key;
        go(page == 'confirm' && pendingPhoto != null ? 'preview' : 'capture');
      },
    t.openGallery: () => openSource(ImageSource.gallery),
    t.gallery: () => openSource(ImageSource.gallery),
    t.camera: openCamera,
  };
  String get narration => [
    local(report['crop']),
    ...summary.split('\n').skip(report['status'] == 'unsupported' ? 1 : 2),
  ].join('. ');
  void openCamera() => openSource(ImageSource.camera);
  void openSource(ImageSource source) {
    if (page == 'capture' || offline) {
      capture(source, photoFirst: page != 'capture');
    } else {
      go('crop');
      messenger.currentState?.showSnackBar(
        SnackBar(content: Text(t.cropFirst)),
      );
    }
  }

  void navigateTo(Map item) {
    final p = item['center'] ?? item;
    openMap(
      Uri.https('www.google.com', '/maps/dir/', {
        'api': '1',
        'destination': "${p['lat']},${p['lon']}",
      }),
    );
  }

  Future<void> listen() async {
    if (micActive || busy) return;
    final ticket = ++attempt;
    bool current() => mounted && ticket == attempt;
    setState(() {
      processingVoice = true;
      heard = '';
    });
    void error(String message) {
      if (!current()) return;
      stopVoice();
      messenger.currentState
        ?..hideCurrentSnackBar()
        ..showSnackBar(SnackBar(content: Text(message)));
    }

    // Initialization and locale discovery can stall before listening starts.
    voiceTimeout = Timer(const Duration(seconds: 30), () => error(t.micError));
    try {
      if (narrated) await audio.stop();
      if (!current()) return;
      if (!await speech.initialize(
        options: [SpeechToText.androidNoBluetooth],
      )) {
        error(t.micError);
        return;
      }
      if (!current()) return;
      // SpeechToText caches initialization across account and language changes.
      speech.errorListener = (e) => error(
        ['error_no_match', 'error_speech_timeout'].contains(e.errorMsg)
            ? t.voiceMiss
            : t.micError,
      );
      speech.statusListener = (status) {
        if (!current()) return;
        if (status == 'listening' || status == 'notListening') {
          setState(() {
            listening = status == 'listening';
            processingVoice = !listening;
          });
        }
      };
      final ids = await speech.locales();
      if (!current()) return;
      final id = preferredSpeechLocale(code, ids.map((e) => e.localeId));
      if (id == null) {
        error(t.speechUnavailable);
        return;
      }
      voiceTimeout?.cancel();
      voiceTimeout = Timer(
        const Duration(seconds: 19),
        () => error(t.voiceMiss),
      );
      await speech.listen(
        listenOptions: SpeechListenOptions(
          localeId: id,
          listenFor: const Duration(seconds: 15),
          pauseFor: const Duration(seconds: 4),
          partialResults: true,
        ),
        onResult: (r) {
          if (!current()) return;
          if (!r.finalResult) {
            setState(() => heard = r.recognizedWords);
            return;
          }
          final words = speechKey(r.recognizedWords);
          for (final entry in commands.entries) {
            if (words.isNotEmpty && words == speechKey(entry.key)) {
              attempt++;
              voiceTimeout?.cancel();
              setState(() {
                listening = processingVoice = false;
                heard = '';
              });
              entry.value();
              return;
            }
          }
          error(t.voiceMiss);
        },
      );
    } catch (_) {
      error(t.micError);
    }
  }

  Widget navigation() {
    final tabs = [t.homeTab, t.farmTab, t.scanTab, t.shopTab, t.profile];
    final icons = [
      Icons.home_rounded,
      Icons.grass,
      Icons.center_focus_strong,
      Icons.storefront,
      Icons.person_outline,
    ];
    final actions = <VoidCallback>[
      () => go('home'),
      history,
      () => go('crop'),
      () => nearby(false),
      () => go('settings'),
    ];
    final index = [
      'home',
      'history',
      'crop',
      'shops',
      'settings',
    ].indexOf(page);
    return Material(
      color: dark ? const Color(0xff1b372c) : Colors.white,
      child: SafeArea(
        top: false,
        child: Row(
          children: [
            for (int i = 0; i < tabs.length; i++)
              Expanded(
                child: Semantics(
                  selected: i == index,
                  button: true,
                  child: InkWell(
                    onTap: busy ? null : actions[i],
                    child: Padding(
                      padding: const EdgeInsets.symmetric(vertical: 8),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Container(
                            padding: const EdgeInsets.symmetric(
                              vertical: 6,
                              horizontal: 10,
                            ),
                            decoration: BoxDecoration(
                              borderRadius: BorderRadius.circular(18),
                              color: i == 2
                                  ? emerald
                                  : i == index
                                  ? mint
                                  : Colors.transparent,
                            ),
                            child: Icon(
                              icons[i],
                              size: i == 2 ? 28 : 23,
                              color: i == 2
                                  ? Colors.white
                                  : i == index
                                  ? forest
                                  : null,
                            ),
                          ),
                          Text(
                            tabs[i],
                            textAlign: TextAlign.center,
                            style: const TextStyle(
                              fontSize: 12,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }

  Widget farmCounts() {
    final damage = records
        .where(
          (r) =>
              r['status'] == 'completed' &&
              [
                'chewing',
                'dead_heart',
                'white_head',
                'punctures',
              ].contains(r['damage_type']),
        )
        .length;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              '${records.length} · ${t.history}',
              style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 18),
            ),
            Text('$damage · ${t.probable}'),
            for (final key in crops)
              if (records.any((r) => r['crop'] == key))
                Padding(
                  padding: const EdgeInsets.only(top: 10),
                  child: Row(
                    children: [
                      Expanded(child: Text(local(key))),
                      Expanded(
                        child: LinearProgressIndicator(
                          value:
                              records.where((r) => r['crop'] == key).length /
                              records.length,
                          minHeight: 8,
                          borderRadius: BorderRadius.circular(5),
                        ),
                      ),
                      Text(
                        "   ${records.where((r) => r['crop'] == key).length}",
                      ),
                    ],
                  ),
                ),
          ],
        ),
      ),
    );
  }

  Widget treatmentCard(Treatment plan) {
    final species = plan.requiredDiagnosis;
    return Card(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(14, 14, 14, 4),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                const Icon(Icons.eco_outlined),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    t.treatment,
                    style: const TextStyle(
                      fontSize: 17,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Text(
              '${t.probable} · ${pestName(report)}',
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
            const SizedBox(height: 4),
            Text(plan.guidance),
            const SizedBox(height: 8),
            if (plan.label == null) Text(plan.guidanceText(t)),
            if (species != null && plan.diagnosis != null)
              ExpansionTile(
                tilePadding: EdgeInsets.zero,
                title: Text(t.ipmReview),
                children: [
                  CheckboxListTile(
                    contentPadding: EdgeInsets.zero,
                    value: _confirmed == species,
                    title: Text(t.ipmConfirm),
                    subtitle: Text(plan.diagnosis!),
                    onChanged: (v) => setState(() {
                      _confirmed = v == true ? species : null;
                      _localReview = false;
                    }),
                  ),
                  CheckboxListTile(
                    contentPadding: EdgeInsets.zero,
                    value: _localReview,
                    title: Text(t.ipmLocal),
                    onChanged: _confirmed == species
                        ? (v) => setState(() => _localReview = v == true)
                        : null,
                  ),
                ],
              ),
            if (plan.label != null)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 8),
                child: Semantics(
                  liveRegion: true,
                  child: Text(plan.guidanceText(t)),
                ),
              ),
            Text(plan.provenance(t), style: const TextStyle(fontSize: 13)),
            shopAction(),
          ],
        ),
      ),
    );
  }

  Widget shopAction() => TextButton.icon(
    onPressed: () => nearby(false),
    icon: const Icon(Icons.storefront),
    label: Text(t.findShops),
  );

  Widget decisionCard() {
    final complete = report['status'] == 'completed';
    final healthy = complete && report['damage_type'] == 'healthy';
    final value = report['confidence'];
    final accent = !complete
        ? (dark ? const Color(0xffffce72) : const Color(0xff805006))
        : healthy
        ? (dark ? const Color(0xff95ebbd) : emerald)
        : (dark ? const Color(0xffffae99) : const Color(0xff982e23));
    final label = complete
        ? symptomLabel(t, report['damage_type'])
        : report['status'] == 'unsupported'
        ? t.unsupported
        : t.uncertain;
    final pest = complete ? pestName(report) : '';
    final photo = reportPhoto;
    final inspection = inspectionFor(report);
    final bold = TextStyle(
      color: accent,
      fontWeight: FontWeight.w800,
      fontSize: 18,
    );
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Card(
          color: Color.alphaBlend(
            accent.withValues(alpha: dark ? .15 : .10),
            dark ? const Color(0xff152720) : Colors.white,
          ),
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            local(report['crop']),
                            style: bold.copyWith(fontSize: 24),
                          ),
                          const SizedBox(height: 8),
                          if (complete && !healthy) Text(t.observed),
                          Text(label, style: bold),
                          if (pest.isNotEmpty) ...[
                            const SizedBox(height: 8),
                            Text(t.probable),
                            Text(pest, style: bold),
                          ],
                        ],
                      ),
                    ),
                    const SizedBox(width: 8),
                    if (complete &&
                        value is num &&
                        value.isFinite &&
                        value >= 0 &&
                        value <= 1)
                      Semantics(
                        excludeSemantics: true,
                        label: t.confidenceLabel,
                        value: confidenceText(value),
                        child: SizedBox(
                          width: 102,
                          child: Column(
                            children: [
                              SizedBox.square(
                                dimension: 78,
                                child: Stack(
                                  alignment: Alignment.center,
                                  children: [
                                    Positioned.fill(
                                      child: CircularProgressIndicator(
                                        value: value.toDouble(),
                                        strokeWidth: 6,
                                        color: accent,
                                        backgroundColor: accent.withValues(
                                          alpha: .15,
                                        ),
                                      ),
                                    ),
                                    Padding(
                                      padding: const EdgeInsets.all(6),
                                      child: FittedBox(
                                        fit: BoxFit.scaleDown,
                                        child: Text(
                                          confidenceText(value),
                                          style: bold,
                                        ),
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                              const SizedBox(height: 9),
                              Text(
                                t.confidenceLabel,
                                textAlign: TextAlign.center,
                                style: const TextStyle(fontSize: 13),
                              ),
                            ],
                          ),
                        ),
                      )
                    else
                      Icon(
                        complete ? Icons.eco_outlined : Icons.help_outline,
                        color: accent,
                        size: 40,
                      ),
                  ],
                ),
                if (report['status'] == 'uncertain') ...[
                  const SizedBox(height: 8),
                  Text(rejectionText(t, report).split('\n').skip(1).join('\n')),
                ],
              ],
            ),
          ),
        ),
        if (photo != null)
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 6),
            child: photograph(photo, height: 144),
          ),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  t.nextAction,
                  style: const TextStyle(
                    fontWeight: FontWeight.w800,
                    fontSize: 17,
                  ),
                ),
                const SizedBox(height: 6),
                Text(
                  [
                    if (inspection.isNotEmpty) inspection,
                    if (report['crop'] == 'soybean') t.soyWarning,
                    healthy ? t.monitor : t.advice,
                  ].join(' '),
                ),
                if (complete)
                  Text(t.pilot, style: const TextStyle(fontSize: 13)),
              ],
            ),
          ),
        ),
        const SizedBox(height: 6),
        FilledButton.icon(
          onPressed: () => speak(narration),
          icon: const Icon(Icons.volume_up_outlined),
          label: Text(t.listenResult),
        ),
        Wrap(
          alignment: WrapAlignment.center,
          spacing: 8,
          children: [
            if (treatment == null) shopAction(),
            TextButton.icon(
              onPressed: previewPdf,
              icon: const Icon(Icons.picture_as_pdf_outlined),
              label: const Text('PDF'),
            ),
          ],
        ),
      ],
    );
  }

  List<Widget> body() {
    switch (page) {
      case 'intro':
        return [
          const SizedBox(height: 48),
          const ClipRRect(
            borderRadius: BorderRadius.all(Radius.circular(22)),
            child: FieldHeader(),
          ),
          heading(t.intro),
          language,
          const SizedBox(height: 32),
          primary(t.start, () {
            widget.prefs.setString(pref('lang'), code);
            go('home');
          }),
        ];
      case 'confirm':
      case 'crop':
        return [
          if (page == 'confirm') photograph(pendingPhoto!.path),
          heading(t.crop),
          for (final key in crops)
            Card(
              clipBehavior: Clip.antiAlias,
              child: ListTile(
                contentPadding: const EdgeInsets.symmetric(
                  horizontal: 18,
                  vertical: 8,
                ),
                leading: ClipRRect(
                  borderRadius: BorderRadius.circular(14),
                  child: Image.asset(
                    'assets/field/$key.jpg',
                    width: 56,
                    height: 56,
                    fit: BoxFit.cover,
                    excludeFromSemantics: true,
                  ),
                ),
                title: Text(
                  local(key),
                  style: const TextStyle(fontWeight: FontWeight.w600),
                ),
                subtitle: key == 'tea' ? Text(t.teaPhoto) : null,
                trailing: const Icon(Icons.chevron_right),
                onTap: commands[local(key)],
              ),
            ),
        ];
      case 'capture':
        return [
          heading(local(crop)),
          ClipRRect(
            borderRadius: BorderRadius.circular(22),
            child: Image.asset(
              'assets/field/$crop.jpg',
              height: 115,
              fit: BoxFit.cover,
              excludeFromSemantics: true,
            ),
          ),
          const SizedBox(height: 14),
          Text(t.pilot),
          Text(t.intro),
          Text(switch (crop) {
            'tea' => t.teaPhoto,
            'soybean' => t.soyWarning,
            _ => t.photoTip,
          }),
          const SizedBox(height: 28),
          primary(t.camera, () => capture(ImageSource.camera)),
          row(
            Icons.photo_library_outlined,
            t.gallery,
            () => capture(ImageSource.gallery),
          ),
          Text(offline ? t.onDevice : base),
        ];
      case 'preview':
        return [
          heading(t.preview),
          photograph(pendingPhoto!.path),
          row(Icons.edit_outlined, local(crop), () => go('confirm')),
          Text(
            crop == 'tea'
                ? t.teaPhoto
                : crop == 'soybean'
                ? t.soyWarning
                : t.photoTip,
          ),
          Text(t.offlineHint),
          const SizedBox(height: 16),
          primary(t.analysePhoto, analyse),
          row(
            Icons.camera_alt_outlined,
            t.camera,
            () => capture(ImageSource.camera),
          ),
          row(
            Icons.photo_library_outlined,
            t.gallery,
            () => capture(ImageSource.gallery),
          ),
          row(Icons.arrow_back, t.backLabel, previous),
        ];
      case 'history':
        final matches = historyMatches(
          records,
          filter,
          historySearch.text,
          local,
          (r) => '${symptomLabel(t, r["damage_type"])} ${pestName(r)}',
        );
        return [
          heading(t.history),
          Text(offline ? t.onDevice : base),
          if (records.isNotEmpty)
            Wrap(
              spacing: 6,
              children: [
                for (final key in crops)
                  FilterChip(
                    label: Text(local(key)),
                    selected: filter == key,
                    onSelected: (selected) =>
                        setState(() => filter = selected ? key : null),
                  ),
              ],
            ),
          if (records.isEmpty) Text(t.empty),
          if (records.isNotEmpty)
            TextFormField(
              controller: historySearch,
              decoration: InputDecoration(
                prefixIcon: const Icon(Icons.search),
                labelText: t.historySearch,
                suffixIcon: historySearch.text.isEmpty && filter == null
                    ? null
                    : IconButton(
                        tooltip: t.resetSearch,
                        icon: const Icon(Icons.clear),
                        onPressed: () => setState(() {
                          historySearch.clear();
                          filter = null;
                        }),
                      ),
              ),
              onChanged: (_) => setState(() {}),
            ),
          if (records.isNotEmpty && matches.isEmpty)
            Semantics(liveRegion: true, child: Text(t.noHistoryMatches)),
          for (final r in matches)
            row(
              Icons.article_outlined,
              "${local(r['crop'])}  ·  #${r['id']}\n${r['created_at'].toString().split('T').first}",
              () => openSaved(r, 'history'),
              thumbnail: offline ? r['photo'] : null,
            ),
        ];
      case 'compare':
        return [
          heading(t.compare),
          for (final item in [report, comparison!]) ...[
            if (offline && item['photo'] != null) photograph(item['photo']),
            Text(describe(item)),
            const Divider(height: 32),
          ],
        ];
      case 'remove':
        return [
          heading('${t.removeScan}?'),
          Text(summary),
          row(Icons.arrow_back, t.backLabel, previous),
          primary(
            t.removeScan,
            () => run(() async {
              if (await field.invokeMethod<bool>('delete', {
                    'owner': owner,
                    'id': report['id'],
                  }) !=
                  true) {
                throw Exception();
              }
              records = await loadRecords();
              report = {};
              comparison = null;
              go('history');
            }),
          ),
        ];
      case 'pdf':
        return [
          heading('CropSentry · PDF'),
          for (final png in pdfPages)
            Padding(
              padding: const EdgeInsets.only(bottom: 12),
              child: InteractiveViewer(
                maxScale: 4,
                child: Image.memory(
                  png,
                  semanticLabel: summary,
                  errorBuilder: (_, e, s) => Text(t.failed),
                ),
              ),
            ),
          row(Icons.download_outlined, t.save, () => exportPdf(false)),
          row(Icons.share_outlined, t.share, () => exportPdf(true)),
        ];
      case 'report':
        return [
          Text(
            t.report,
            style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 18),
          ),
          decisionCard(),
          if (treatment case final plan?) treatmentCard(plan),
          ExpansionTile(
            title: Text(t.details),
            children: [
              if (offline) Text(t.localSaved),
              if (offline) Text(t.offlineHint),
              if (!offline && report['status'] == 'completed')
                row(Icons.layers_outlined, 'Grad-CAM', () => go('cam')),

              Padding(
                padding: const EdgeInsets.all(12),
                child: Text(modelDetails(t, report)),
              ),
            ],
          ),
          if (owner > 0)
            row(
              Icons.flag_outlined,
              t.flag,
              () => run(() async {
                await widget.accounts!.flag(owner, report['id']);
                messenger.currentState?.showSnackBar(
                  SnackBar(content: Text('✓ ${t.flag}')),
                );
              }),
            ),
          row(
            Icons.download_outlined,
            t.save,
            () => run(() async {
              await const MethodChannel('krishi/reports')
                  .invokeMethod<bool>('save', {'text': 'CropSentry\n$summary'});
            }),
          ),
          row(
            Icons.share_outlined,
            t.share,
            () => run(() async {
              await SharePlus.instance.share(
                ShareParams(text: 'CropSentry\n$summary'),
              );
            }, label: t.share),
          ),

          row(
            Icons.history,
            t.compare,
            () => run(() async {
              final rows = await loadRecords();
              final index = rows.indexWhere(
                (r) => r['id'] == (report['id'] ?? report['scan_id']),
              );
              comparison = index < 0
                  ? null
                  : rows
                        .skip(index + 1)
                        .where((r) => r['crop'] == report['crop'])
                        .firstOrNull;
              if (comparison == null) {
                messenger.currentState?.showSnackBar(
                  SnackBar(content: Text(t.empty)),
                );
              } else {
                go('compare');
              }
            }),
          ),

          if (offline)
            row(Icons.delete_outline, t.removeScan, () => go('remove')),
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
          if (widget.logout != null) ...[
            heading(t.profile),
            if (owner > 0)
              TextField(
                controller: nickname,
                maxLength: 40,
                decoration: InputDecoration(
                  labelText: t.userName,
                  helperText: widget.cloud == null ? widget.member!.name : null,
                  prefixIcon: const Icon(Icons.badge_outlined),
                ),
              ),
            Card(
              child: ListTile(
                leading: Icon(
                  widget.cloud != null
                      ? Icons.cloud_done_outlined
                      : Icons.phone_android,
                ),
                title: Text(
                  widget.cloud != null
                      ? t.cloudInfo
                      : owner == 0
                      ? t.guestNote
                      : widget.migrate != null
                      ? t.deviceAccount
                      : t.localOnly,
                ),
              ),
            ),
            if (widget.migrate != null)
              row(
                Icons.cloud_upload_outlined,
                t.migrate,
                () => run(widget.migrate!),
              ),
            row(
              Icons.logout,
              t.signOut,
              () => run(() async {
                if (micActive) await speech.cancel();
                try {
                  if (narrated) await audio.stop();
                } finally {
                  await widget.logout!();
                }
              }),
            ),
            if (owner > 0) row(Icons.copy, t.importGuest, () => go('import')),
          ],
          heading(t.settings),
          SwitchListTile(
            title: Text(t.darkMode),
            value: dark,
            onChanged: (v) {
              widget.prefs.setBool(pref('dark'), v);
              setState(() => dark = v);
            },
          ),
          SwitchListTile(
            title: Text(t.larger),
            value: large,
            onChanged: (v) {
              widget.prefs.setBool(pref('large'), v);
              setState(() => large = v);
            },
          ),
          SwitchListTile(
            title: const Text('GPS'),
            value: !manual,
            onChanged: (value) => setState(() => manual = !value),
          ),
          if (manual)
            TextField(
              controller: town,
              decoration: InputDecoration(labelText: t.place),
            ),
          Text(t.shops),
          Wrap(
            spacing: 8,
            children: [
              for (final km in [5, 15, 30])
                ChoiceChip(
                  label: Text('$km km'),
                  selected: radius == km,
                  onSelected: (_) => setState(() {
                    radius = km;
                    widget.prefs.setInt(pref("km"), km);
                  }),
                ),
            ],
          ),
          if (owner == 0)
            SwitchListTile(
              title: Text(t.onDevice),
              subtitle: Text(t.offlineHint),
              value: offline,
              onChanged: (value) {
                widget.prefs.setBool(pref('offline'), value);
                setState(() {
                  records = [];
                  offline = value;
                });
                if (value) refreshFarm();
              },
            ),
          language,
          const SizedBox(height: 24),
          if (owner == 0)
            TextField(
              controller: host,
              decoration: InputDecoration(
                labelText: t.server,
                border: const OutlineInputBorder(),
              ),
            ),
          const SizedBox(height: 20),
          primary(
            t.save,
            () => run(() async {
              if (owner > 0) {
                if (!validProfileName(nickname.text)) {
                  fail();
                  return;
                }
                await widget.prefs.setString(
                  pref('nickname'),
                  nickname.text.trim(),
                );
              }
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
              if (owner == 0) widget.prefs.setString(pref('server'), address);
              await widget.prefs.setString(pref('lang'), code);
              if (widget.cloud != null) {
                await widget.cloud!.save(
                  widget.accounts!,
                  widget.prefs,
                  widget.member!,
                  code,
                );
              }
              if (mounted) go('home');
            }),
          ),
        ];
      case 'import':
        return [
          heading(t.importGuest),
          Text(t.guestNote),
          if (widget.cloud != null) Text(t.cloudInfo),
          primary(
            t.importGuest,
            () => run(() async {
              final count = await field.invokeMethod<int>('importGuest', {
                'owner': owner,
              });
              records = await loadRecords();
              go('history');
              messenger.currentState?.showSnackBar(
                SnackBar(content: Text('$count · ${t.history}')),
              );
            }),
          ),
          row(Icons.arrow_back, t.backLabel, previous),
        ];
      case 'help':
        return [
          heading(t.help),
          Text(t.micNotice),
          Text(
            '${t.intro}\n\n${t.advice}\n\n${t.focus}\n\n${t.voice}\n${commands.keys.join(" · ")}',
          ),
          row(Icons.volume_up, t.help, () => speak(t.intro)),
          FutureBuilder<String>(
            future: rootBundle.loadString('assets/field/credits.txt'),
            builder: (_, value) => Text(value.data ?? ''),
          ),
        ];
      case 'weather':
        return [
          heading(t.weather),
          if (stale)
            Card(
              child: ListTile(
                leading: const Icon(Icons.update),
                title: Text(t.stale),
              ),
            ),
          Text('$weatherPlace · $weatherTime'),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(18),
              child: Text(
                forecast,
                style: const TextStyle(fontSize: 20, height: 1.6),
              ),
            ),
          ),
          row(Icons.refresh, t.retry, () => nearby(true, refresh: true)),
          row(
            Icons.open_in_new,
            'Open-Meteo · CC BY 4.0',
            () => openMap(Uri.parse('https://open-meteo.com/')),
          ),
        ];
      case 'map':
        return [
          heading(t.areaMap),
          ServiceMap(
            places: shops,
            radius: radius,
            fallback: t.shops,
            navigate: navigateTo,
          ),
          Text(t.unverified),
          const Text('© OpenStreetMap contributors · Overpass'),
        ];
      case 'shops':
        return [
          heading(t.shops),
          Text(t.unverified),
          Text(locality),
          Text('$radius km · © OpenStreetMap contributors · Overpass'),
          if (shops.isNotEmpty)
            row(Icons.explore_outlined, t.areaMap, () => go('map')),
          if (shops.isEmpty) Text(shopLookupFailed ? t.failed : t.empty),
          Wrap(
            spacing: 8,
            children: [
              for (final km in [5, 15, 30])
                ActionChip(
                  label: Text('$km km'),
                  onPressed: () {
                    radius = km;
                    widget.prefs.setInt(pref('km'), km);
                    nearby(false);
                  },
                ),
            ],
          ),
          row(Icons.refresh, t.retry, () {
            supplierCache = null;
            nearby(false);
          }),
          row(Icons.map_outlined, 'Google Maps', () => openMap(shopSearch)),
          for (final item in shops)
            row(
              Icons.directions_outlined,
              item['tags']['name'] ?? t.shops,
              () => navigateTo(item),
              detail:
                  "${(item['distance'] / 1000).toStringAsFixed(1)} km  ${item['tags']['phone'] ?? item['tags']['contact:phone'] ?? ''}",
            ),
        ];
      default:
        return [
          Row(
            children: [
              Icon(
                offline ? Icons.offline_pin : Icons.cloud_done_outlined,
                color: dark ? mint : emerald,
                size: 18,
              ),
              const SizedBox(width: 6),
              Expanded(
                child: Text(
                  offline ? t.onDevice : base,
                  style: const TextStyle(fontWeight: FontWeight.w600),
                ),
              ),
            ],
          ),
          if (widget.member != null) heading('${t.welcome}, ${nickname.text}'),
          const SizedBox(height: 14),
          HarvestBanner(t.scan, t.intro, t.crop, () => go('crop')),
          if (offline) ...[
            const SizedBox(height: 10),
            Row(
              children: [
                Expanded(
                  child: FilledButton.icon(
                    onPressed: () =>
                        capture(ImageSource.camera, photoFirst: true),
                    icon: const Icon(Icons.photo_camera_outlined),
                    label: Text(t.camera),
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: OutlinedButton.icon(
                    style: OutlinedButton.styleFrom(
                      minimumSize: const Size(48, 54),
                    ),
                    onPressed: () =>
                        capture(ImageSource.gallery, photoFirst: true),
                    icon: const Icon(Icons.photo_library_outlined),
                    label: Text(t.gallery),
                  ),
                ),
              ],
            ),
          ],
          const SizedBox(height: 12),
          Card(
            child: Column(
              children: [
                row(Icons.history, t.history, history),
                row(
                  Icons.cloud_outlined,
                  t.weather,
                  () => nearby(true),
                  detail: forecast.isEmpty
                      ? null
                      : '${stale ? t.stale : ""} ${forecast.split("\n").take(3).join(" ")}',
                ),
                row(Icons.storefront, t.shops, () => nearby(false)),
              ],
            ),
          ),
          const SizedBox(height: 14),
          LayoutBuilder(
            builder: (context, c) => Wrap(
              spacing: 10,
              runSpacing: 8,
              children: [
                for (final key in crops)
                  SizedBox(
                    width: (c.maxWidth - 10) / 2,
                    child: Card(
                      clipBehavior: Clip.antiAlias,
                      child: InkWell(
                        onTap: commands[local(key)],
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            Image.asset(
                              'assets/field/$key.jpg',
                              fit: BoxFit.cover,
                              height: 86,
                              cacheWidth: 450,
                              excludeFromSemantics: true,
                            ),
                            Padding(
                              padding: const EdgeInsets.all(12),
                              child: Text(
                                local(key),
                                style: const TextStyle(
                                  fontWeight: FontWeight.bold,
                                  fontSize: 16,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
              ],
            ),
          ),
          if (records.isNotEmpty) ...[
            farmCounts(),
            for (final r in records.take(2))
              row(
                Icons.article_outlined,
                local(r['crop']),
                () => openSaved(r, 'home'),
                detail: r['created_at'],
                thumbnail: offline ? r['photo'] : null,
              ),
          ],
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
    themeMode: dark ? ThemeMode.dark : ThemeMode.light,
    darkTheme: harvest(true),
    builder: (context, child) {
      final media = MediaQuery.of(context);
      return MediaQuery(
        data: large
            ? media.copyWith(
                textScaler: media.textScaler.clamp(minScaleFactor: 1.2),
              )
            : media,
        child: child!,
      );
    },
    theme: harvest(false),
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
            bottomNavigationBar:
                ['home', 'history', 'crop', 'shops', 'settings'].contains(page)
                ? navigation()
                : null,
            appBar: AppBar(
              backgroundColor: Colors.transparent,
              leading: root
                  ? null
                  : BackButton(onPressed: busy ? null : previous),
              title: const Brand(),
              actions: [
                if (!busy && page != 'intro')
                  IconButton(
                    tooltip: micActive ? t.stopVoice : t.voice,
                    onPressed: micActive
                        ? stopVoice
                        : () async {
                            if (!(widget.prefs.getBool(pref('micNotice')) ??
                                false)) {
                              final accepted = await showDialog<bool>(
                                context: context,
                                builder: (dialog) => AlertDialog(
                                  title: Text(t.voice),
                                  content: Text(t.micNotice),
                                  actions: [
                                    TextButton(
                                      onPressed: () =>
                                          Navigator.pop(dialog, false),
                                      child: Text(t.backLabel),
                                    ),
                                    FilledButton(
                                      onPressed: () =>
                                          Navigator.pop(dialog, true),
                                      child: Text(t.voice),
                                    ),
                                  ],
                                ),
                              );
                              if (accepted != true || !mounted) return;
                              await widget.prefs.setBool(
                                pref('micNotice'),
                                true,
                              );
                            }
                            if (mounted) await listen();
                          },
                    icon: Icon(
                      micActive ? Icons.stop_circle_outlined : Icons.mic_none,
                    ),
                  ),
              ],
            ),
            bottomSheet: micActive
                ? SafeArea(
                    child: Card(
                      child: ListTile(
                        leading: TweenAnimationBuilder<double>(
                          duration: const Duration(milliseconds: 400),
                          tween: Tween(begin: .45, end: 1),
                          builder: (_, value, child) =>
                              Transform.scale(scale: value, child: child),
                          child: Icon(listening ? Icons.mic : Icons.hearing),
                        ),
                        title: Semantics(
                          liveRegion: true,
                          child: Text(
                            listening ? t.listeningNow : t.processingVoice,
                          ),
                        ),
                        subtitle: Text(
                          heard,
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                        ),

                        trailing: IconButton(
                          onPressed: stopVoice,
                          tooltip: t.stopVoice,
                          icon: const Icon(Icons.close),
                        ),
                      ),
                    ),
                  )
                : null,
            body: SafeArea(
              child: ListView(
                key: ValueKey((page, busy)),
                padding: const EdgeInsets.all(22),
                children: busy
                    ? [
                        const ExcludeSemantics(
                          child: LinearProgressIndicator(),
                        ),
                        Semantics(
                          liveRegion: true,
                          child: heading(activity ?? t.working),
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
