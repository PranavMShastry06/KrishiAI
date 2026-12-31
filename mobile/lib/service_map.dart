import 'dart:math' as math;

import 'l10n/app_localizations.dart';

import 'package:material_ui/material_ui.dart';

/// North-up distance map. All marks come from the current Overpass response.
/// No map tile service, invented roads or additional location requests are needed.
class ServiceMap extends StatefulWidget {
  final List places;
  final int radius;
  final String fallback;
  final ValueChanged<Map> navigate;
  const ServiceMap({
    super.key,
    required this.places,
    required this.radius,
    required this.fallback,
    required this.navigate,
  });
  @override
  State<ServiceMap> createState() => _ServiceMapState();
}

class _ServiceMapState extends State<ServiceMap> {
  int selected = 0;
  final view = TransformationController();
  @override
  void didUpdateWidget(ServiceMap oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.places != widget.places ||
        oldWidget.radius != widget.radius) {
      selected = 0;
      view.value = Matrix4.identity();
    }
  }

  @override
  void dispose() {
    view.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final t = lookupAppLocalizations(Localizations.localeOf(context));
    if (widget.places.isEmpty) return const SizedBox.shrink();
    final active = widget.places[selected];
    return Column(
      children: [
        LayoutBuilder(
          builder: (context, constraints) {
            final side = math.min(constraints.maxWidth, 420.0);
            return SizedBox.square(
              dimension: side,
              child: ClipRRect(
                borderRadius: BorderRadius.circular(24),
                child: InteractiveViewer(
                  transformationController: view,
                  maxScale: 6,
                  child: Stack(
                    alignment: Alignment.center,
                    children: [
                      const Positioned.fill(
                        child: ColoredBox(color: Color(0xffeef2e2)),
                      ),
                      for (final fraction in [.33, .66, 1.0])
                        Container(
                          width: (side - 52) * fraction,
                          height: (side - 52) * fraction,
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            border: Border.all(color: const Color(0xffadc3a3)),
                          ),
                        ),
                      const Positioned(
                        top: 4,
                        child: Icon(Icons.north, color: Color(0xff164532)),
                      ),
                      Positioned(
                        bottom: 4,
                        child: Text(
                          '${widget.radius} km',
                          style: const TextStyle(color: Color(0xff164532)),
                        ),
                      ),
                      const Icon(Icons.my_location, color: Color(0xff175991)),
                      for (final index in [
                        for (var i = 0; i < widget.places.length; i++)
                          if (i != selected) i,
                        selected,
                      ])
                        marker(index, side),
                    ],
                  ),
                ),
              ),
            );
          },
        ),
        Row(
          children: [
            IconButton(
              tooltip: t.previousShop,
              icon: const Icon(Icons.chevron_left),
              onPressed: () => select(selected - 1),
            ),
            Expanded(
              child: Text(
                '${selected + 1} / ${widget.places.length}',
                textAlign: TextAlign.center,
              ),
            ),
            IconButton(
              tooltip: t.nextShop,
              icon: const Icon(Icons.chevron_right),
              onPressed: () => select(selected + 1),
            ),
            IconButton(
              tooltip: t.resetMap,
              icon: const Icon(Icons.center_focus_strong),
              onPressed: () => view.value = Matrix4.identity(),
            ),
          ],
        ),
        ListTile(
          title: Text(active['tags']['name'] ?? widget.fallback),
          subtitle: Text(
            "${(active['distance'] / 1000).toStringAsFixed(1)} km",
          ),
          trailing: const Icon(Icons.directions_outlined),
          onTap: () => widget.navigate(active),
        ),
      ],
    );
  }

  void select(int index) =>
      setState(() => selected = index % widget.places.length);

  Widget marker(int index, double side) {
    final place = widget.places[index];
    final angle = place['bearing'] * math.pi / 180;
    final distance =
        (side / 2 - 26) * place['distance'] / (widget.radius * 1000);
    return Positioned(
      left: side / 2 + math.sin(angle) * distance - 24,
      top: side / 2 - math.cos(angle) * distance - 24,
      child: IconButton(
        key: ValueKey('place-$index'),
        tooltip: place['tags']['name'] ?? widget.fallback,
        onPressed: () => select(index),
        icon: Icon(
          Icons.location_on,
          size: index == selected ? 34 : 23,
          color: index == selected
              ? const Color(0xffa54e0c)
              : const Color(0xff16573a),
        ),
      ),
    );
  }
}
