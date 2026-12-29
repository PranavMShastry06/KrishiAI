"""Cheap capture-domain check shared conceptually with Android Pixels.java."""


def plain_backing(rgb):
    """Require three quarters of the outer sample ring to look like light paper."""
    light = 0
    for i in range(16):
        for j in range(16):
            if i in (0,15) or j in (0,15):
                color = rgb.getpixel(((2*i+1)*rgb.width//32,(2*j+1)*rgb.height//32))
                light += min(color)>=135 and max(color)-min(color)<=50
    return light >= 45
