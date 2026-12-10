# -*- coding: utf-8 -*-
"""helpers.py — Per-test precondition setup + assertion utilities (Hypium).

Each functional test OWNS its GIVEN: it calls fresh_start (fresh app data)
then a setup_<scenario> helper that navigates to / configures the
exact precondition. NO reliance on a single global seed and NO cross-test
shared mutable state — isolation is mandatory.

Selectors come from pages/labels (grounded on Android ui_info). Phase 3
re-grounds against the real Harmony dump when the tests first RUN.
"""

try:
    from . import cleanup
    from . import labels as L
    from .pages import Pages, text, key
    from .failure_classification import ImplementationFailure, LocatorOrSyncError
except ImportError:
    import cleanup
    import labels as L
    from pages import Pages, text, key
    from failure_classification import ImplementationFailure, LocatorOrSyncError


# ---------------------------------------------------------------------------
# Lifecycle
# ---------------------------------------------------------------------------
def fresh_start(driver, params=None):
    """Force-stop + relaunch into a clean seeded main list.

    The mandatory per-test isolation entrypoint. Business preconditions are
    reached through visible UI after this default launch.
    """
    p = Pages(driver)
    if params:
        raise AssertionError('private launch parameters are not allowed in fresh_start')
    p.launch_fresh_install()
    p.assert_on_main_list()
    # Sync the component cache with the real main-list chrome: waiting on a
    # keyed toolbar control forces hypium to (re)fetch the live tree before any
    # later touch(key)/touch(text) on toolbar/drawer targets. Without this, a
    # cold-launch race can make touch(BY.key('toolbar_*')) miss even when the
    # component is present in the layout dump.
    from hypium import BY
    try:
        driver.wait_for_component(BY.key('toolbar_nav'), timeout=3)
    except Exception:
        pass
    return p


def fresh_empty(driver):
    """Clean relaunch with an EMPTY database (for empty-state specs)."""
    return cleanup.clear_all(driver)


# ---------------------------------------------------------------------------
# Assertion utilities (outcome-asserting; not mere existence)
# ---------------------------------------------------------------------------
def _match_anywhere_in_layout(driver, label):
    """Last-resort existence check: dump the current layout and substring
    search the raw JSON for `text:"<label>"` or `hint:"<label>"`. Used so
    Phase 2 anchors that render as TextInput placeholder (hint) instead of a
    Text node still satisfy reachability assertions."""
    try:
        out = driver.shell("uitest dumpLayout")
        text = out if isinstance(out, str) else getattr(out, "output", "")
        # Pick the most recent dump file path from the stdout.
        import re
        m = re.search(r"saved to:(\S+\.json)", text)
        if not m:
            return False
        path = m.group(1)
        cat = driver.shell("cat %s" % path)
        body = cat if isinstance(cat, str) else getattr(cat, "output", "")
        needle_text = '"text":"%s"' % label
        needle_hint = '"hint":"%s"' % label
        return needle_text in body or needle_hint in body
    except Exception:
        return False


def exists(driver, selector, timeout=3):
    for attempt in range(3):
        try:
            if timeout and timeout > 0:
                comp = driver.wait_for_component(selector, timeout=float(timeout))
            else:
                comp = driver.find_component(selector)
            if comp is not None:
                return True
            break
        except RuntimeError as exc:
            if 'Disallow concurrent use' not in str(exc) or attempt == 2:
                break
            import time
            time.sleep(0.4)
        except Exception:
            break
    # Fallback: check the latest layout dump for text/hint substring.
    label = _by_text_label(selector)
    if label is not None:
        if _match_anywhere_in_layout(driver, label):
            return True
    return False


def _by_text_label(selector):
    """Best-effort extraction of the text label a BY.text(...) selector wraps.
    Hypium's BY objects chain through unresolved proxies; pages.text() tags
    the selector with __quillpad_label so we can recover it here."""
    try:
        v = getattr(selector, '__quillpad_label', None)
        if isinstance(v, str) and len(v) > 0:
            return v
    except Exception:
        pass
    try:
        import re
        r = repr(selector)
        m = re.search(r"text\([^)]*['\"]([^'\"]+)['\"]", r)
        if m:
            return m.group(1)
    except Exception:
        pass
    return None


def assert_visible(driver, label, msg=None):
    if not exists(driver, text(label)):
        raise ImplementationFailure(msg or ("expected visible: %r" % label))


def assert_absent(driver, label, msg=None):
    body = _dump_layout_body(driver)
    if not body:
        raise LocatorOrSyncError("layout unavailable while checking absence of %r" % label)
    if ('"text":"' + label + '"') in body or ('"hint":"' + label + '"') in body:
        raise ImplementationFailure(msg or ("expected absent: %r" % label))


def assert_key_absent(driver, component_key, msg=None):
    body = _dump_layout_body(driver)
    if not body:
        raise LocatorOrSyncError("layout unavailable while checking absent key %r" % component_key)
    if ('"key":"' + component_key + '"') in body:
        raise ImplementationFailure(msg or ("expected key absent: %r" % component_key))


def required_touch(driver, selector, action):
    """Operate a required visible control without losing failure attribution."""
    if not exists(driver, selector, timeout=3):
        raise ImplementationFailure("required control missing before %s" % action)
    try:
        driver.touch(selector)
    except Exception as exc:
        raise LocatorOrSyncError("control was visible but touch failed during %s: %s"
                                 % (action, exc)) from exc


def required_long_click(driver, selector, action):
    if not exists(driver, selector, timeout=3):
        raise ImplementationFailure("required control missing before %s" % action)
    try:
        driver.long_click(selector)
    except Exception as exc:
        raise LocatorOrSyncError("control was visible but long-click failed during %s: %s"
                                 % (action, exc)) from exc


def required_input_text(driver, selector, value, action):
    """Type through a required public input and verify its current live value."""
    if not exists(driver, selector, timeout=3):
        raise ImplementationFailure("required input missing before %s" % action)
    try:
        driver.input_text(selector, value)
        driver.wait(0.2)
    except Exception as exc:
        raise LocatorOrSyncError("input was visible but typing failed during %s: %s"
                                 % (action, exc)) from exc
    field_key = _by_key_value(selector)
    if not field_key:
        raise LocatorOrSyncError(
            "input value cannot be read back without a public key during %s" % action)
    actual = get_field_text(driver, field_key)
    if actual != value:
        raise LocatorOrSyncError(
            "live input value mismatch during %s: expected=%r actual=%r"
            % (action, value, actual))


def _by_key_value(selector):
    """Best-effort extraction of the exact key wrapped by a BY.key selector."""
    try:
        value = getattr(selector, '__quillpad_key', None)
        if isinstance(value, str) and value:
            return value
    except Exception:
        pass
    try:
        import re
        match = re.search(r"key\([^)]*['\"]([^'\"]+)['\"]", repr(selector))
        if match:
            return match.group(1)
    except Exception:
        pass
    return None


def required_replace_text_and_commit(driver, field_key, value, action, previous=None):
    """Focus, clear, replace, dismiss the IME, and verify the live value."""
    selector = key(field_key)
    if not exists(driver, selector, timeout=3):
        raise ImplementationFailure("required input missing before %s" % action)
    try:
        component = driver.find_component(selector)
        if component is None:
            raise LocatorOrSyncError("input disappeared during %s" % action)
        driver.touch(selector)
        driver.wait(0.2)
        if hasattr(driver, 'clear_text'):
            driver.clear_text(component)
        elif hasattr(component, 'clearText'):
            component.clearText()
        else:
            raise LocatorOrSyncError("input cannot be cleared during %s" % action)
        driver.input_text(component, value)
        driver.wait(0.3)
        result = driver.shell('uitest uiInput keyEvent Back')
        output = result if isinstance(result, str) else getattr(result, 'output', '')
        driver.wait(0.4)
        actual = get_field_text(driver, field_key)
        committed = actual == value and (previous is None or actual != previous)
        normalized = output.strip().lower()
        # Some uitest builds print the misleading success sentinel "No Error".
        # It is acceptable only when a fresh layout read-back proves that the
        # requested value is mounted in the live field.  Never infer commit from
        # the shell string alone.
        if normalized == 'no error':
            if not committed:
                raise LocatorOrSyncError(
                    "IME Back returned No Error without committed live value during %s: expected=%r actual=%r"
                    % (action, value, actual))
        elif output and ('error' in normalized or 'fail' in normalized):
            raise LocatorOrSyncError("IME dismiss failed during %s: %s" % (action, output[:240]))
        if not committed:
            raise LocatorOrSyncError(
                "committed live value mismatch during %s: expected=%r actual=%r" % (action, value, actual))
        return actual
    except LocatorOrSyncError:
        raise
    except Exception as exc:
        raise LocatorOrSyncError("input focus/replace/commit failed during %s: %s" % (action, exc)) from exc


def semantic_action_key(driver, semantic):
    """Resolve one action by the exact semantic suffix of a public action key."""
    import re as _re
    wanted = _re.sub(r'[^a-z0-9]+', '', semantic.lower())
    matches = []
    public_prefixes = ('menuaction', 'selectionaction', 'contextaction',
                       'selection', 'context', 'action')
    for attrs in _layout_attribute_nodes(driver):
        component_key = attrs.get('key')
        normalized = (_re.sub(r'[^a-z0-9]+', '', component_key.lower())
                      if isinstance(component_key, str) else '')
        suffix = normalized
        for prefix in public_prefixes:
            if normalized.startswith(prefix):
                suffix = normalized[len(prefix):]
                break
        if suffix == wanted and component_key:
            matches.append(component_key)
    if not matches:
        raise ImplementationFailure("semantic action key missing: %s" % semantic)
    if len(set(matches)) != 1:
        raise LocatorOrSyncError("semantic action key is ambiguous for %s: %r" % (semantic, sorted(set(matches))))
    return matches[0]


def required_semantic_action(driver, semantic, action):
    if not _dump_layout_body(driver):
        raise LocatorOrSyncError("layout unavailable before %s" % action)
    component_key = semantic_action_key(driver, semantic)
    required_touch(driver, key(component_key), action)
    return component_key


def assert_transition_acknowledged(driver, expected_selector, action, timeout=3):
    if not exists(driver, expected_selector, timeout=timeout):
        raise LocatorOrSyncError("action delivered but destination was not acknowledged: %s" % action)


def required_go_back(driver, action):
    try:
        driver.go_back()
    except Exception as exc:
        raise LocatorOrSyncError("system back failed during %s: %s" % (action, exc)) from exc

def count_notes(driver, surface='main'):
    """Count visible note cards on a list surface.

    Primary path counts keyed card roots. Main-list duplicate flows sometimes
    render a newly inserted card whose title text is visible before the card key
    is serialized stably in the dump, so for the `main` surface we also use a
    title-based fallback over the deterministic seed/copy titles.
    """
    prefix_by_surface = {
        'main': 'note_card_',
        'archive': 'archive_card_',
        'trash': 'trash_card_',
        'notebook': 'nb_note_card_',
    }
    prefix = prefix_by_surface.get(surface, 'note_card_')
    body = _dump_layout_body(driver)
    if not body:
        return 0
    import re as _re
    pattern = r'"key":"(' + _re.escape(prefix) + r'\d+)"'
    ids = set(_re.findall(pattern, body))
    if surface != 'main':
        return len(ids)
    titles = list(L.MAIN_LIST_ORDER)
    titles.extend([
        L.NOTE_QUARTERLY + ' (copy)',
        L.NOTE_ROADMAP + ' (copy)',
        L.NOTE_SHOPPING + ' (copy)',
        L.NOTE_DENTIST + ' (copy)',
        L.NOTE_READING + ' (copy)',
        L.NOTE_GIFTS + ' (copy)'
    ])
    title_hits = 0
    for title in titles:
        if ('"text":"' + title + '"') in body:
            title_hits += 1
    return max(len(ids), title_hits)


def count_key_prefix(driver, prefix):
    """Count distinct public accessibility keys sharing a stable prefix."""
    body = _dump_layout_body(driver)
    if not body:
        raise LocatorOrSyncError("layout unavailable while counting keys: %s" % prefix)
    import re as _re
    return len(set(_re.findall(r'"key":"(' + _re.escape(prefix) + r'[^"}]*)"', body)))


def visible_note_ids(driver, surface='main'):
    prefix_by_surface = {
        'main': 'note_card_',
        'archive': 'archive_card_',
        'trash': 'trash_card_',
        'notebook': 'nb_note_card_',
        'search': 'search_card_',
    }
    prefix = prefix_by_surface.get(surface, 'note_card_')
    body = _dump_layout_body(driver)
    if not body:
        raise LocatorOrSyncError("layout unavailable while reading %s note identities" % surface)
    import re as _re
    return {int(value) for value in _re.findall(r'"key":"' + _re.escape(prefix) + r'(\d+)"', body)}


def main_note_ids_across_viewport(driver, max_scrolls=6):
    """Collect main-list card identities across a virtualized WaterFlow."""
    found = set()
    stable_rounds = 0
    scrolls = 0
    for _ in range(max_scrolls + 1):
        current = visible_note_ids(driver, 'main')
        updated = found | current
        stable_rounds = stable_rounds + 1 if updated == found else 0
        found = updated
        if stable_rounds >= 2:
            break
        driver.drag((654, 2050), (654, 650))
        driver.wait(0.25)
        scrolls += 1
    for _ in range(scrolls):
        driver.drag((654, 650), (654, 2050))
        driver.wait(0.25)
    return found


def _dump_layout_body(driver):
    try:
        out = driver.shell("uitest dumpLayout")
        s = out if isinstance(out, str) else getattr(out, "output", "")
        import re as _re
        m = _re.search(r"saved to:(\S+\.json)", s)
        if not m:
            return ""
        path = m.group(1)
        cat = driver.shell("cat %s" % path)
        return cat if isinstance(cat, str) else getattr(cat, "output", "")
    except Exception:
        return ""


def _layout_attribute_nodes(driver):
    import json as _json

    body = _dump_layout_body(driver)
    if not body:
        return []
    try:
        root = _json.loads(body)
    except Exception:
        return []
    nodes = []

    def walk(value):
        if isinstance(value, dict):
            attrs = value.get('attributes')
            if isinstance(attrs, dict):
                nodes.append(attrs)
            elif 'key' in value or 'text' in value:
                nodes.append(value)
            for name, child in value.items():
                if name != 'attributes':
                    walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)

    walk(root)
    return nodes


def exact_key_for_text(driver, key_prefix, label):
    """Return one keyed row whose own subtree contains an exact visible label."""
    import json as _json

    body = _dump_layout_body(driver)
    if not body:
        raise LocatorOrSyncError(
            'layout unavailable while resolving exact %s identity for %r'
            % (key_prefix, label))
    try:
        root = _json.loads(body)
    except Exception as exc:
        raise LocatorOrSyncError('layout is not valid JSON: %s' % exc) from exc
    matches = []

    def attrs_of(value):
        if not isinstance(value, dict):
            return {}
        attrs = value.get('attributes')
        return attrs if isinstance(attrs, dict) else value

    def contains_exact_text(value):
        if isinstance(value, dict):
            attrs = attrs_of(value)
            if attrs.get('text') == label or attrs.get('accessibilityText') == label:
                return True
            return any(contains_exact_text(child) for name, child in value.items()
                       if name != 'attributes')
        if isinstance(value, list):
            return any(contains_exact_text(child) for child in value)
        return False

    def walk(value):
        if isinstance(value, dict):
            attrs = attrs_of(value)
            component_key = attrs.get('key')
            if (isinstance(component_key, str) and
                    component_key.startswith(key_prefix) and
                    contains_exact_text(value)):
                matches.append(component_key)
            for name, child in value.items():
                if name != 'attributes':
                    walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)

    walk(root)
    unique = sorted(set(matches))
    if len(unique) != 1:
        raise LocatorOrSyncError(
            'expected one exact %s identity for %r; found %r'
            % (key_prefix, label, unique))
    return unique[0]


def component_attributes(driver, component_key):
    for attrs in _layout_attribute_nodes(driver):
        if attrs.get('key') == component_key:
            return attrs
    return {}


def component_text(driver, component_key):
    attrs = component_attributes(driver, component_key)
    for name in ('text', 'accessibilityText', 'contentDescription', 'description'):
        value = attrs.get(name)
        if isinstance(value, str) and value:
            return value
    return ''


def component_enabled(driver, component_key):
    attrs = component_attributes(driver, component_key)
    if not attrs:
        return None
    value = attrs.get('enabled')
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered == 'true':
            return True
        if lowered == 'false':
            return False
    return None


def component_bounds(driver, component_key):
    import re as _re

    attrs = component_attributes(driver, component_key)
    raw = attrs.get('origBounds') or attrs.get('bounds') or ''
    values = [int(value) for value in _re.findall(r'-?\d+', str(raw))]
    if len(values) < 4:
        return None
    left, top, right, bottom = values[:4]
    return (left, top, right, bottom)


def visible_main_note_titles(driver):
    import re as _re

    body = _dump_layout_body(driver)
    cards = list(_re.finditer(r'"key":"note_card_\d+"', body))
    titles = []
    known_titles = list(L.MAIN_LIST_ORDER)
    for index, card in enumerate(cards):
        end = cards[index + 1].start() if index + 1 < len(cards) else len(body)
        segment = body[card.start():end]
        matches = [
            (segment.find('"text":"' + title + '"'), title)
            for title in known_titles
        ]
        present = [(position, title) for position, title in matches if position >= 0]
        if present:
            titles.append(min(present)[1])
    return titles


def task_state_visible(driver, task_text, checked):
    tasks = task_text_order(driver)
    matches = [index for index, value in enumerate(tasks) if value == task_text]
    if len(matches) != 1:
        return False
    expected = ('Checked: ' if checked else 'Unchecked: ') + task_text
    state_key = ('task_checkbox_' + str(matches[0]) +
                 ('_checked' if checked else '_unchecked'))
    if exists(driver, key(state_key), timeout=0):
        return True
    for component_key in (
            'task_row_' + str(matches[0]),
            'task_content_' + str(matches[0]),
            'task_checkbox_' + str(matches[0])):
        attrs = component_attributes(driver, component_key)
        values = ' '.join(str(attrs.get(name) or '') for name in (
            'accessibilityText', 'text', 'description', 'contentDescription'))
        if expected in values:
            return True
    checkbox = component_attributes(driver, 'task_checkbox_' + str(matches[0]))
    raw = checkbox.get('checked') or checkbox.get('selected')
    if isinstance(raw, bool):
        return raw is checked
    if isinstance(raw, str) and raw.lower() in ('true', 'false'):
        return (raw.lower() == 'true') is checked
    return False


def note_position(driver, title, surface='main'):
    """Return 0-based vertical position of a note card by title, or -1.

    Reads the layout dump, finds every card with the surface's card key
    prefix, then orders them by their vertical `origBounds` top coordinate
    and returns the index of the card whose visible title Text matches
    `title`. (Harmony uitest dumpLayout emits `origBounds` for FlowItem /
    ListItem card roots; `bounds` is only present for some inner components.)
    """
    import re as _re
    prefix_by_surface = {
        'main': 'note_card_',
        'archive': 'archive_card_',
        'trash': 'trash_card_',
        'notebook': 'nb_note_card_',
    }
    prefix = prefix_by_surface.get(surface, 'note_card_')
    body = _dump_layout_body(driver)
    if not body:
        return -1
    # Match card key, then capture the FIRST origBounds OR bounds that follows
    # it within the same attribute block (up to the next `}`).
    card_pattern = (r'"key":"(' + _re.escape(prefix) + r'(\d+))"'
                    r'[^}]*?(?:origBounds|bounds)":"\[(\d+),(\d+)\]\[(\d+),(\d+)\]"')
    card_tops = {}
    for m in _re.finditer(card_pattern, body):
        card_key = m.group(1)
        y1 = int(m.group(4))
        card_tops[card_key] = y1
    if not card_tops:
        return -1
    ordered_keys = sorted(card_tops.keys(), key=lambda k: card_tops[k])
    positions = {k: i for i, k in enumerate(ordered_keys)}
    # Pair each card_key with the first '"text":"<title>"' that appears after
    # it and before the next card key in serialization order.
    cursor = 0
    title_for_card = {}
    for k in ordered_keys:
        idx = body.find('"key":"' + k + '"', cursor)
        if idx < 0:
            continue
        next_idx = len(body)
        for k2 in ordered_keys:
            if k2 == k:
                continue
            j = body.find('"key":"' + k2 + '"', idx + 1)
            if j >= 0 and j < next_idx:
                next_idx = j
        slice_ = body[idx:next_idx]
        if ('"text":"' + title + '"') in slice_:
            title_for_card[k] = True
        cursor = idx + 1
    for k in ordered_keys:
        if title_for_card.get(k):
            return positions[k]
    return -1


def find_component_text_in_dump(driver, label, hint_fallback=True):
    """True if `label` appears as a text or hint anywhere in the layout dump."""
    body = _dump_layout_body(driver)
    if not body:
        return False
    needle_text = '"text":"%s"' % label
    needle_hint = '"hint":"%s"' % label
    return (needle_text in body) or (hint_fallback and needle_hint in body)


def find_component_in_dump(driver, label):
    """Alias for find_component_text_in_dump kept for readability in tests."""
    return find_component_text_in_dump(driver, label, hint_fallback=True)


def dump_text_contains(driver, needle):
    """True if `needle` appears as text/hint anywhere in the layout dump.

    Convenience alias used by tests that need to assert that some inserted
    markdown delimiter (e.g. '**') is now part of the editor_content text.
    """
    return find_component_text_in_dump(driver, needle, hint_fallback=True)


def count_tasks_in_dump(driver):
    """Count rendered task rows in the open checklist editor.

    Task rows are keyed 'task_row_<index>'. Returns the highest index+1
    found in the layout dump (or 0 if none).
    """
    import re as _re
    body = _dump_layout_body(driver)
    if not body:
        return 0
    matches = _re.findall(r'"key":"task_row_(\d+)"', body)
    if not matches:
        return 0
    return max(int(m) for m in matches) + 1


def task_text_order(driver):
    """Return visible checklist task text ordered by its public row index."""
    import json as _json
    import re as _re
    body = _dump_layout_body(driver)
    if not body:
        return []
    try:
        root = _json.loads(body)
    except Exception:
        return []
    found = {}

    def walk(value):
        if isinstance(value, dict):
            attrs = value.get('attributes') if isinstance(value.get('attributes'), dict) else value
            kid = attrs.get('key', '')
            match = _re.fullmatch(r'task_content_(\d+)', str(kid))
            if match:
                found[int(match.group(1))] = attrs.get('text', '')
            for child in value.values():
                walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)

    walk(root)
    return [found[index] for index in sorted(found) if found[index]]


def assert_setting_summary_persists(testcase, driver, row_key, expected):
    """Relaunch normally and re-enter Settings through the public UI path."""
    from pages import Pages
    p = Pages(driver)
    p.relaunch_existing()
    p.assert_on_main_list()
    p.go_settings()
    testcase.assertTrue(
        p.settings_scroll_to(row_key),
        'settings row not reachable after relaunch: %s' % row_key,
    )
    testcase.assertIn(
        expected, _dump_layout_body(driver),
        '%s did not persist after a normal relaunch' % expected,
    )


def get_field_text(driver, field_key):
    """Return the `text` attribute value of a keyed TextInput, or '' if not found.

    Used to assert what editor_content / editor_title / search_input currently
    holds so the test can assert against the live value (not just visibility).
    """
    import json as _json
    import re as _re

    def decode_layout_text(raw):
        try:
            return _json.loads('"' + raw + '"')
        except Exception:
            return raw
    body = _dump_layout_body(driver)
    if not body:
        return ''
    # Find the TextInput block whose key matches, then capture the first
    # "text":"..." inside it (Hypium serializes TextInput value as text).
    pat = r'"key":"' + _re.escape(field_key) + r'"[^}]*?"text":"((?:[^"\\]|\\.)*)"'
    m = _re.search(pat, body)
    if m:
        return decode_layout_text(m.group(1))
    # Some shells serialize TextInput as aTextInputShape with `text` preceding
    # the key; try matching the surrounding block in the opposite order too.
    pat2 = r'"text":"((?:[^"\\]|\\.)*)"[^}]*?"key":"' + _re.escape(field_key) + r'"'
    m2 = _re.search(pat2, body)
    if m2:
        return decode_layout_text(m2.group(1))
    return ''


def get_note_id_by_title(driver, title, surface='main'):
    """Return the numeric id encoded in the note card key for `title`, or -1."""
    import re as _re
    prefix_by_surface = {
        'main': 'note_card_',
        'archive': 'archive_card_',
        'trash': 'trash_card_',
        'notebook': 'nb_note_card_',
    }
    prefix = prefix_by_surface.get(surface, 'note_card_')
    body = _dump_layout_body(driver)
    if not body:
        return -1
    card_pattern = r'"key":"(' + _re.escape(prefix) + r'(\d+))"'
    matches = list(_re.finditer(card_pattern, body))
    for m in matches:
        k = m.group(1)
        nid = int(m.group(2))
        # Search forward until next card key for the title.
        start = m.end()
        end = len(body)
        for m2 in matches:
            if m2.start() > start:
                end = m2.start()
                break
        slice_ = body[start:end]
        if ('"text":"' + title + '"') in slice_:
            return nid
    return -1


# ---------------------------------------------------------------------------
# Per-scenario precondition setups (the GIVEN of each spec).
# Each navigates/configures from a fresh_start'd main list to the exact state.
# ---------------------------------------------------------------------------
def setup_main_list(driver):
    """GIVEN: on the seeded All-notes list (grid)."""
    p = fresh_start(driver)
    return p


def setup_selection_mode(driver, first_note=L.NOTE_QUARTERLY):
    """GIVEN: in selection mode with one exact note selected."""
    p = fresh_start(driver)
    p.long_press_note(first_note)
    required_touch(driver, text(L.SHEET_SELECT_MORE),
                   'enter selection mode for %r' % first_note)
    assert_transition_acknowledged(
        driver, text(L.SELECTED_ONE_NOTE),
        'enter one-note selection mode for %r' % first_note)
    return p


def setup_open_note(driver, title=L.NOTE_QUARTERLY):
    """GIVEN: a note open in the editor."""
    p = fresh_start(driver)
    p.open_note(title)
    return p


def setup_markdown_edit(driver, title=L.NOTE_ROADMAP):
    """GIVEN: a markdown text note in edit mode, content focused, toolbar up.

    The public path is note row -> saved-note view -> change-mode FAB. Tests
    deliberately use that visible path instead of a direct editor route.
    """
    p = fresh_start(driver)
    p.open_note(title)
    try:
        driver.wait_for_component(key('fab_change_mode'), timeout=5)
    except Exception:
        pass
    if not exists(driver, key('editor_content'), timeout=0):
        p.editor_change_mode()
        driver.wait(0.6)
    try:
        driver.wait_for_component(key('editor_content'), timeout=5)
    except Exception:
        pass
    try:
        driver.wait_for_component(key('md_bold'), timeout=3)
    except Exception:
        pass
    return p


def setup_checklist_edit(driver, title=L.NOTE_SHOPPING):
    """GIVEN: a checklist note in edit mode."""
    p = fresh_start(driver)
    p.open_note(title)
    try:
        driver.wait_for_component(key('checklist_add_task'), timeout=5)
    except Exception as exc:
        raise AssertionError(
            'SHELL_CONTRACT_BROKEN: checklist surface is not reachable from the seeded note row'
        ) from exc
    return p


def assert_public_archive_fixture(driver):
    """Require the documented fresh-install Archive fixture before mutation."""
    count = count_notes(driver, 'archive')
    if count != 2:
        raise AssertionError(
            'SHELL_CONTRACT_BROKEN: default_notes must expose exactly two archive rows; got %d'
            % count)
    for title in (L.NOTE_OLD_MEETING, L.NOTE_ARCHIVED_REFERENCE):
        if not exists(driver, text(title), timeout=3):
            raise AssertionError(
                'SHELL_CONTRACT_BROKEN: missing seeded archived note %r' % title)


def setup_archive(driver):
    """GIVEN: Archive has the documented two-row fresh-install fixture."""
    p = fresh_start(driver)
    p.go_archive()
    assert_public_archive_fixture(driver)
    return p


def setup_archive_selection(driver):
    """GIVEN: in Archive selection mode with the archived note selected."""
    p = setup_archive(driver)
    p.long_press_note(L.NOTE_OLD_MEETING)
    driver.touch(text(L.SHEET_SELECT_MORE))
    driver.wait(0.4)
    return p


def setup_trash(driver):
    """GIVEN: on the Deleted screen with the seeded deleted note."""
    p = fresh_start(driver)
    p.go_trash()
    return p


def setup_search(driver):
    """GIVEN: on the Search screen (empty query)."""
    p = fresh_start(driver)
    p.open_search()
    return p


def setup_notebooks(driver):
    """GIVEN: on the Notebooks management screen (2 seeded)."""
    p = fresh_start(driver)
    p.go_notebooks()
    return p


def setup_tags(driver):
    """GIVEN: on the Tags management screen (3 seeded)."""
    p = fresh_start(driver)
    p.go_tags()
    return p


def setup_settings(driver):
    """GIVEN: on the Settings screen (top)."""
    p = fresh_start(driver)
    p.go_settings()
    return p


def setup_sync(driver):
    """GIVEN: on the Sync settings screen (provider Disabled)."""
    p = setup_settings(driver)
    p.go_sync_settings()
    return p


def setup_about(driver):
    """GIVEN: on the About screen."""
    p = fresh_start(driver)
    p.go_about()
    return p


def setup_checklist_first(driver, title=L.NOTE_SHOPPING):
    """GIVEN: a checklist note open in VIEW mode (tap then change to edit)."""
    p = fresh_start(driver)
    p.open_note(title)
    p.editor_change_mode()
    return p


def setup_open_checklist_view(driver, title=L.NOTE_SHOPPING):
    """GIVEN: a checklist note open in VIEW mode (long-press menu route)."""
    p = fresh_start(driver)
    p.open_note(title)
    return p


def setup_archive_first(driver):
    """GIVEN: on Archive with at least one archived note; contextNotId = seeded id."""
    p = fresh_start(driver)
    p.go_archive()
    return p


def setup_trash_first(driver):
    """GIVEN: on Trash with seeded note; contextNoteId = seeded id."""
    p = fresh_start(driver)
    p.go_trash()
    return p


def setup_search_with_query(driver, query):
    """GIVEN: search screen with `query` typed."""
    p = fresh_start(driver)
    p.open_search()
    required_input_text(driver, key('search_input'), query,
                        'enter Search setup query')
    driver.wait(0.4)
    return p


def setup_assignment_tags(driver, note_title=L.NOTE_SHOPPING):
    """GIVEN: Tags screen in assignment mode for a specific note.

    Opens the editor for `note_title`, then drives editor overflow -> Tags
    so the Tags screen renders in assignment mode (checkbox rows).
    """
    p = fresh_start(driver)
    p.open_note(note_title)
    p.editor_tap_menu('Tags') if hasattr(p, 'editor_tap_menu') else None
    driver.wait(0.6)
    return p


def phase3_pending(testcase, spec_id, reason):
    """Honest-fail marker for FALLBACK business stubs.

    These business_behavior tests are the AutoTest FALLBACK engine. Their
    SETUP / ACTION / VERIFY structure and outcome assertions are authored now
    (device-free) but final selector grounding + assertion wiring against the
    real Harmony HAP is completed by the Phase 3 implementation agent when the
    tests first RUN. Until then this FAILS honestly (never passes hollow, never
    a smoke placeholder) so a non-functional shell cannot report false
    coverage. Phase 3 removes this line per spec as it grounds + asserts.
    """
    testcase.fail("PHASE3_PENDING[%s]: %s" % (spec_id, reason))


# ---------------------------------------------------------------------------
# UI Observation Cache (mandatory per a2h-implementation-agent contract)
# ---------------------------------------------------------------------------
import json as _json
import os as _os
import time as _time

_CACHE_DIR = _os.environ.get("QUILLPAD_OBS_CACHE") or _os.path.join(
    _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))),
    "..", "..", "implementation", "ui_observation_cache",
)
_CACHE_DIR = _os.path.abspath(_CACHE_DIR)
_PAGE_STATES = _os.path.join(_CACHE_DIR, "page_states.jsonl")
_CONTROL_INDEX = _os.path.join(_CACHE_DIR, "control_index.jsonl")
_TRANSITION_GRAPH = _os.path.join(_CACHE_DIR, "transition_graph.jsonl")


def _ensure_cache_dir():
    try:
        _os.makedirs(_CACHE_DIR, exist_ok=True)
    except Exception:
        pass


def _append_jsonl(path, row):
    _ensure_cache_dir()
    try:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(_json.dumps(row, ensure_ascii=False) + "\n")
    except Exception:
        pass


def _read_jsonl(path):
    rows = []
    try:
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    try:
                        rows.append(_json.loads(line))
                    except Exception:
                        pass
    except Exception:
        pass
    return rows


class ObservationCache(object):
    """Durable page-state / control / transition-edge cache.

    Backed by JSONL files under <work_dir>/implementation/ui_observation_cache/.
    Tests and pages.py call record_* / lookup_* before fresh dumps or BFS-style
    navigation so Hypium does not rediscover the same page on every case.
    """

    def __init__(self):
        self.page_states_path = _PAGE_STATES
        self.control_index_path = _CONTROL_INDEX
        self.transition_graph_path = _TRANSITION_GRAPH

    def record_page_state(self, state_key, route=None, title=None,
                          anchors=None, dump_path=None, dump_hash=None,
                          data_state_signature=None, scroll_position=None,
                          selected_markers=None, source_spec_ids=None,
                          extra=None):
        row = {
            "state_key": state_key,
            "route": route,
            "title": title,
            "anchors": anchors or [],
            "dump_path": dump_path,
            "dump_hash": dump_hash,
            "timestamp_utc": _time.strftime("%Y-%m-%dT%H:%M:%SZ", _time.gmtime()),
            "data_state_signature": data_state_signature,
            "scroll_position": scroll_position,
            "selected_markers": selected_markers or [],
            "source_spec_ids": source_spec_ids or [],
            "extra": extra or {},
        }
        _append_jsonl(self.page_states_path, row)
        return row

    def lookup_page_state(self, state_key):
        for r in _read_jsonl(self.page_states_path):
            if r.get("state_key") == state_key:
                return r
        return None

    def record_control_index(self, state_key, controls):
        ts = _time.strftime("%Y-%m-%dT%H:%M:%SZ", _time.gmtime())
        for c in controls or []:
            row = {
                "state_key": state_key,
                "selector_candidates": c.get("selector_candidates", []),
                "action_type": c.get("action_type"),
                "enabled": c.get("enabled"),
                "selected": c.get("selected"),
                "bounds": c.get("bounds"),
                "path": c.get("path"),
                "owning_spec_cid": c.get("owning_spec_cid"),
                "confidence": c.get("confidence", "low"),
                "timestamp_utc": ts,
            }
            _append_jsonl(self.control_index_path, row)

    def lookup_control(self, state_key=None, owning_spec_cid=None,
                       selector_hint=None):
        for r in _read_jsonl(self.control_index_path):
            if state_key and r.get("state_key") != state_key:
                continue
            if owning_spec_cid and r.get("owning_spec_cid") != owning_spec_cid:
                continue
            if selector_hint:
                cands = r.get("selector_candidates") or []
                if not any(selector_hint in (s or "") for s in cands):
                    continue
            return r
        return None

    def record_transition_edge(self, before_state_key, control_selector,
                               action, after_state_key, observed_effect=None,
                               expected_effect=None, dump_hash=None,
                               reusable_for_navigation=True):
        row = {
            "before_state_key": before_state_key,
            "control_selector": control_selector,
            "action": action,
            "after_state_key": after_state_key,
            "observed_effect": observed_effect,
            "expected_effect": expected_effect,
            "dump_hash": dump_hash,
            "reusable_for_navigation": reusable_for_navigation,
            "timestamp_utc": _time.strftime("%Y-%m-%dT%H:%M:%SZ", _time.gmtime()),
        }
        _append_jsonl(self.transition_graph_path, row)
        return row

    def lookup_transition_path(self, from_state_key, to_state_key):
        """BFS over recorded edges for a path from -> to."""
        rows = _read_jsonl(self.transition_graph_path)
        adj = {}
        for r in rows:
            if not r.get("reusable_for_navigation", True):
                continue
            adj.setdefault(r.get("before_state_key"), []).append(
                (r.get("control_selector"), r.get("action"), r.get("after_state_key")))
        from collections import deque
        q = deque([(from_state_key, [])])
        seen = {from_state_key}
        while q:
            cur, path = q.popleft()
            if cur == to_state_key:
                return path
            for sel, act, nxt in adj.get(cur, []):
                if nxt and nxt not in seen:
                    seen.add(nxt)
                    q.append((nxt, path + [(sel, act)]))
        return None

    def invalidate_observation_rows(self, state_keys=None, owning_spec_cids=None,
                                    dump_hashes=None):
        """Drop rows whose state_key / spec CID / dump hash matches; rewrite files."""
        for path, predicate in (
            (self.page_states_path,
             lambda r: (state_keys and r.get("state_key") in state_keys) or
                       (dump_hashes and r.get("dump_hash") in dump_hashes)),
            (self.control_index_path,
             lambda r: (state_keys and r.get("state_key") in state_keys) or
                       (owning_spec_cids and r.get("owning_spec_cid") in owning_spec_cids)),
            (self.transition_graph_path,
             lambda r: (state_keys and (r.get("before_state_key") in state_keys or
                          r.get("after_state_key") in state_keys)) or
                       (dump_hashes and r.get("dump_hash") in dump_hashes)),
        ):
            rows = _read_jsonl(path)
            kept = [r for r in rows if not predicate(r)]
            try:
                _ensure_cache_dir()
                with open(path, "w", encoding="utf-8") as fh:
                    for r in kept:
                        fh.write(_json.dumps(r, ensure_ascii=False) + "\n")
            except Exception:
                pass

    def dump_once_or_reuse(self, driver, state_key, dump_path=None,
                           reason="observation"):
        """Capture uitest dumpLayout once and record it; returns the XML string.

        Caller is responsible for reusing the returned string for assertions
        instead of re-dumping. If dump_path is None, a per-state path under
        /data/local/tmp is used.
        """
        if dump_path is None:
            safe = (state_key or "page").replace("/", "_").replace(":", "_")
            dump_path = "/data/local/tmp/obs_%s.xml" % safe
        try:
            driver.shell("uitest dumpLayout -p %s" % dump_path)
        except Exception:
            return ""
        s = driver.shell("cat %s" % dump_path)
        if hasattr(s, "output"):
            s = s.output
        import hashlib
        dump_hash = hashlib.sha256((s or "").encode("utf-8", "replace")).hexdigest()[:16]
        self.record_page_state(state_key=state_key, dump_path=dump_path,
                               dump_hash=dump_hash, extra={"reason": reason})
        return s


# Module-level singleton + functional wrappers
_OBS = ObservationCache()


def record_page_state(*a, **k):
    return _OBS.record_page_state(*a, **k)


def record_control_index(*a, **k):
    return _OBS.record_control_index(*a, **k)


def record_transition_edge(*a, **k):
    return _OBS.record_transition_edge(*a, **k)


def lookup_control(*a, **k):
    return _OBS.lookup_control(*a, **k)


def lookup_transition_path(*a, **k):
    return _OBS.lookup_transition_path(*a, **k)


def invalidate_observation_rows(*a, **k):
    return _OBS.invalidate_observation_rows(*a, **k)


def dump_once_or_reuse(*a, **k):
    return _OBS.dump_once_or_reuse(*a, **k)
