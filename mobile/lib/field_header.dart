import 'package:material_ui/material_ui.dart';

/// Original landscape drawn in logical pixels, without a network image or bundled photograph.
class FieldHeader extends StatelessWidget {
  const FieldHeader({super.key});
  @override
  Widget build(BuildContext context) => const ExcludeSemantics(
    child: SizedBox(
      height: 96,
      width: double.infinity,
      child: CustomPaint(painter: _Terraces()),
    ),
  );
}

class _Terraces extends CustomPainter {
  const _Terraces();
  @override
  void paint(Canvas canvas, Size size) {
    canvas.save();
    canvas.clipRect(Offset.zero & size);
    canvas.scale(size.width / 360, size.height / 96);
    final paint = Paint();
    void shape(Path path, int color) =>
        canvas.drawPath(path, paint..color = Color(color));
    canvas.drawCircle(
      const Offset(263, 38),
      27,
      paint..color = const Color(0xffedb646),
    );
    shape(
      Path()
        ..moveTo(0, 55)
        ..quadraticBezierTo(75, 6, 168, 44)
        ..quadraticBezierTo(235, 64, 312, 30)
        ..lineTo(360, 22)
        ..lineTo(360, 96)
        ..lineTo(0, 96)
        ..close(),
      0xff9bb98b,
    );
    shape(
      Path()
        ..moveTo(0, 31)
        ..cubicTo(81, 26, 159, 63, 233, 63)
        ..lineTo(360, 96)
        ..lineTo(0, 96)
        ..close(),
      0xff507e59,
    );
    for (final x in [45.0, 57.0, 307.0, 322.0, 333.0]) {
      final h = x == 57 || x == 322 ? 32.0 : 22.0;
      canvas.drawOval(
        Rect.fromCenter(center: Offset(x, 50 - h / 2), width: 8, height: h),
        paint..color = const Color(0xff254e39),
      );
      canvas.drawRect(Rect.fromLTWH(x - 1, 44, 2, 13), paint);
    }
    shape(
      Path()
        ..moveTo(0, 55)
        ..quadraticBezierTo(132, 40, 295, 96)
        ..lineTo(0, 96)
        ..close(),
      0xffd4bd64,
    );
    shape(
      Path()
        ..moveTo(360, 39)
        ..quadraticBezierTo(185, 51, 59, 96)
        ..lineTo(360, 96)
        ..close(),
      0xff226047,
    );
    for (int i = 0; i < 7; i++) {
      final x = 78 + i * 43.0;
      shape(
        Path()
          ..moveTo(x, 96)
          ..quadraticBezierTo(x + 85, 59, 360, 45 + i * 5.0)
          ..quadraticBezierTo(x + 100, 61, x + 21, 96)
          ..close(),
        0xff70904b,
      );
    }
    shape(
      Path()
        ..moveTo(0, 64)
        ..quadraticBezierTo(95, 61, 198, 96)
        ..lineTo(0, 96)
        ..close(),
      0xff153f30,
    );
    canvas.restore();
  }

  @override
  bool shouldRepaint(_Terraces oldDelegate) => false;
}
