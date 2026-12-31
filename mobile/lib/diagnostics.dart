import 'l10n/app_localizations.dart';

/// Preserve small differences from certainty when rounding high scores.
String confidenceText(Object? n) {
  if (n is! num || !n.isFinite || n < 0 || n > 1) return '—';
  if (n < 1 && n >= .9995) return '>99.9%';
  return '${(100 * n).toStringAsFixed(1)}%';
}

String symptomLabel(AppLocalizations t, Object? label) => switch (label) {
  'healthy' => t.healthy,
  'non_insect' => t.other,
  'chewing' => t.chewing,
  'punctures' => t.punctures,
  'dead_heart' => t.deadHeart,
  'white_head' => t.whiteHead,
  _ => t.uncertain,
};

/// Legacy records can be missing all diagnostics. Never infer a cause from a
/// missing confidence, which can mean several different checks stopped the scan.
String rejectionText(AppLocalizations t, Map report) {
  final reason = report['rejection'];
  final message = switch (reason) {
    'size' => t.tooSmall,
    'contrast' => t.poorContrast,
    'backing' => t.teaPhoto,
    'similarity' => t.unfamiliar,
    'score' => t.weakScore,
    _ => t.noReason,
  };
  return [
    t.uncertain,
    if (report['replay'] == true) t.replayNote,
    message,
    if (reason == 'similarity' || reason == 'score') t.limitedDamage,
  ].join('\n');
}

String modelDetails(AppLocalizations t, Map report) {
  final d = report['diagnostics'];
  final lines = <String>[
    [
      if ((report['id'] ?? report['scan_id']) != null)
        '#${report['id'] ?? report['scan_id']}',
      if (report['created_at'] is String &&
          report['created_at'].trim().isNotEmpty)
        report['created_at'],
    ].join(' · '),
    if (report['model'] is String) report['model'],
    if (report['replay'] == true) t.replayNote,
  ];
  bool score(Object? value) =>
      value is num && value.isFinite && value >= 0 && value <= 1;
  bool cosine(Object? value) =>
      value is num && value.isFinite && value >= -1 && value <= 1;
  String formatScore(num n) {
    if (report['status'] != 'completed') return n.toStringAsFixed(5);
    if (n > 0 && n < .00005) return '<0.01%';
    if (n < 1 && n >= .99995) return '>99.99%';
    return '${(100 * n).toStringAsFixed(2)}%';
  }

  if (d is Map &&
      d['scores'] is Map &&
      cosine(d['similarity']) &&
      cosine(d['min_similarity']) &&
      score(d['threshold']) &&
      (d['scores'] as Map).values.every(score)) {
    final scores =
        (d['scores'] as Map).entries.where((e) => e.value is num).toList()
          ..sort((a, b) => (b.value as num).compareTo(a.value));
    if (scores.isNotEmpty) {
      lines.addAll([
        '${t.similarity} · ${d["similarity"].toStringAsFixed(5)}',
        '${t.minimum} · ${d["min_similarity"].toStringAsFixed(5)}',
        '${t.score} · ${formatScore(scores.first.value)}',
        '${t.minimum} · ${formatScore(d["threshold"])}',
        '',
        if (report['rejection'] == 'similarity' &&
            scores.first.value < d['threshold'])
          t.weakScore,
        t.rawOutputs,
        if (report['status'] == 'uncertain') t.noMatch,
        for (final item in scores)
          '${symptomLabel(t, item.key)} · ${formatScore(item.value)}',
      ]);
    }
  } else if (report['status'] == 'completed' && score(report['confidence'])) {
    lines.add('${t.score} · ${formatScore(report["confidence"])}');
  }
  if (lines.first.isEmpty) lines.removeAt(0);
  return lines.join('\n');
}
