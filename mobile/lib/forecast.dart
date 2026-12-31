/// A single location stays in memory. Never reuse a different farm's weather.
class ForecastCache {
  DateTime? get timestamp => _last?.at;
  ({String key, DateTime at, Map data})? _last;

  // A slow response must not replace the newer location or observation.
  int _request = 0;
  Future<({Map data, bool stale})> read(
    String key,
    DateTime now,
    Future<dynamic> Function() fetch, {
    bool refresh = false,
  }) async {
    final request = ++_request;
    final old = _last;
    final usable =
        old != null &&
        old.key == key &&
        !now.isBefore(old.at) &&
        now.day == old.at.day &&
        now.difference(old.at) < const Duration(hours: 2);
    if (!refresh &&
        usable &&
        now.difference(old.at) < const Duration(minutes: 15)) {
      return (data: old.data, stale: false);
    }
    try {
      final data = await fetch();
      if (data is! Map) throw const FormatException();
      final current = data['current'];
      final daily = data['daily'];
      if (current is! Map ||
          current['time'] is! String ||
          daily is! Map ||
          daily['time'] is! List ||
          daily['time'].length != 7 ||
          !daily['time'].every((v) => v is String)) {
        throw const FormatException();
      }
      for (final key in [
        'temperature_2m',
        'relative_humidity_2m',
        'precipitation',
        'wind_speed_10m',
      ]) {
        final value = current[key];
        if (value is! num || !value.isFinite) throw const FormatException();
      }
      if (current['relative_humidity_2m'] < 0 ||
          current['relative_humidity_2m'] > 100 ||
          current['wind_speed_10m'] < 0 ||
          current['precipitation'] < 0) {
        throw const FormatException();
      }
      for (final key in [
        'temperature_2m_min',
        'temperature_2m_max',
        'precipitation_sum',
        if (daily['weather_code'] != null) 'weather_code',
      ]) {
        final values = daily[key];
        if (values is! List ||
            values.length != 7 ||
            values.any((v) => v is! num || !v.isFinite)) {
          throw const FormatException();
        }
      }
      for (int i = 0; i < 7; i++) {
        if (daily['temperature_2m_min'][i] > daily['temperature_2m_max'][i] ||
            daily['precipitation_sum'][i] < 0) {
          throw const FormatException();
        }
      }
      if (request == _request) {
        _last = (key: key, at: now, data: data);
      }
      return (data: data, stale: false);
    } on Exception {
      if (usable) return (data: old.data, stale: true);
      rethrow;
    }
  }
}
