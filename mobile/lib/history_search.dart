/// Search only farmer-visible fields. Never index paths, account data or
/// rejected class scores, even when they exist in a legacy record.
List<Map> historyMatches(
  List records,
  String? crop,
  String query,
  String Function(String) cropLabel,
  String Function(Map) acceptedDescription,
) {
  final words = query.trim().toLowerCase().split(RegExp(r'\s+'));
  return records.whereType<Map>().where((r) {
    final key = r['crop'];
    if (key is! String || (crop != null && key != crop)) return false;
    if (query.trim().isEmpty) return true;
    final fields = [
      key,
      cropLabel(key),
      '#${r['id'] ?? r['scan_id'] ?? ''}',
      r['created_at'] ?? '',
      if (r['status'] == 'completed' && r['rejection'] == null)
        acceptedDescription(r),
    ].join(' ').toLowerCase();
    return words.every(fields.contains);
  }).toList();
}
