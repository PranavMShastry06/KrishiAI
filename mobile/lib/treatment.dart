import 'l10n/app_localizations.dart';

/// An offline review snapshot, not a live registration lookup.
/// See docs/TREATMENT.md for the label rows and renewal procedure.
const reviewed = '2026-12-31';

class Treatment {
  final String guidance;
  final String source;
  final String? diagnosis;
  final String? label;

  /// Distinguish blocked label references from IPM-only crops.
  final bool outsideReview;
  final Diagnosis? requiredDiagnosis;

  const Treatment(
    this.guidance,
    this.source, {
    this.diagnosis,
    this.label,
    this.outsideReview = false,
    this.requiredDiagnosis,
  });

  String provenance(AppLocalizations t) =>
      '${t.ipmSource} · $reviewed · $source';
  String guidanceText(AppLocalizations t) =>
      [label ?? t.ipmHold, if (outsideReview) t.ipmOutdated].join('\n');

  String text(AppLocalizations t) =>
      [t.treatment, guidance, guidanceText(t), provenance(t)].join('\n');
}

/// Only the exact independently identified species can unlock a label.
/// Neither a scan field nor a general chewing/borer prediction is confirmation.
enum Diagnosis { yellowStemBorer, tobaccoCaterpillar }

Treatment? treatmentFor(
  AppLocalizations t,
  Map scan,
  DateTime now, {
  Diagnosis? confirmed,
  bool localReview = false,
}) {
  final score = scan['confidence'];
  if (scan['status'] != 'completed' ||
      scan['rejection'] != null ||
      score is! num ||
      !score.isFinite ||
      score <= 0 ||
      score > 1) {
    return null;
  }
  // Legacy scans may omit diagnostics. When supplied, require consistency
  // with the recorded gates. Never lower a model threshold here.
  final diagnostics = scan['diagnostics'];
  if (diagnostics != null) {
    if (diagnostics is! Map) return null;
    final threshold = diagnostics['threshold'];
    final similarity = diagnostics['similarity'];
    final minimum = diagnostics['min_similarity'];
    if (threshold is! num ||
        !threshold.isFinite ||
        threshold < 0 ||
        score < threshold ||
        similarity is! num ||
        !similarity.isFinite ||
        similarity > 1 ||
        minimum is! num ||
        !minimum.isFinite ||
        minimum < -1 ||
        similarity < minimum) {
      return null;
    }
  }
  final today = DateTime(now.year, now.month, now.day);
  final current =
      !today.isBefore(DateTime(2026, 12, 31)) &&
      today.isBefore(DateTime(2027, 4, 1));
  Treatment eligible(
    String guidance,
    String source,
    Diagnosis species,
    String name,
    String ingredient,
    int days,
    int hours,
  ) {
    final allowed = current && confirmed == species && localReview;
    return Treatment(
      guidance,
      allowed ? '$source · CIB&RC/PPQS · APEDA' : source,
      requiredDiagnosis: current ? species : null,
      outsideReview: !current,
      diagnosis: current ? name : null,
      label: allowed
          ? [
              '${t.ipmExpert} · $name',
              '${t.ipmLabel} · $ingredient',
              '${t.ipmWait} · $days',
              '${t.ipmReentry} · $hours',
              t.ipmSafety,
              if (species == Diagnosis.tobaccoCaterpillar) t.ipmFish,
            ].join('\n')
          : null,
    );
  }

  return switch ((scan['crop'], scan['damage_type'], scan['pest'])) {
    ('maize', 'chewing', 'Fall armyworm') => Treatment(
      t.ipmMaize,
      'ICAR Kharif 2025 · PPQS FAW',
    ),
    ('tea', 'punctures', 'Tea mosquito bug') => Treatment(
      t.ipmTea,
      'Tea Board India PPC 19 §1, 4.5',
    ),
    ('rice', 'dead_heart' || 'white_head', 'Stem borer') => eligible(
      t.ipmRice,
      'NIPHM Rice IPM pp.23–24',
      Diagnosis.yellowStemBorer,
      '${t.ipmRicePest} (Scirpophaga incertulas)',
      'Chlorantraniliprole 18.5% w/w SC',
      47,
      24,
    ),
    ('soybean', 'chewing', 'Caterpillar or semilooper') => eligible(
      t.ipmSoy,
      'ICAR-IISR 01 & 29 Aug 2022',
      Diagnosis.tobaccoCaterpillar,
      '${t.ipmSoyPest} (Spodoptera litura)',
      'Indoxacarb 15.8% EC',
      31,
      48,
    ),
    _ => null,
  };
}
