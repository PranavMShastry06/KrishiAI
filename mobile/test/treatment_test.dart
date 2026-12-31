import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/treatment.dart';
import 'package:krishi_ai/l10n/app_localizations.dart';

void main() {
  final now = DateTime(2026, 12, 31);
  Map sample(String crop, String damage, String pest) => {
    'crop': crop,
    'damage_type': damage,
    'pest': pest,
    'confidence': .91,
    'status': 'completed',
  };
  final rice = sample('rice', 'white_head', 'Stem borer');
  test('Contradictory stored gates cannot unlock guidance', () async {
    final t = await AppLocalizations.delegate.load(
      AppLocalizations.supportedLocales.first,
    );
    const gates = {'threshold': .91, 'similarity': .6, 'min_similarity': .6};
    Treatment? review(Object d) => treatmentFor(
      t,
      {...rice, 'diagnostics': d},
      now,
      confirmed: Diagnosis.yellowStemBorer,
      localReview: true,
    );
    expect(review(gates)!.label, isNotNull);
    for (final bad in [
      'malformed',
      {},
      {...gates, 'threshold': .92},
      {...gates, 'similarity': .59},
      {...gates, 'min_similarity': double.nan},
    ]) {
      expect(review(bad), isNull);
    }
  });
  final soy = sample('soybean', 'chewing', 'Caterpillar or semilooper');

  test('The review window uses inclusive local calendar dates', () async {
    final t = await AppLocalizations.delegate.load(
      AppLocalizations.supportedLocales.first,
    );
    for (final entry in {
      DateTime(2026, 12, 30, 23, 59, 59): false,
      DateTime(2026, 12, 31): true,
      DateTime(2027, 3, 31, 23, 59, 59): true,
      DateTime(2027, 4, 1): false,
    }.entries) {
      final plan = treatmentFor(
        t,
        rice,
        entry.key,
        confirmed: Diagnosis.yellowStemBorer,
        localReview: true,
      )!;
      expect(plan.guidance, t.ipmRice);
      expect(plan.text(t).contains(t.ipmOutdated), !entry.value);
      expect(plan.diagnosis != null, entry.value, reason: entry.key.toString());
      expect(
        plan.requiredDiagnosis,
        entry.value ? Diagnosis.yellowStemBorer : null,
      );
      expect(plan.label != null, entry.value);
      if (!entry.value) expect(plan.text(t), contains(t.ipmHold));
    }
  });

  test('Invalid stored scores cannot reach treatment', () async {
    final t = await AppLocalizations.delegate.load(
      AppLocalizations.supportedLocales.first,
    );
    for (final score in [
      null,
      false,
      '0.9',
      -1,
      0,
      1.01,
      double.infinity,
      double.negativeInfinity,
    ]) {
      expect(
        treatmentFor(
          t,
          {...soy, 'confidence': score},
          now,
          confirmed: Diagnosis.tobaccoCaterpillar,
          localReview: true,
        ),
        isNull,
        reason: 'score $score',
      );
    }
    expect(treatmentFor(t, {...soy, 'confidence': 1}, now)!.guidance, t.ipmSoy);
  });

  test(
    'Only five supported crop, symptom and cause triples yield IPM',
    () async {
      final t = await AppLocalizations.delegate.load(
        AppLocalizations.supportedLocales.first,
      );
      final routes = {
        ('rice', 'dead_heart', 'Stem borer'): t.ipmRice,
        ('rice', 'white_head', 'Stem borer'): t.ipmRice,
        ('tea', 'punctures', 'Tea mosquito bug'): t.ipmTea,
        ('maize', 'chewing', 'Fall armyworm'): t.ipmMaize,
        ('soybean', 'chewing', 'Caterpillar or semilooper'): t.ipmSoy,
      };
      for (final crop in routes.keys.map((r) => r.$1).toSet()) {
        for (final symptom in routes.keys.map((r) => r.$2).toSet()) {
          for (final pest in routes.keys.map((r) => r.$3).toSet()) {
            final key = (crop, symptom, pest);
            expect(
              treatmentFor(t, sample(crop, symptom, pest), now)?.guidance,
              routes[key],
              reason: key.toString(),
            );
          }
        }
      }
    },
  );

  test(
    'Reopening data never imports a previous label or declarations',
    () async {
      final t = await AppLocalizations.delegate.load(
        AppLocalizations.supportedLocales.first,
      );
      final saved = {
        ...rice,
        'confirmed': true,
        'localReview': true,
        'label': 'stale reference',
        'diagnosis': 'stale diagnosis',
      };
      final original = Map.of(saved);
      expect(
        treatmentFor(
          t,
          saved,
          now,
          confirmed: Diagnosis.yellowStemBorer,
          localReview: true,
        )!.label,
        isNotNull,
      );
      expect(saved, original);
      final reopened = treatmentFor(t, Map.of(saved), now)!;
      expect(reopened.label, isNull);
      expect(reopened.text(t), isNot(contains('stale')));
      expect(reopened.text(t), contains(t.ipmHold));
    },
  );

  test('Speech and PDF text preserve confirmed label context', () async {
    for (final locale in AppLocalizations.supportedLocales) {
      final t = await AppLocalizations.delegate.load(locale);
      for (final pair in [
        (rice, Diagnosis.yellowStemBorer),
        (soy, Diagnosis.tobaccoCaterpillar),
      ]) {
        final plan = treatmentFor(
          t,
          pair.$1,
          now,
          confirmed: pair.$2,
          localReview: true,
        )!;
        final text = plan.text(t);
        for (final field in [
          t.ipmExpert,
          plan.diagnosis!,
          plan.guidanceText(t),
          plan.provenance(t),
          t.ipmLabel,
          t.ipmSafety,
          t.ipmSource,
          reviewed,
          plan.source,
          t.ipmWait,
          t.ipmReentry,
        ]) {
          expect(text, contains(field), reason: locale.languageCode);
        }
        expect(text, isNot(contains(t.ipmHold)));
        expect(
          text.contains(t.ipmFish),
          pair.$2 == Diagnosis.tobaccoCaterpillar,
        );
      }
    }
  });

  for (final locale in AppLocalizations.supportedLocales) {
    test(
      'IPM and independent confirmation in ${locale.languageCode}',
      () async {
        final t = await AppLocalizations.delegate.load(locale);
        for (final scan in [
          rice,
          soy,
          sample('maize', 'chewing', 'Fall armyworm'),
          sample('tea', 'punctures', 'Tea mosquito bug'),
        ]) {
          final base = treatmentFor(t, scan, now)!;
          expect(base.text(t), contains(t.ipmHold));
          expect(base.label, isNull);
          for (final pest in Diagnosis.values) {
            Treatment? review(Map data) =>
                treatmentFor(t, data, now, confirmed: pest, localReview: true);
            for (final change in [
              {'status': 'uncertain'},
              {'status': 'unsupported'},
              {'damage_type': 'healthy'},
              {'damage_type': 'non_insect'},
              {'pest': null},
              {'confidence': double.nan},
              {'rejection': 'score'},
              {'crop': 'unknown'},
            ]) {
              expect(review({...scan, ...change}), isNull);
            }
            expect(treatmentFor(t, scan, now, confirmed: pest)!.label, isNull);
            expect(
              treatmentFor(t, scan, now, localReview: true)!.label,
              isNull,
            );
            expect(
              treatmentFor(
                t,
                scan,
                DateTime(2027, 4),
                confirmed: pest,
                localReview: true,
              )!.label,
              isNull,
            );
            final label = review(scan)!.label;
            if (scan == rice && pest == Diagnosis.yellowStemBorer) {
              expect(label, contains('Chlorantraniliprole 18.5% w/w SC'));
              expect(label, contains('${t.ipmWait} · 47'));
              expect(label, contains('${t.ipmReentry} · 24'));
            } else if (scan == soy && pest == Diagnosis.tobaccoCaterpillar) {
              expect(label, contains('Indoxacarb 15.8% EC'));
              expect(label, contains(t.ipmFish));
              expect(label, contains('${t.ipmWait} · 31'));
              expect(label, contains('${t.ipmReentry} · 48'));
            } else {
              expect(label, isNull);
            }
          }
        }
      },
    );
  }
}
