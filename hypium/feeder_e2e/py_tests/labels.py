# -*- coding: utf-8 -*-
"""
labels.py -- Central registry of UI strings for Feeder RSS Reader (HMOS port).

Every label is grounded on the spec page structure + expected Harmony labels.
NO Android ui_info captures are available (Compose app, no XML view trees).
Selectors are derived from the spec's expected page structure and English labels.
The implementation agent re-grounds against the real Harmony dump in Phase 3.

Append-only: add entries under a `# -- <section> --` header.
NEVER reorder or delete existing keys -- other test files import via `from .labels import L`.
"""

L: dict[str, str] = {

    # -- App identity / toolbar --
    'toolbar_title_all_feeds':     'All Feeds',
    'toolbar_title_saved':         'Saved Articles',
    'toolbar_title_settings':      'Settings',
    'toolbar_title_sync':          'Device sync',
    'toolbar_title_text_settings': 'Text settings',
    'toolbar_title_search':        'Search feed',
    'toolbar_title_add_feed':      'Add feed',
    'toolbar_title_edit_feed':     'Edit feed',
    'toolbar_title_reader':        '',          # reader has no fixed title

    # -- Navigation drawer --
    'drawer_all_feeds':            'All Feeds',
    'drawer_saved_articles':       'Saved Articles',

    # -- Feed list --
    'empty_nothing_to_read':       'Nothing to read here',
    'empty_open_drawer':           'Dismiss',
    'empty_add_feed':              'Add feed',
    'fab_mark_all_read':           '',          # FAB is a checkmark icon, no text

    # -- Overflow menu items --
    'overflow_mark_all_read':      'Mark all as read',
    'overflow_synchronize':        'Sync current feed',
    'overflow_add_feed':           'Add feed',
    'overflow_edit_feed':          'Edit feed',
    'overflow_delete_feed':        'Delete feed',
    'overflow_import_opml':        'Import feeds from OPML',
    'overflow_export_opml':        'Export feeds to OPML',
    'overflow_import_saved':       'Import saved articles',
    'overflow_export_saved':       'Export saved articles',
    'overflow_settings':           'Settings',
    'platform_unavailable':        'Platform file picker unavailable',

    # -- Filter menu --
    'filter_unread':               'Unread',
    'filter_saved':                'Saved',
    'filter_recently_read':        'Recently Read',
    'filter_read':                 'Read',

    # -- Feed item context menu --
    'ctx_open_reader':             'Open in Reader',
    'ctx_open_custom_tab':         'Open in Custom Tab',
    'ctx_open_browser':            'Open in Browser',
    'ctx_mark_above':              'Mark Above as Read',
    'ctx_mark_below':              'Mark Below as Read',
    'ctx_toggle_bookmark':         'Toggle Bookmark',
    'ctx_share':                   'Share',

    # -- Article reader overflow --
    'reader_share':                'Share',
    'reader_summarize':            'Summarize',
    'reader_translate':            'Translate',
    'reader_show_original':        'Show original',
    'reader_mark_unread':          'Mark as unread',
    'reader_save_article':         'Save article',
    'reader_unsave_article':       'Unsave article',
    'reader_read_aloud':           'Read article',

    # -- Article reader states --
    'fetching_full_article':       'Fetching full article...',
    'failed_full_missing_body':    'Failed to fetch full article: missing body',
    'failed_full_missing_link':    'Failed to fetch full article: missing link',
    'failed_full_not_html':        'Failed to fetch full article: not HTML',
    'failed_full_too_large':       'Failed to fetch full article: too large',
    'failed_full_generic':         'Failed to fetch full article',
    'open_in_browser_btn':         'Open in browser',

    # -- Search feed screen --
    'search_go':                   'Search',
    'search_add_anyway':           'Add anyway',
    'search_fixture_title':        'Example Fixture Feed',
    'search_fixture_url':          'https://example.com/fixture-feed.xml',
    'search_subscribe':            'Subscribe',
    'search_failed_download':      'Failed to download',

    # -- Add/Edit feed screen --
    'edit_url_label':              'URL',
    'edit_title_label':            'Title',
    'edit_tag_label':              'Tag',
    'edit_invalid_url':            'Invalid URL',
    'edit_full_text_toggle':       'Fetch full articles by default',
    'edit_summarize_toggle':       'Summarize on open',
    'edit_og_images_toggle':       'Fetch OG images',
    'edit_notify_toggle':          'Notify for new items',
    'edit_skip_dupes_toggle':      'Skip duplicate articles',
    'edit_alt_ids_toggle':         'Generate extra unique IDs',
    'edit_opener_default':         'Use app default',
    'edit_opener_reader':          'Open in Reader',
    'edit_opener_browser':         'Open in default browser',
    'edit_ok':                     'OK',
    'edit_cancel':                 'Cancel',

    # -- Settings --
    'setg_theme':                  'Theme',
    'setg_theme_system':           'System',
    'setg_theme_day':              'Day',
    'setg_theme_night':            'Night',
    'setg_theme_eink':             'E-Ink',
    'setg_dark_preference':        'Dark theme preference',
    'setg_dark_black':             'Black',
    'setg_dark_dark':              'Dark',
    'setg_block_list':             'Block list',
    'setg_block_apply_summaries':  'Apply to summaries',
    'setg_block_pattern_placeholder': 'Pattern (e.g. spam*)',
    'setg_block_add':              'Add',
    'setg_block_remove':           'Remove',
    'setg_block_close':            'Close',
    'setg_notify_new_items':       'Notify for new items',
    'setg_text_settings':          'Text settings',
    'setg_sync_frequency':         'Check for updates',
    'setg_sync_manual':            'Manual',
    'setg_sync_15min':             '15 min',
    'setg_sync_30min':             '30 min',
    'setg_sync_1h':                '1 hour',
    'setg_sync_3h':                '3 hours',
    'setg_sync_6h':                '6 hours',
    'setg_sync_12h':               '12 hours',
    'setg_sync_24h':               '24 hours',
    'setg_sync_on_startup':        'On startup',
    'setg_sync_wifi_only':         'Only on WiFi',
    'setg_sync_charging_only':     'Only when charging',
    'setg_max_feed_items':         'Max feed items',
    'setg_battery_optimization':   'Battery optimization',
    'setg_device_sync':            'Device sync',
    'setg_sort':                   'Sort',
    'setg_sort_newest':            'Newest first',
    'setg_sort_oldest':            'Oldest first',
    'setg_show_fab':               'Show FAB',
    'setg_open_drawer_fab':        'Open drawer on FAB',
    'setg_feed_item_style':        'Feed item style',
    'setg_style_card':             'Card',
    'setg_style_compact_card':     'Compact Card',
    'setg_style_compact':          'Compact',
    'setg_style_super_compact':    'Super Compact',
    'setg_max_lines':              'Max lines',
    'setg_show_only_title':        'Show only title',
    'setg_swipe_read':             'Swipe to mark as read',
    'setg_swipe_disabled':         'Disabled',
    'setg_swipe_end':              'Only from end',
    'setg_swipe_anywhere':         'From anywhere',
    'setg_mark_read_scroll':       'Mark as read on scroll',
    'setg_show_thumbnails':        'Show thumbnails',
    'setg_show_reading_time':      'Show reading time',
    'setg_show_title_unread':      'Show title unread count',
    'setg_default_opener':         'Open item by default with',
    'setg_opener_reader':          'Reader',
    'setg_opener_custom_tab':      'Custom Tab',
    'setg_opener_browser':         'Browser',
    'setg_link_opener':            'Open links with',
    'setg_split_screen':           'Open browser in split screen',
    'setg_paging_mode':            'Paging mode',
    'setg_animated_paging':        'Animated paging',
    'setg_image_wifi_only':        'Only on WiFi',
    'setg_tts_detect_lang':        'Use detect language',
    'setg_summary_api':            'Summary API settings',
    'setg_translation_api':        'Translation API settings',
    'setg_translate_feed_cards':   'Translate feed cards by default',
    'setg_translate_articles':     'Translate articles by default',
    'setg_send_bug_report':        'Send bug report',

    # -- Delete feed dialog --
    'dialog_delete_feed_title':    'Delete feed',

    # -- Edit feed selection dialog --
    'dialog_edit_feed_title':      'Edit feed',

    # -- Block list dialog --
    'dialog_block_list_title':     'Block list',

    # -- Sync screen --
    'sync_scan_code':              'Scan or enter code',
    'sync_start_new':              'Start new sync chain',
    'sync_code_label':             'Sync code',
    'sync_secret_key_label':       'Secret key',
    'sync_join':                   'Join sync chain',
    'sync_add_device':             'Add new device',
    'sync_leave':                  'Leave sync chain',

    # -- Leave sync chain dialog --
    'dialog_leave_sync_title':     'Leave sync chain',

    # -- Text settings --
    'text_add_font':               'Add font',

    # -- Dialog buttons --
    'btn_ok':                      'OK',
    'btn_cancel':                  'Cancel',
    'btn_confirm':                 'Confirm',
    'btn_delete':                  'Delete',

    # -- Feed notifications dialog --
    'dialog_feed_notifications':   'Feed notifications',
}
