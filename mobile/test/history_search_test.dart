import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/history_search.dart';

void main() {
  test('Search combines localized terms, dates and identifiers without indexing private fields', () {
    final scans = [
      {
        'id': 1,
        'crop': 'tea',
        'created_at': '2026-12-31',
        'status': 'completed',
        'photo': 'private.jpg',
      },
      {'id': 2, 'crop': 'tea', 'status': 'uncertain'},
      {'id': 3, 'crop': 'maize', 'status': 'completed'},
    ];
    List<Map> results(String query, {String? crop}) => historyMatches(
      scans,
      crop,
      query,
      (c) => c == 'tea' ? 'ಚಹಾ' : c,
      (_) => 'Tea mosquito bug',
    );
    expect(results('  BUG  #1 ಚಹಾ 2026 '), [scans.first]);
    expect(results('mosquito', crop: 'tea'), [scans.first]);
    expect(results('private'), isEmpty);
    expect(results('tea', crop: 'tea'), scans.take(2));
    expect(results('#2 BUG'), isEmpty);
    expect(results(''), scans);
  });
}
