import 'package:krishi_ai/supplier.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test(
    'GPS, geocoder and supplier coordinates require finite in-range pairs',
    () {
      expect(validCoordinates(0, 0), isTrue);
      expect(validCoordinates(-90, 180), isTrue);
      expect(validCoordinates(90, -180), isTrue);
      for (final pair in [
        (null, 45),
        ('12', 45),
        (91, 77),
        (12, -181),
        (double.nan, 77),
        (0, double.infinity),
      ]) {
        expect(validCoordinates(pair.$1, pair.$2), isFalse);
      }
    },
  );
  test('Every accepted category is requested with an exact tag match', () {
    final query = supplierQuery(5, '12', '77');
    expect(query, contains('^(${supplierCategories.join("|")})\$'));
    for (final tag in supplierCategories) {
      expect(isSupplier({'shop': tag}), isTrue);
      expect(isSupplier({'shop': '${tag}_other'}), isFalse);
    }
  });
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
