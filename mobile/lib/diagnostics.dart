import 'l10n/app_localizations.dart';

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
    '#${report["id"] ?? report["scan_id"]} · ${report["created_at"] ?? ""}',
    if (report['model'] is String) report['model'],
    if (report['replay'] == true) t.replayNote,
  ];
  String percent(num n) => '${(100 * n).toStringAsFixed(2)}%';
  if (d is Map &&
      d['scores'] is Map &&
      d['similarity'] is num &&
      d['min_similarity'] is num &&
      d['threshold'] is num) {
    final scores =
        (d['scores'] as Map).entries.where((e) => e.value is num).toList()
          ..sort((a, b) => (b.value as num).compareTo(a.value));
    if (scores.isNotEmpty) {
      lines.addAll([
        '${t.similarity} · ${d["similarity"].toStringAsFixed(5)}',
        '${t.minimum} · ${d["min_similarity"].toStringAsFixed(5)}',
        '${t.score} · ${percent(scores.first.value)}',
        '${t.minimum} · ${percent(d["threshold"])}',
        '',
        if (report['rejection'] == 'similarity' &&
            scores.first.value < d['threshold'])
          t.weakScore,
        t.rawOutputs,
        if (report['status'] == 'uncertain') t.noMatch,
        for (final item in scores)
          '${symptomLabel(t, item.key)} · ${percent(item.value)}',
      ]);
    }
  } else if (report['confidence'] is num) {
    lines.add('${t.score} · ${percent(report["confidence"])}');
  }
  return lines.join('\n');
}
