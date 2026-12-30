import 'package:krishi_ai/supplier.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('Require specific tags and reject unrelated retail', () {
    for (final shop in [
      'farm',
      'greengrocer',
      'convenience',
      'supermarket',
      'general',
      null,
    ]) {
      expect(isSupplier({'name': 'Agriculture Farm', 'shop': shop}), isFalse);
    }
    expect(isSupplier({'name': 'Rice Traders', 'shop': 'agrarian'}), isFalse);
    expect(
      isSupplier({'name': 'Agriculture office', 'office': 'government'}),
      isFalse,
    );
    for (final shop in ['seeds', 'agrarian', 'pesticide', 'fertilizer']) {
      expect(isSupplier({'shop': shop}), isTrue);
    }
    expect(
      isSupplier({
        'office': 'cooperative',
        'cooperative': 'agricultural',
        'shop': 'agrarian',
      }),
      isTrue,
    );
  });
}
