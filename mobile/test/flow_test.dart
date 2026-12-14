import 'package:flutter_test/flutter_test.dart';
import 'package:krishi_ai/main.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  testWidgets('Choose a crop and open photo options', (tester) async {
    SharedPreferences.setMockInitialValues({});
    await tester.pumpWidget(Krishi(await SharedPreferences.getInstance()));
    await tester.pumpAndSettle();
    for (final title in ['Get started', 'Choose crop', 'Rice']) {
      await tester.ensureVisible(find.text(title));
      await tester.tap(find.text(title));
      await tester.pumpAndSettle();
    }
    expect(find.text('Camera'), findsOneWidget);
    expect(find.text('Gallery'), findsOneWidget);
  });
}
