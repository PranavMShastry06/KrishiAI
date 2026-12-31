import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/diagnostics.dart';
import 'package:krishi_ai/l10n/app_localizations.dart';

void main() {
  test('Detailed probabilities retain their open interval', () async {
    final t = await AppLocalizations.delegate.load(
      AppLocalizations.supportedLocales.first,
    );
    final text = modelDetails(t, {
      'status': 'completed',
      'diagnostics': {
        'scores': {'chewing': .999999, 'healthy': .000001},
        'similarity': .7,
        'min_similarity': .4,
        'threshold': .8,
      },
    });
    expect(text, contains('>99.99%'));
    expect(text, contains('<0.01%'));
  });
  test('Malformed score sets cannot invent a winning class', () async {
    final t = await AppLocalizations.delegate.load(
      AppLocalizations.supportedLocales.first,
    );
    for (final invalid in [double.nan, double.infinity, '0.9', -1, 1.1]) {
      final details = modelDetails(t, {
        'status': 'uncertain',
        'confidence': .95,
        'diagnostics': {
          'scores': {'chewing': invalid, 'healthy': .05},
          'similarity': .7,
          'min_similarity': .4,
          'threshold': .8,
        },
      });
      expect(details, isEmpty);
    }
  });
  test(
    'Legacy metadata does not introduce null or a dangling separator',
    () async {
      final t = await AppLocalizations.delegate.load(
        AppLocalizations.supportedLocales.first,
      );
      expect(modelDetails(t, {'model': 'v1'}), 'v1');
      expect(modelDetails(t, {'scan_id': 55}), '#55');
      expect(modelDetails(t, {'created_at': '2026-12-31'}), '2026-12-31');
    },
  );
  test('Only valid confidence values use percentages', () {
    for (final value in [null, -1, double.nan, double.infinity, 1.1]) {
      expect(confidenceText(value), '—');
    }
    expect(confidenceText(.99999), '>99.9%');
    expect(confidenceText(1), '100.0%');
  });
  for (final locale in AppLocalizations.supportedLocales) {
    test(
      'Specific rejection messages and rejected scores in ${locale.languageCode}',
      () async {
        final t = await AppLocalizations.delegate.load(locale);
        for (final e in {
          'size': t.tooSmall,
          'contrast': t.poorContrast,
          'backing': t.teaPhoto,
          'similarity': t.unfamiliar,
          'score': t.weakScore,
        }.entries) {
          expect(rejectionText(t, {'rejection': e.key}), contains(e.value));
        }
        expect(rejectionText(t, {}), contains(t.noReason));
        final report = {
          'status': 'uncertain',
          'rejection': 'similarity',
          'replay': true,
          'diagnostics': {
            'scores': {'chewing': 0.2, 'healthy': 0.3, 'non_insect': 0.5},
            'threshold': 0.7,
            'similarity': 0.3,
            'min_similarity': 0.49,
          },
        };
        expect(rejectionText(t, report), contains(t.replayNote));
        final details = modelDetails(t, report);
        expect(details, isNot(contains('%')));
        expect(details, contains(t.weakScore));
        for (final token in [
          t.noMatch,
          t.other,
          t.healthy,
          t.chewing,
          '0.50000',
          '0.70000',
          '0.30000',
          '0.49000',
        ]) {
          expect(details, contains(token));
        }
        expect(details, isNot(contains(t.armyworm)));
        expect(modelDetails(t, {'status': 'uncertain'}), isNot(contains('%')));
      },
    );
  }
}
