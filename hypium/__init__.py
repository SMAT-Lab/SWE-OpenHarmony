# -*- coding: utf-8 -*-
"""Dual-mode hypium init: merge the installed SDK with local test dirs."""
import os
import site

# Extend __path__ so submodules are searched in the installed SDK too. This
# supports both this repo's local .venv and an external interpreter/venv that is
# running a fresh clone from another directory.
_CANDIDATES = [
    os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        '.venv', 'Lib', 'site-packages', 'hypium',
    )
]
for _site_dir in site.getsitepackages() + [site.getusersitepackages()]:
    _CANDIDATES.append(os.path.join(_site_dir, 'hypium'))

for _candidate in _CANDIDATES:
    if os.path.isdir(_candidate) and _candidate not in __path__:
        __path__.append(_candidate)

# Now re-export the SDK symbols that every test script expects.
try:
    from hypium.action.host import *       # noqa: F401, F403, E402
    from hypium.action.device import UiDriver  # noqa: F401, E402
    from hypium.uidriver import BY, UiComponent, UiWindow, Gesture  # noqa: F401, E402
    from hypium.model import MatchPattern, OSType, Point, Rect, KeyCode  # noqa: F401, E402
    from hypium.version import __version__  # noqa: F401, E402
except ImportError:
    BY = UiDriver = UiComponent = UiWindow = Gesture = None  # type: ignore
    MatchPattern = OSType = Point = Rect = KeyCode = None    # type: ignore
    __version__ = '0.0.0'
