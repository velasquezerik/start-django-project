"""Values every template needs."""
from django.conf import settings
from django.templatetags.static import static


def _rgb(color):
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def _mix(rgb, other, amount):
    """`rgb` with `amount` (0 to 1) of `other` mixed in."""
    return tuple(round(a + (b - a) * amount) for a, b in zip(rgb, other))


def _luminance(rgb):
    """Relative luminance, as WCAG defines it."""
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (v / 255 for v in rgb)]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _shade(rgb):
    return {'hex': '#%02x%02x%02x' % rgb, 'rgb': '%d, %d, %d' % rgb}


def palette(color):
    """The shades the style needs, from one #rrggbb color."""
    base = _rgb(color)
    black, white = (0, 0, 0), (255, 255, 255)
    light = _luminance(base)
    contrast_with_white = 1.05 / (light + 0.05)
    contrast_with_black = (light + 0.05) / 0.05
    use_white = contrast_with_white >= 4.5 or contrast_with_white > contrast_with_black
    return {
        'base': _shade(base),
        'text': '#fff' if use_white else '#000',
        'hover': _shade(_mix(base, black, 0.15)),
        # Links need to be lighter on a dark background
        'dark_link': _shade(_mix(base, white, 0.4)),
        'dark_link_hover': _shade(_mix(base, white, 0.55)),
    }


def _url(path):
    """A URL or absolute path as it is, anything else as a static file."""
    if not path or '://' in path or path.startswith('/'):
        return path
    return static(path)


def brand(request):
    color = settings.BRAND_COLOR
    return {
        'brand': {
            'name': settings.BRAND_NAME,
            'logo': _url(settings.BRAND_LOGO),
            'favicon': _url(settings.BRAND_FAVICON),
            'colors': palette(color) if color else None,
        }
    }
