# Backlog

## Unit tests to rebuild on MenaVela guides

Removed on 2026-11-28 when the code was copied from AsiaVela, because each one read an AsiaVela guide (Japan, Thailand, Vietnam, Taiwan, Cambodia...) that is not in this repository. The originals are in YukiIkemori/mononippon, asiavela/tools/. Rewrite each against a MenaVela guide or a small fixture once the first edition exists.

- `test_airport_names.AirportNameTests.test_git_snapshot_paths_are_project_relative`
- `test_booking_links.AnswerBooking.test_twelvego_route_url`
- `test_booking_links.RenderedComponents.test_stay_guide_districts_with_three_hotels`
- `test_booking_links.RenderedComponents.test_trip_needs_box`
- `test_booking_links.Stay22Links.test_area_link_unchanged`
- `test_calendar_sources.CalendarSourceRendering.test_bibliography_deduplicates_row_urls_and_excludes_unrelated_guide_sources`
- `test_calendar_sources.CalendarSourceRendering.test_csv_preserves_event_columns_and_exports_each_rows_source_urls`
- `test_calendar_sources.CalendarSourceRendering.test_each_row_has_a_fifth_source_cell_and_its_own_checked_dates`
- `test_calendar_sources.CalendarSourceRendering.test_live_location_keeps_its_localized_link_and_plain_english_fallback`
- `test_calendar_sources.CalendarSourceRendering.test_reviewed_location_uses_a_plain_name_in_html_and_csv`
- `test_flight_gateway.GatewayTests`
- `test_generate_i18n.CollapsedReferences.test_sources_and_photo_credits_are_closed_details_with_the_advice_outside`
- `test_generate_i18n.PhotoCopy.test_exact_shared_credit_is_localized_and_unknown_notes_are_unchanged`
- `test_generate_i18n.PhotoCopy.test_legacy_front_signatures_keep_preview_alt_localized_in_shell`
- `test_generate_i18n.PhotoCopy.test_rendered_article_localizes_body_and_credit_without_changing_metadata`
- `test_itinerary_stops.ItineraryStopsTests.test_published_route_regressions_and_all_explicit_lists`
- `test_itinerary_stops.ItineraryStopsTests.test_real_map_svg_keeps_excluded_transfer_marker`
- `test_maintenance.LinkTests.test_url_parentheses`
- `test_reader_layer.OfficialBox.test_english_is_unchanged`
- `test_reader_layer.OfficialBox.test_own_ministry_comes_first_after_the_entry_page`
- `test_reader_layer.OfficialBox.test_unverified_page_is_labelled_as_the_country_list`
- `test_reader_layer.Yours.test_entry_table_cell`
- `test_reader_layer.Yours.test_hold_list_waits_until_the_date`
- `test_reader_layer.Yours.test_line_under_the_answer_of_the_entry_guide_only`
- `test_translation_identity_exceptions.ApprovedIdentityTests`
- `test_validate_cache.CheckerFilesTest.test_cache_returns_same_result`