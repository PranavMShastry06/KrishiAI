bool validCoordinates(Object? latitude, Object? longitude) =>
    latitude is num &&
    latitude.isFinite &&
    latitude.abs() <= 90 &&
    longitude is num &&
    longitude.isFinite &&
    longitude.abs() <= 180;

/// Keep the remote filter and offline eligibility check in sync.
const supplierCategories = {
  'agrarian',
  'agricultural_supplies',
  'pesticide',
  'fertilizer',
  'seeds',
  'farm_supplies',
};

/// Require category evidence even if the provider returns a broad match.
bool isSupplier(Map tags) {
  final name = (tags['name'] ?? '').toString().toLowerCase();
  if (RegExp(
    r'\b(grocer(y|ies)?|supermarket|convenience|produce|general store|rice (shop|store|market|traders?|retail|mill)|vegetables?|fruits?)\b',
  ).hasMatch(name)) {
    return false;
  }
  if (tags.containsKey('shop')) {
    return supplierCategories.contains(tags['shop']);
  }
  return false;
}

String supplierQuery(int km, String lat, String lon) {
  final area = '(around:${km * 1000},$lat,$lon);';
  return '[out:json][timeout:8];('
      'nwr["shop"~"^(${supplierCategories.join('|')})\$"]$area'
      ');out center 40;';
}
