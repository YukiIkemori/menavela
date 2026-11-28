"""Booking-sensitive translation rules and site-copy coverage."""
import json
import re
from pathlib import Path
import tempfile
import unittest

from site_translation_checks import site_checks, site_pairs
from translation_check import text_checks
from translation_currency import currency_issues
from translation_dates import date_issues, date_tokens
from translation_negation import negation_issues


class CurrencyChecks(unittest.TestCase):
    def test_spanish_hour_range_keeps_prices_and_occurrence_counts_strict(self):
        source = 'Marshrutkas from KGS 500, 6–7 hours; taxi KGS 100.'
        target = 'Marshrutkas desde KGS 500, 6–7 horas; taxi KGS 100.'
        self.assertEqual(currency_issues('es', source, target), [])
        for changed in (target.replace('KGS 500', 'KGS 501'),
                        target.replace('KGS 500', ''),
                        target.replace('KGS 100', 'USD 100')):
            with self.subTest(target=changed):
                self.assertTrue(currency_issues('es', source, changed))
        self.assertTrue(currency_issues('es',
                                        'KGS 500 and KGS 500, 6–7 hours; taxi KGS 100.', target))
        self.assertTrue(currency_issues('es', 'KGS 500, 6–7', 'KGS 500, 6–8'))
        self.assertTrue(currency_issues('es', 'KGS 500, 6–7 hours',
                                        'KGS 500, 6–7 horarias'))
        code_source = 'FRL500-1 KGS 500, 6–7 hours.'
        self.assertEqual(currency_issues('es', code_source, 'FRL500-1 KGS 500, 6–7 horas.'), [])
        for changed in ('FRL500-1 KGS, 6–7 horas.',
                        'FRL500-1 KGS 501, 6–7 horas.'):
            with self.subTest(target=changed):
                self.assertTrue(currency_issues('es', code_source, changed))

    def test_spanish_hour_unit_guard_does_not_hide_wrong_or_missing_durations(self):
        source = 'KGS 501, 6–7 hours; then KGS 101, 9 hours.'
        target = 'KGS 501, 6–7 horas; luego KGS 101, 9 horas.'
        self.assertEqual(text_checks('es', source, target, strict=True), ([], []))
        for changed in (target.replace('6–7', '6–8'),
                        target.replace('6–7', '7'),
                        target.replace('; luego KGS 101, 9 horas', '; luego KGS 101')):
            with self.subTest(target=changed):
                self.assertTrue(text_checks('es', source, changed, strict=True)[0])

    def test_german_hour_range_does_not_extend_a_shared_price_list(self):
        source = 'Marshrutkas from KGS 500, 6–7 hours; taxi KGS 100.'
        target = 'Marschrutkas ab KGS 500, 6–7 Stunden; Taxi KGS 100.'
        self.assertEqual(currency_issues('de', source, target), [])
        for changed in (target.replace('KGS 500', 'KGS 501'),
                        target.replace('KGS 500', ''),
                        target.replace('KGS 100', 'USD 100')):
            with self.subTest(target=changed):
                self.assertTrue(currency_issues('de', source, changed))
        self.assertTrue(currency_issues('de', 'KGS 500, 6–7', 'KGS 500, 6–8'))
        self.assertTrue(currency_issues('de', 'KGS 500 and KGS 500, 6–7 hours',
                                        'KGS 500, 6–7 Stunden'))

    def test_tour_code_digits_cannot_bind_to_or_replace_an_adjacent_price(self):
        source = 'FRL16-1 BND 155 per adult.'
        target = 'FRL16-1 BND 155 pro Erwachsenem.'
        self.assertEqual(currency_issues('de', source, target), [])
        for changed in ('FRL16-1 BND 156 pro Erwachsenem.',
                        'FRL16-1 BND pro Erwachsenem.',
                        'FRL155-1 BND pro Erwachsenem.',
                        'FRL16-1 USD 155 pro Erwachsenem.'):
            with self.subTest(target=changed):
                self.assertTrue(currency_issues('de', source, changed))
        self.assertEqual(currency_issues('de', 'BND155', '155BND'), [])
        self.assertTrue(currency_issues('de', source + ' BND 155.', target))
    def test_romanian_day_label_before_fare_is_not_a_shared_amount(self):
        source = 'Dinner on day 6 at KZT 3,000/7,500/10,000 each.'
        target = 'Cina în ziua 6, la KZT 3.000/7.500/10.000 de persoană.'
        self.assertEqual(text_checks('ro', source, target, strict=True)[0], [])
        for wrong in (target.replace('ziua 6', 'ziua 7'),
                      target.replace('7.500', '7.501'),
                      target.replace('KZT 3.000', 'EUR 3.000')):
            self.assertTrue(text_checks('ro', source, wrong, strict=True)[0])

    def test_norwegian_bus_identifier_cannot_join_or_replace_its_fare(self):
        source = 'Airport bus No. 92 at KZT 120; app taxis from KZT 400.'
        target = 'Flybuss nr. 92 til KZT 120; appdrosjer fra KZT 400.'
        self.assertEqual(currency_issues('no', source, target), [])
        self.assertEqual(currency_issues('no', source, target.replace('til KZT 120', 'til 120 KZT')), [])
        for changed in (target.replace('KZT 120', 'KZT 121'),
                        target.replace('KZT 400', 'KZT 401'),
                        target.replace('KZT 120', 'USD 120'),
                        target.replace('KZT 120', ''),
                        target.replace('nr. 92 til KZT 120', 'nr. 120 til KZT')):
            with self.subTest(target=changed):
                self.assertTrue(currency_issues('no', source, changed))
        self.assertTrue(currency_issues('no', source + ' Another KZT 120.', target))
        self.assertEqual(currency_issues('no', 'KZT 92 to 120', 'KZT 92 til 120'), [])
        self.assertTrue(currency_issues('no', 'KZT 92 to 120', 'KZT 92 til 121'))
        self.assertTrue(currency_issues('no', 'KZT 92 to 120', 'KZT 120'))

    def test_danish_bus_identifier_cannot_join_or_replace_its_fare(self):
        source = 'Airport bus No. 92 at KZT 120; app taxis from KZT 400.'
        target = 'Lufthavnsbus nr. 92 til KZT 120; app-taxier fra KZT 400.'
        self.assertEqual(currency_issues('da', source, target), [])
        self.assertEqual(currency_issues('da', source, target.replace('til KZT 120', 'til 120 KZT')), [])
        for changed in (target.replace('KZT 120', 'KZT 121'),
                        target.replace('KZT 400', 'KZT 401'),
                        target.replace('KZT 120', 'USD 120'),
                        target.replace('KZT 120', ''),
                        target.replace('nr. 92 til KZT 120', 'nr. 120 til KZT')):
            with self.subTest(target=changed):
                self.assertTrue(currency_issues('da', source, changed))
        self.assertTrue(currency_issues('da', source + ' Another KZT 120.', target))
        self.assertEqual(currency_issues('da', 'KZT 92 to 120', 'KZT 92 til 120'), [])
        self.assertTrue(currency_issues('da', 'KZT 92 to 120', 'KZT 92 til 121'))
        self.assertTrue(currency_issues('da', 'KZT 92 to 120', 'KZT 120'))

    def test_localized_plan_days_do_not_extend_vnd_prices(self):
        source = 'HVN7 (VND 120,000, 7 days), HVN15 (VND 160,000, 15 days)'
        for lang, target in [
            ('fr', 'HVN7 (VND 120\u00a0000, 7 jours), HVN15 (VND 160\u00a0000, 15 jours)'),
            ('es', 'HVN7 (VND 120.000, 7 días), HVN15 (VND 160.000, 15 días)'),
            ('it', 'HVN7 (VND 120.000, 7 giorni), HVN15 (VND 160.000, 15 giorni)'),
            ('nl', 'HVN7 (VND 120.000, 7 dagen), HVN15 (VND 160.000, 15 dagen)'),
            ('pt', 'HVN7 (VND 120.000, 7 dias), HVN15 (VND 160.000, 15 dias)'),
            ('sv', 'HVN7 (VND 120 000, 7 dagar), HVN15 (VND 160 000, 15 dagar)'),
            ('da', 'HVN7 (VND 120.000, 7 dage), HVN15 (VND 160.000, 15 dage)'),
            ('no', 'HVN7 (VND 120\u00a0000, 7 dager), HVN15 (VND 160\u00a0000, 15 dager)'),
            ('fi', 'HVN7 (VND 120\u00a0000, 7 päivää), HVN15 (VND 160\u00a0000, 15 päivää)'),
            ('ro', 'HVN7 (VND 120.000, 7 zile), HVN15 (VND 160.000, 15 zile)'),
        ]:
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, source, target), [])
                for wrong in (target.replace('120', '121', 1), target.replace('160', '161', 1),
                              target.replace('VND ', '', 1), target + ' VND 160,000'):
                    self.assertTrue(currency_issues(lang, source, wrong), wrong)

    def test_gate_numbers_before_thai_airport_surcharge_are_not_prices(self):
        source = 'Level 1 between Gates 4 and 7, THB 50 airport surcharge'
        targets = [
            ('de', 'Ebene 1 zwischen den Ausgängen 4 und 7, 50 THB Flughafenzuschlag'),
            ('fr', 'niveau 1 entre les portes 4 et 7, supplément aéroportuaire de THB 50'),
            ('es', 'nivel 1 entre las puertas 4 y 7, suplemento aeroportuario de 50 THB'),
            ('no', 'nivå 1 mellom utgang 4 og 7, THB 50 i flyplasstillegg'),
        ]
        for lang, target in targets:
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, source, target), [])
                for wrong in (target.replace('50', '60'), target.replace('THB', 'VND'),
                              target.replace('THB', ''), target + ', THB 50'):
                    self.assertTrue(currency_issues(lang, source, wrong), wrong)

    def test_finnish_parcel_size_and_plan_duration_are_not_fares(self):
        cases = [
            ('JPY 5,780 per 160-size bag', 'JPY 5\u00a0780 / 160-koon laukku', 'JPY', '5\u00a0780'),
            ('VND 80,000 for 3 days', 'VND 80\u00a0000 / 3 päivää', 'VND', '80\u00a0000'),
        ]
        for source, target, code, amount in cases:
            with self.subTest(target=target):
                self.assertEqual(currency_issues('fi', source, target), [])
                for wrong in (target.replace(amount, amount.replace('80', '81').replace('780', '781')),
                              target.replace(code, 'USD'), target.replace(code + ' ', ''),
                              target + ' ' + code + ' 200'):
                    self.assertTrue(currency_issues('fi', source, wrong), wrong)

    def test_romanian_la_keeps_fare_range_endpoints(self):
        for source, target in [('KGS 200 to 250', 'de la KGS 200 la 250'),
                               ('GBP 550–650 per person', 'de la GBP 550 la 650 de persoană'),
                               ('KGS 1,000–1,500', 'de la KGS 1.000 la 1.500')]:
            with self.subTest(target=target):
                self.assertEqual(currency_issues('ro', source, target), [])
                for wrong in (target.replace('250', '251').replace('650', '651').replace('1.500', '1.501'),
                              target.rsplit(' la ', 1)[0],
                              target.replace('KGS', 'EUR').replace('GBP', 'EUR')):
                    self.assertTrue(currency_issues('ro', source, wrong))

    def test_romanian_duration_units_after_fares(self):
        for source, target in [('KGS 750 and 240 minutes', 'KGS 750 și 240 de minute'),
                               ('KGS 679 and 175 minutes', 'KGS 679 și 175 de minute'),
                               ('KGS 750, 400–405 minutes', 'KGS 750, 400 la 405 minute'),
                               ('KGS 80, 1.5–2 hours', 'KGS 80, 1,5 la 2 ore')]:
            with self.subTest(target=target):
                self.assertEqual(currency_issues('ro', source, target), [])
                self.assertTrue(currency_issues('ro', source, target.replace('KGS ', 'KGS 9', 1)))
                self.assertTrue(currency_issues('ro', source, target.replace('KGS', 'EUR')))
                wrong = target.replace('240', '241').replace('175', '176').replace('405', '406').replace('1,5', '1,6')
                errors, _ = text_checks('ro', source, wrong)
                self.assertTrue(any('numbers missing' in e for e in errors), errors)
        self.assertTrue(currency_issues('ro', 'KGS 1.5–2', 'KGS 1,5 la 3'))
        self.assertTrue(currency_issues('ro', 'KGS 2', 'KGS 3 ore'))

    def test_romanian_bus_number_does_not_join_a_la_fare(self):
        source = 'Bus 1 fare KGS 40 by card.'
        target = 'Autobuzul 1 la KGS 40 cu cardul.'
        self.assertEqual(currency_issues('ro', source, target), [])
        for wrong in (target.replace('KGS 40', 'KGS 41'), target.replace('KGS 40', ''),
                      target.replace('KGS', 'EUR')):
            self.assertTrue(currency_issues('ro', source, wrong))
        errors, _ = text_checks('ro', source, target.replace(' 1 ', ' 2 '))
        self.assertTrue(any('numbers missing' in e for e in errors), errors)

    def test_hungarian_inflected_shared_currency_amounts(self):
        source = 'Rooms KGS 3,000, 8,984 or 11,125.'
        target = 'Szobára KGS 3000-et, 8984-et vagy 11 125-öt számoljon.'
        self.assertEqual(currency_issues('hu', source, target), [])
        for wrong in (target.replace('8984', '8985'), target.replace('11 125', '11 126'),
                      target.replace('8984-et vagy ', ''), target.replace('KGS', 'EUR')):
            with self.subTest(target=wrong):
                self.assertTrue(currency_issues('hu', source, wrong))

    def test_hungarian_price_change_case_endings(self):
        source = 'Adult ticket increased from KGS 200 to 250.'
        target = 'A felnőttjegy KGS 200-ról 250-re emelkedett.'
        self.assertEqual(currency_issues('hu', source, target), [])
        for wrong in (target.replace('200', '201'), target.replace('250', '251'),
                      'A felnőttjegy KGS 200 maradt.'):
            with self.subTest(target=wrong):
                self.assertTrue(currency_issues('hu', source, wrong))

    def test_hungarian_durations_after_fares_remain_quantities(self):
        for source, target in [('KGS 50, 1–2 hours', 'KGS 50, 1–2 óra'),
                               ('KGS 100, 1.5 hours', 'KGS 100, 1,5 órát'),
                               ('KGS 750, 400–405 minutes', 'KGS 750, 400–405 perc')]:
            with self.subTest(target=target):
                self.assertEqual(currency_issues('hu', source, target), [])
                self.assertTrue(currency_issues('hu', source, target.replace('KGS', 'EUR')))
                self.assertTrue(currency_issues('hu', source, target.replace('KGS ', 'KGS 9', 1)))
                wrong = target.replace('1–2', '1–3').replace('1,5', '1,6').replace('405', '406')
                errors, _ = text_checks('hu', source, wrong)
                self.assertTrue(any('numbers missing' in e for e in errors), errors)
        self.assertTrue(currency_issues('hu', 'KGS 1.5–2', 'KGS 1,5–3'))
        self.assertTrue(currency_issues('hu', 'KGS 2', 'KGS 3 óra'))

    def test_hungarian_explicit_age_units_are_not_prices(self):
        source = 'Adult KGS 250, children aged 7–14 KGS 180, under 7 free.'
        target = 'Felnőtt KGS 250, 7–14 éves gyermek KGS 180, 7 év alatt ingyenes.'
        self.assertEqual(currency_issues('hu', source, target), [])
        for wrong in (target.replace('KGS 180', 'KGS 181'), target.replace('KGS 180', '')):
            with self.subTest(target=wrong):
                self.assertTrue(currency_issues('hu', source, wrong))
        for wrong in (target.replace('7–14', '8–14'), target.replace('7–14', '7–15'),
                      target.replace('7 év alatt', '8 év alatt')):
            errors, _ = text_checks('hu', source, wrong)
            self.assertTrue(any('numbers missing' in e for e in errors), errors)
        self.assertEqual(currency_issues('hu', 'KGS 14', 'KGS 14 gyermekeknek'), [])

    def test_hungarian_bus_route_suffix_does_not_extend_fares(self):
        source = 'Town marshrutka KGS 20, bus 109 from the station, taxi KGS 100.'
        target = 'Városi marsrutka KGS 20, 109-es a buszállomástól, taxi KGS 100.'
        self.assertEqual(currency_issues('hu', source, target), [])
        self.assertTrue(currency_issues('hu', source, target.replace('KGS 20', 'KGS 21')))
        errors, _ = text_checks('hu', source, target.replace('109-es', '110-es'))
        self.assertTrue(any('numbers missing' in e for e in errors), errors)
        self.assertTrue(currency_issues('hu', 'KGS 20, 109', 'KGS 20, 110'))

    def test_hungarian_exchange_rate_calendar_year_is_not_a_price(self):
        source = 'EUR 1 = KGS 97.54, daily rate 28 October 2026.'
        target = 'EUR 1 = KGS 97,54, 2026. október 28-i napi árfolyam.'
        self.assertEqual(currency_issues('hu', source, target), [])
        self.assertTrue(currency_issues('hu', source, target.replace('97,54', '97,55')))
        errors, _ = text_checks('hu', source, target.replace('2026', '2027'))
        self.assertTrue(any('date' in e for e in errors), errors)
        self.assertTrue(currency_issues('hu', 'KGS 2026', 'KGS 2027'))

    def test_local_number_notation_and_currency_position(self):
        for lang, target in [('de', '1349 USD'), ('fr', '1\u202f349 USD'),
                             ('cs', 'USD 1 349')]:
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, 'USD1,349', target), [])

    def test_equal_amount_with_wrong_currency(self):
        self.assertTrue(currency_issues('de', 'Pay USD 1349.', 'Zahlen Sie EUR 1349.'))

    def test_amounts_cannot_move_between_currency_codes(self):
        self.assertTrue(currency_issues('fr', 'USD 20 or EUR 30', '20 EUR ou 30 USD'))

    def test_aliases_and_multiple_amounts(self):
        self.assertEqual(currency_issues('de', 'RM 40 and US$ 20', '40 MYR und 20 USD'), [])
        self.assertTrue(currency_issues('de', 'USD 20 plus USD 5', 'USD 20'))

    def test_shared_currency_ranges_allow_explicit_repeated_codes(self):
        self.assertEqual(currency_issues('de', 'USD 100 or 200', '100 USD oder 200 USD'), [])

    def test_list_of_price_ranges_is_not_one_grouped_amount(self):
        source = 'restaurants mostly TRY 200–400, 400–600 and 400–1,000; pide places TRY 200–400.'
        target = 'Restaurants meist TRY 200–400, 400–600 und 400–1.000; Pide-Lokale TRY 200–400.'
        self.assertEqual(text_checks('de', source, target), ([], []))
        self.assertEqual(currency_issues('de', source, target), [])
        self.assertTrue(currency_issues('de', source, target.replace('400–600', '500–600')))

    def test_identical_prices_retain_multiplicity(self):
        self.assertTrue(currency_issues('de', 'USD 10 plus USD 10', 'USD 10'))

    def test_currency_inserted_inside_a_clock_is_not_the_fare(self):
        source = 'Private tour 08:30–12:30, THB 2,300 per person for two.'
        corrupt = 'Privát túra 08:30–12:THB30, 2300 személyenként két főre.'
        corrected = 'Privát túra 08:30–12:30, 2300 THB személyenként két főre.'
        self.assertTrue(currency_issues('hu', source, corrupt))
        self.assertEqual(currency_issues('hu', source, corrected), [])

    def test_native_yen_inflections_and_qualified_dollar_words(self):
        for lang, source, target in [('fi', 'Pay JPY 20', 'Maksa 20 jenillä'),
                                     ('hu', 'JPY 20', '20 jenért'),
                                     ('fi', 'Pay USD 20', 'Maksa 20 Yhdysvaltain dollareina')]:
            with self.subTest(lang=lang, target=target):
                self.assertEqual(currency_issues(lang, source, target), [])

    def test_romanian_negative_is_not_a_bhutan_currency_amount(self):
        self.assertTrue(currency_issues('ro', 'BTN 20 and USD 20', 'Nu 20 USD'))

    def test_singapore_symbol_ranges_in_both_positions(self):
        for source, target in [('S$10–20', '10–20 SGD'), ('SGD 10–20', '10–20 S$')]:
            with self.subTest(source=source, target=target):
                self.assertEqual(currency_issues('de', source, target), [])

    def test_dated_suffix_fare_range_is_not_a_clock(self):
        source = 'Read27October2026:596-959GBP winter returns'
        target = 'Am 27. Oktober 2026 gelesen: GBP 596–959 für Winterflüge'
        self.assertEqual(currency_issues('de', source, target), [])
        for corrupt in (target.replace('596', '597'), target.replace('959', '960'), 'GBP 959'):
            with self.subTest(target=corrupt):
                self.assertTrue(currency_issues('de', source, corrupt))
        self.assertEqual(currency_issues('fr', 'GBP 50', '08:30–10:30, GBP 50'), [])

    def test_inferred_hour_ranges_are_not_currency_amounts(self):
        source = 'KGS 80, 1.5–2 h; KGS 100, 1.5 h'
        for lang, target in [('de', 'KGS 80, 1,5–2 Std.; KGS 100, 1,5 Std.'),
                             ('fr', 'KGS 80, de 1,5 à 2 h ; KGS 100, 1,5 h')]:
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('KGS 80', 'KGS 81')))
                errors, _ = text_checks(lang, source, target.replace('2 h', '3 h').replace('2 Std.', '3 Std.'))
                self.assertTrue(any('numbers missing' in error for error in errors), errors)
        self.assertEqual(currency_issues('fr', 'KGS 50, 1–2 hours', 'KGS 50, 1 à 2 heures'), [])
        self.assertTrue(currency_issues('fr', 'KGS 1.5–2', 'KGS 1,5–3'))
        self.assertTrue(currency_issues('fr', 'KGS 5', 'KGS 6 h'))

    def test_bus_numbers_and_snapshot_years_are_not_prices(self):
        source = 'Bus 1 fare KGS 50 cash / 40 cashless'
        target = 'Bus 1 à KGS 50 en espèces / 40 sans espèces'
        self.assertEqual(currency_issues('fr', source, target), [])
        self.assertTrue(currency_issues('fr', source, target.replace('KGS 50', 'KGS 51')))
        errors, _ = text_checks('fr', source, target.replace('Bus 1', 'Bus 2'))
        self.assertTrue(any('numbers missing' in error for error in errors), errors)
        for lang, target in [('it', 'tariffa dell’autobus 1 KGS 50 in contanti / 40 senza contanti'),
                             ('it', 'autobus 1 a KGS 50 in contanti / 40 senza contanti'),
                             ('pl', 'cena autobusu 1 KGS 50 gotówką / 40 bezgotówkowo'),
                             ('pt', 'autocarro 1 a KGS 50 em dinheiro / 40 sem dinheiro'),
                             ('no', 'buss 1 til KGS 50 kontant / 40 kontantløst')]:
            with self.subTest(lang=lang, target=target):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('KGS 50', 'KGS 51')))
                errors, _ = text_checks(lang, source, target.replace(' 1 ', ' 2 ', 1))
                self.assertTrue(any('numbers missing' in error for error in errors), errors)
        source = 'October 2026 EUR/GBP snapshot'
        target = 'Valeurs EUR/GBP d’octobre 2026'
        self.assertEqual(currency_issues('fr', source, target), [])
        errors, _ = text_checks('fr', source, target.replace('2026', '2027'))
        self.assertTrue(any('numbers missing' in error for error in errors), errors)
        self.assertTrue(currency_issues('de', 'Pay 2026 EUR', 'Zahlen Sie 2027 EUR'))

    def test_spanish_u_joins_real_alternative_fares(self):
        self.assertEqual(currency_issues('es', 'KGS 1,000 or 800', 'KGS 1.000 u 800'), [])
        self.assertTrue(currency_issues('es', 'KGS 1,000 or 800', 'KGS 1.000 u 801'))
        self.assertTrue(currency_issues('es', 'KGS 1,000 or 800', 'KGS 1.000 u JPY 800'))

    def test_italian_hour_ranges_do_not_add_currency_amounts(self):
        source = 'KGS 50, 1–2 hours; KGS 100'
        target = 'KGS 50, 1–2 ore; KGS 100'
        self.assertEqual(currency_issues('it', source, target), [])
        self.assertTrue(currency_issues('it', source, target.replace('KGS 50', 'KGS 51')))
        errors, _ = text_checks('it', source, target.replace('1–2 ore', '1–3 ore'))
        self.assertTrue(any('numbers missing' in error for error in errors), errors)
        self.assertTrue(currency_issues('it', 'KGS 1–2', 'KGS 1–3'))
        self.assertTrue(currency_issues('it', 'KGS 2', 'KGS 3 ore'))

    def test_compact_duration_minutes_before_a_separate_fare(self):
        source = '2 h 55 and KGS 679'
        for lang, target in [('nl', '2 uur 55 minuten en KGS 679'), ('de', '2 Std. 55 und KGS 679'),
                             ('fr', '2 h 55 et KGS 679'), ('es', '2 h 55 y KGS 679'), ('it', '2 h 55 e KGS 679')]:
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('KGS 679', 'KGS 680')))
                self.assertTrue(currency_issues(lang, source, target.replace('KGS 679', '')))
                errors, _ = text_checks(lang, source, target.replace('55', '54', 1))
                self.assertTrue(any('numbers missing' in error for error in errors), errors)
        self.assertEqual(currency_issues('nl', 'Rent 2 h 55 GBP', 'Huur 2 uur GBP 55'), [])
        self.assertTrue(currency_issues('nl', 'Rent 2 h 55 GBP', 'Huur 2 uur GBP 56'))

    def test_dutch_duration_ranges_and_price_changes(self):
        for source, target in [('KGS 80, 1.5–2 h', 'KGS 80, 1,5 tot 2 uur'),
                               ('KGS 500, 6–7 hours', 'KGS 500, 6 tot 7 uur'),
                               ('KGS 750, 400–405 minutes', 'KGS 750, 400 tot 405 minuten'),
                               ('from KGS 200 to 250', 'van KGS 200 naar 250')]:
            with self.subTest(target=target):
                self.assertEqual(currency_issues('nl', source, target), [])
                changed = target.replace('KGS 80', 'KGS 81').replace('KGS 500', 'KGS 501')
                changed = changed.replace('KGS 750', 'KGS 751').replace('KGS 200', 'KGS 201')
                self.assertTrue(currency_issues('nl', source, changed))
        self.assertTrue(currency_issues('nl', 'KGS 200 to 250', 'van KGS 200 naar 251'))
        self.assertTrue(currency_issues('nl', 'KGS 1.5–2', 'KGS 1,5 tot 3'))
        errors, _ = text_checks('nl', 'KGS 80, 1.5–2 h; KGS 100', 'KGS 80, 1,5 tot 3 uur; KGS 100')
        self.assertTrue(any('numbers missing' in error for error in errors), errors)

    def test_dutch_child_age_range_before_a_separate_fare(self):
        source = 'Adults KGS 250, children 7–14 KGS 180'
        target = 'Volwassenen KGS 250, kinderen van 7 tot 14 KGS 180'
        self.assertEqual(currency_issues('nl', source, target), [])
        self.assertTrue(currency_issues('nl', source, target.replace('KGS 180', 'KGS 181')))
        self.assertTrue(currency_issues('nl', source, target.replace('180', '')))
        for changed in (target.replace('van 7', 'van 8'), target.replace('tot 14', 'tot 15')):
            errors, _ = text_checks('nl', source, changed)
            self.assertTrue(any('numbers missing' in error for error in errors), errors)
        self.assertEqual(currency_issues('nl', 'KGS 14', 'KGS 14 voor kinderen'), [])
        self.assertTrue(currency_issues('nl', 'KGS 14', 'KGS 15 voor kinderen'))

    def test_polish_hour_units_do_not_extend_currency_ranges(self):
        for target in ('KGS 50, 1–2 godz.; KGS 100', 'KGS 50, 1–2 godziny; KGS 100',
                       'KGS 50, 1–2 godzin; KGS 100'):
            source = 'KGS 50, 1–2 hours; KGS 100'
            with self.subTest(target=target):
                self.assertEqual(currency_issues('pl', source, target), [])
                self.assertTrue(currency_issues('pl', source, target.replace('KGS 50', 'KGS 51')))
                errors, _ = text_checks('pl', source, target.replace('1–2', '1–3'))
                self.assertTrue(any('numbers missing' in error for error in errors), errors)
        self.assertTrue(currency_issues('pl', 'KGS 1–2', 'KGS 1–3'))
        self.assertTrue(currency_issues('pl', 'KGS 2', 'KGS 3 godz.'))

    def test_portuguese_duration_ranges_and_price_changes(self):
        for source, target in [('KGS 80, 1.5–2 h', 'KGS 80, 1,5 a 2 h'),
                               ('KGS 500, 6–7 hours', 'KGS 500, 6 a 7 horas'),
                               ('KGS 750, 400–405 minutes', 'KGS 750, 400 a 405 minutos'),
                               ('from KGS 200 to 250', 'de KGS 200 para 250')]:
            with self.subTest(target=target):
                self.assertEqual(currency_issues('pt', source, target), [])
                changed = target.replace('KGS 80', 'KGS 81').replace('KGS 500', 'KGS 501')
                changed = changed.replace('KGS 750', 'KGS 751').replace('KGS 200', 'KGS 201')
                self.assertTrue(currency_issues('pt', source, changed))
        self.assertTrue(currency_issues('pt', 'KGS 200 to 250', 'de KGS 200 para 251'))
        self.assertTrue(currency_issues('pt', 'KGS 1.5–2', 'KGS 1,5 a 3'))
        self.assertTrue(currency_issues('pt', 'KGS 2', 'KGS 3 horas'))
        errors, _ = text_checks('pt', 'KGS 80, 1.5–2 h; KGS 100', 'KGS 80, 1,5 a 3 h; KGS 100')
        self.assertTrue(any('numbers missing' in error for error in errors), errors)

    def test_czech_hour_units_and_duration_ranges_preserve_fares(self):
        for source, target in [('KGS 80, 1.5–2 h', 'KGS 80, 1,5 až 2 h'),
                               ('KGS 500, 6–7 hours', 'KGS 500, 6 až 7 hodin'),
                               ('KGS 750, 400–405 minutes', 'KGS 750, 400 až 405 minut'),
                               ('KGS 50, 1–2 hours', 'KGS 50, 1 až 2 hod.'),
                               ('KGS 50, 1–2 hours', 'KGS 50, 1 až 2 hodiny')]:
            with self.subTest(target=target):
                self.assertEqual(currency_issues('cs', source, target), [])
                wrong = target.replace('KGS 80', 'KGS 81').replace('KGS 500', 'KGS 501')
                wrong = wrong.replace('KGS 750', 'KGS 751').replace('KGS 50', 'KGS 51')
                self.assertTrue(currency_issues('cs', source, wrong))
                self.assertTrue(currency_issues('cs', source, target.replace('KGS', '')))
                changed = re.sub(r'(až )\d+', r'\g<1>3', target)
                errors, _ = text_checks('cs', source, changed)
                self.assertTrue(any('numbers missing' in error for error in errors), errors)
        self.assertEqual(currency_issues('cs', 'KGS 1–2', 'KGS 1 až 2'), [])
        self.assertTrue(currency_issues('cs', 'KGS 1–2', 'KGS 1 až 3'))
        self.assertTrue(currency_issues('cs', 'KGS 2', 'KGS 3 hod.'))

    def test_swedish_hour_units_do_not_extend_fare_ranges(self):
        for source, target in [('KGS 50, 1–2 hours', 'KGS 50, 1–2 timmar'),
                               ('KGS 80, 1.5–2 h', 'KGS 80, 1,5–2 tim'),
                               ('KGS 100, 1.5 h', 'KGS 100, 1,5 tim'),
                               ('KGS 200, 2 h', 'KGS 200, 2 tim'),
                               ('KGS 500, 6–7 hours', 'KGS 500, 6–7 timmar')]:
            with self.subTest(target=target):
                self.assertEqual(currency_issues('sv', source, target), [])
                wrong = target.replace('KGS 50', 'KGS 51').replace('KGS 80', 'KGS 81')
                wrong = wrong.replace('KGS 100', 'KGS 101').replace('KGS 200', 'KGS 201')
                wrong = wrong.replace('KGS 500', 'KGS 501')
                self.assertTrue(currency_issues('sv', source, wrong))
                self.assertTrue(currency_issues('sv', source, target.replace('KGS', '')))
        self.assertTrue(currency_issues('sv', 'KGS 1–2', 'KGS 1–3'))
        self.assertTrue(currency_issues('sv', 'KGS 2', 'KGS 3 tim'))
        errors, _ = text_checks('sv', 'KGS 80, 1.5–2 h; KGS 100', 'KGS 80, 1,5–3 tim; KGS 100')
        self.assertTrue(any('numbers missing' in error for error in errors), errors)

    def test_danish_hour_units_and_duration_ranges(self):
        for source, target in [('KGS 80, 1.5–2 h', 'KGS 80, 1,5 til 2 t.'),
                               ('KGS 100, 1.5 h', 'KGS 100, 1,5 t.'),
                               ('KGS 200, 2 h', 'KGS 200, 2 t.'),
                               ('KGS 500, 6–7 hours', 'KGS 500, 6 til 7 timer'),
                               ('KGS 750, 400–405 minutes', 'KGS 750, 400 til 405 minutter')]:
            with self.subTest(target=target):
                self.assertEqual(currency_issues('da', source, target), [])
                wrong = target.replace('KGS 80', 'KGS 81').replace('KGS 100', 'KGS 101')
                wrong = wrong.replace('KGS 200', 'KGS 201').replace('KGS 500', 'KGS 501')
                wrong = wrong.replace('KGS 750', 'KGS 751')
                self.assertTrue(currency_issues('da', source, wrong))
                self.assertTrue(currency_issues('da', source, target.replace('KGS', '')))
        self.assertTrue(currency_issues('da', 'KGS 1–2', 'KGS 1 til 3'))
        self.assertTrue(currency_issues('da', 'KGS 2', 'KGS 3 t.'))
        errors, _ = text_checks('da', 'KGS 80, 1.5–2 h; KGS 100', 'KGS 80, 1,5 til 3 t.; KGS 100')
        self.assertTrue(any('numbers missing' in error for error in errors), errors)

    def test_danish_child_age_range_before_a_separate_fare(self):
        source = 'Adults KGS 250, children 7–14 KGS 180'
        target = 'Voksne KGS 250, børn på 7 til 14 KGS 180'
        self.assertEqual(currency_issues('da', source, target), [])
        self.assertTrue(currency_issues('da', source, target.replace('KGS 180', 'KGS 181')))
        self.assertTrue(currency_issues('da', source, target.replace('180', '')))
        for wrong in (target.replace('på 7', 'på 8'), target.replace('til 14', 'til 15')):
            errors, _ = text_checks('da', source, wrong)
            self.assertTrue(any('numbers missing' in error for error in errors), errors)
        self.assertEqual(currency_issues('da', 'KGS 14', 'KGS 14 for børn'), [])
        self.assertTrue(currency_issues('da', 'KGS 14', 'KGS 15 for børn'))

    def test_norwegian_unpunctuated_hour_unit_preserves_fares(self):
        for source, target in [('KGS 80, 1.5–2 h', 'KGS 80, 1,5 til 2 t'),
                               ('KGS 100, 1.5 h', 'KGS 100, 1,5 t'),
                               ('KGS 200, 2 h', 'KGS 200, 2 t')]:
            with self.subTest(target=target):
                self.assertEqual(currency_issues('no', source, target), [])
                wrong = target.replace('KGS 80', 'KGS 81').replace('KGS 100', 'KGS 101')
                wrong = wrong.replace('KGS 200', 'KGS 201')
                self.assertTrue(currency_issues('no', source, wrong))
                self.assertTrue(currency_issues('no', source, target.replace('KGS', '')))
        self.assertTrue(currency_issues('no', 'KGS 1–2', 'KGS 1 til 3'))
        self.assertTrue(currency_issues('no', 'KGS 2', 'KGS 3 t'))
        errors, _ = text_checks('no', 'KGS 80, 1.5–2 h; KGS 100', 'KGS 80, 1,5 til 3 t; KGS 100')
        self.assertTrue(any('numbers missing' in error for error in errors), errors)

    def test_norwegian_child_age_range_before_a_separate_fare(self):
        source = 'Adults KGS 250, children 7–14 KGS 180'
        target = 'Voksne KGS 250, barn fra 7 til 14 KGS 180'
        self.assertEqual(currency_issues('no', source, target), [])
        self.assertTrue(currency_issues('no', source, target.replace('KGS 180', 'KGS 181')))
        self.assertTrue(currency_issues('no', source, target.replace('180', '')))
        for wrong in (target.replace('fra 7', 'fra 8'), target.replace('til 14', 'til 15')):
            errors, _ = text_checks('no', source, wrong)
            self.assertTrue(any('numbers missing' in error for error in errors), errors)
        self.assertEqual(currency_issues('no', 'KGS 14', 'KGS 14 for barn'), [])
        self.assertTrue(currency_issues('no', 'KGS 14', 'KGS 15 for barn'))

    def test_finnish_case_suffixes_retain_both_price_change_endpoints(self):
        source = 'KGS 200 to 250'
        target = 'KGS 200:sta 250:een'
        self.assertEqual(currency_issues('fi', source, target), [])
        self.assertEqual(currency_issues('fi', source, 'KGS 200:stä 250:een'), [])
        self.assertTrue(currency_issues('fi', source, target.replace('200', '201')))
        self.assertTrue(currency_issues('fi', source, target.replace('250', '251')))
        self.assertTrue(currency_issues('fi', source, 'KGS 200:sta'))

    def test_finnish_explicit_age_units_are_not_currency_amounts(self):
        source = 'Adults KGS 250, children 7–14 KGS 180'
        for form in ('vuotiailta', 'vuotiaiden', 'vuotiaat'):
            target = f'Aikuisilta KGS 250, 7–14-{form} lapsilta KGS 180'
            with self.subTest(form=form):
                self.assertEqual(currency_issues('fi', source, target), [])
                self.assertTrue(currency_issues('fi', source, target.replace('KGS 180', 'KGS 181')))
                self.assertTrue(currency_issues('fi', source, target.replace('KGS 180', '')))
                for wrong in (target.replace('7–14', '8–14'), target.replace('7–14', '7–15')):
                    errors, _ = text_checks('fi', source, wrong)
                    self.assertTrue(any('numbers missing' in error for error in errors), errors)
        self.assertTrue(currency_issues('fi', 'KGS 14', 'KGS 15-vuotiaat'))

    def test_price_before_a_month_cannot_be_an_impossible_calendar_day(self):
        source = 'GBP 551 to GBP 646 for November 2026'
        target = 'GBP 551–646 marraskuun 2026'
        self.assertEqual(currency_issues('fi', source, target), [])
        self.assertTrue(currency_issues('fi', source, target.replace('551', '552')))
        self.assertTrue(currency_issues('fi', source, target.replace('646', '647')))
        self.assertEqual(currency_issues('fi', 'GBP 551', 'GBP 551, 14. marraskuuta 2026'), [])
        errors, _ = text_checks('fi', 'GBP 551, 14 November 2026', 'GBP 551, 15. marraskuuta 2026')
        self.assertTrue(any('date' in error for error in errors), errors)


    def test_free_child_age_does_not_join_following_prices(self):
        source = '¥750 for a day pass and free under 3, and ¥200 or ¥100 at a sento.'
        target = '¥750 za celodenní vstup, zdarma pro děti mladší 3 let a ¥200 nebo ¥100 v sentó.'
        self.assertEqual(currency_issues('cs', source, target), [])
        self.assertTrue(currency_issues('cs', source, target.replace('¥200 nebo ', '')))


    def test_explicit_small_price_is_not_an_age(self):
        self.assertEqual(currency_issues('cs', '¥3 and ¥200', '¥3 a ¥200'), [])
        self.assertTrue(currency_issues('cs', '¥3 and ¥200', '¥200'))


    def test_child_age_range_does_not_join_following_price(self):
        source = '¥600 aged 12 and over, ¥200 for ages 6 to 11 and ¥100 under 6.'
        target = '¥600 de la 12 ani, ¥200 pentru vârste de la 6 la 11 ani și ¥100 sub 6 ani.'
        self.assertEqual(currency_issues('ro', source, target), [])
        self.assertTrue(currency_issues('ro', source, target.replace('¥100 sub 6 ani', 'gratuit sub 6 ani')))


    def test_native_age_units_do_not_extend_shared_prices(self):
        source = 'Free under 3, and ¥200 or ¥100 for ages 6 to 11 and ¥50 under 6.'
        targets = [
            ('de', 'Unter 3 Jahren kostenlos, und ¥200 oder ¥100 für Kinder von 6 bis 11 Jahren und ¥50 unter 6 Jahren.'),
            ('fr', 'Gratuit pour les moins de 3 ans, et ¥200 ou ¥100 de 6 à 11 ans et ¥50 avant 6 ans.'),
            ('it', 'Gratuito sotto i 3 anni, e ¥200 o ¥100 da 6 a 11 anni e ¥50 sotto i 6 anni.'),
            ('es', 'Gratis para menores de 3 años, y ¥200 o ¥100 de 6 a 11 años y ¥50 para menores de 6 años.'),
            ('sv', 'Gratis under 3 år, och ¥200 eller ¥100 för barn 6–11 år och ¥50 under 6 år.'),
            ('nl', 'Gratis onder 3 jaar, en ¥200 of ¥100 voor kinderen van 6 tot 11 jaar en ¥50 onder 6 jaar.'),
            ('da', 'Gratis under 3 år, og ¥200 eller ¥100 fra 6 til 11 år og ¥50 under 6 år.'),
            ('no', 'Gratis under 3 år, og ¥200 eller ¥100 fra 6 til 11 år og ¥50 under 6 år.'),
            ('fi', 'Alle 3 vuotta ilmaiseksi, ja ¥200 tai ¥100 6–11-vuotiaille ja ¥50 alle 6 vuotta.'),
            ('pl', 'Bezpłatnie poniżej 3 lat, i ¥200 lub ¥100 dla dzieci od 6 do 11 lat i ¥50 poniżej 6 lat.'),
            ('pt', 'Grátis para menores de 3 anos, e ¥200 ou ¥100 dos 6 aos 11 anos e ¥50 para menores de 6 anos.'),
            ('cs', 'Zdarma do 3 let a ¥200 nebo ¥100 pro věk od 6 do 11 let a ¥50 do 6 let.'),
            ('hu', '3 év alatt ingyenes, és ¥200 vagy ¥100 6–11 éveseknek és ¥50 6 év alatt.'),
            ('ro', 'Gratuit sub 3 ani și ¥200 sau ¥100 de la 6 la 11 ani și ¥50 sub 6 ani.'),
        ]
        for lang, target in targets:
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('¥200', '¥201')))
                self.assertTrue(currency_issues(lang, source, target.replace('¥50', '')))


    def test_small_shared_prices_and_ranges_remain_checked(self):
        for lang, source, target, corrupt in [
            ('de', 'JPY 3 or 11', '3 oder 11 JPY', '11 JPY'),
            ('fr', 'JPY 3–11', 'de 3 à 11 JPY', 'de 4 à 11 JPY'),
            ('es', 'JPY 3–11', 'de 3 a 11 JPY', 'de 3 a 12 JPY'),
            ('hu', 'JPY 3 and 11', '3 és 11 JPY', '11 JPY'),
        ]:
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, corrupt))


    def test_year_units_stop_comma_separated_price_inference(self):
        source = '¥750, free under 3; ¥200 for ages 6 to 11 and ¥100 under 6.'
        units = [('de', 'Jahren'), ('fr', 'ans'), ('it', 'anni'), ('es', 'años'),
                 ('sv', 'år'), ('nl', 'jaar'), ('da', 'år'), ('no', 'år'),
                 ('fi', 'vuotta'), ('pl', 'lat'), ('pt', 'anos'), ('cs', 'let'),
                 ('hu', 'éveseknek'), ('ro', 'ani')]
        for lang, unit in units:
            with self.subTest(lang=lang):
                # A comma directly after an amount can start either another
                # shared price or an age bracket; its unit disambiguates it.
                target = f'¥750, 3 {unit}; ¥200, 6–11 {unit}; ¥100.'
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('¥100', '')))
        self.assertEqual(currency_issues('fi', source, '¥750, 3-vuotiaille; ¥200, 6–11-vuotiaille; ¥100.'), [])


    def test_senior_age_before_a_fare_is_not_another_price(self):
        source = 'Adults ¥1,000, university ¥600, high school ¥500, elementary ¥300, 65 or over ¥200'
        for lang, target in [
                ('de', 'Erwachsene ¥1.000, Studierende ¥600, Oberschüler ¥500, Grundschüler ¥300, ab 65 Jahren ¥200'),
                ('fr', 'Adultes ¥1 000, étudiants ¥600, lycéens ¥500, écoliers ¥300, 65 ans et plus ¥200'),
                ('es', 'Adultos ¥1.000, universitarios ¥600, secundaria ¥500, primaria ¥300, 65 o más ¥200')]:
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('¥200', '¥250')))
                self.assertTrue(currency_issues(lang, source, target.replace('¥200', '¥65')))
                self.assertTrue(currency_issues(lang, source, target.replace('¥200', '')))


    def test_senior_age_rule_keeps_genuine_65_yen_fares(self):
        self.assertEqual(currency_issues('de', '¥65 or ¥200', '¥65 oder ¥200'), [])
        self.assertTrue(currency_issues('de', '¥65 or ¥200', '¥66 oder ¥200'))
        self.assertEqual(currency_issues('de', '¥65 or over', '¥65 oder mehr'), [])
        self.assertTrue(currency_issues('de', '¥65 or over', '¥66 oder mehr'))
        self.assertEqual(currency_issues('de', '65 or over ¥65', 'Ab 65 Jahren ¥65'), [])
        self.assertTrue(currency_issues('de', '65 or over ¥65', 'Ab 65 Jahren ¥66'))


    def test_additional_native_senior_thresholds(self):
        source = 'Adults ¥1,000, elementary ¥300, 65 or over ¥200'
        for lang, target in [
                ('pt', 'Adultos ¥1000, ensino primário ¥300, 65 ou mais ¥200'),
                ('pt', 'Adultos ¥1000, ensino primário ¥300, 65 anos ou mais ¥200'),
                ('sv', 'Vuxna ¥1 000, grundskoleelever ¥300, 65 år och äldre ¥200'),
                ('da', 'Voksne ¥1.000, skoleelever ¥300, fra 65 år ¥200'),
                ('no', 'Voksne ¥1 000, barneskole ¥300, fra 65 år ¥200'),
                ('fi', 'Aikuiset ¥1 000, alakoululaiset ¥300, vähintään 65-vuotiaat ¥200')]:
            with self.subTest(lang=lang, target=target):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('¥200', '¥250')))
                self.assertTrue(currency_issues(lang, source, target.replace('¥200', '')))
                self.assertTrue(currency_issues(lang, '¥65 or ¥200', '¥66 / ¥200'))
                errors, _ = text_checks(lang, source, target.replace('65', '66'), strict=True)
                self.assertTrue(any('numbers missing' in error for error in errors), errors)


    def test_finnish_consecutive_days_do_not_extend_a_fare_list(self):
        source = '¥24,500 adult, ¥12,250 child, 5 consecutive days'
        target = 'Aikuiset ¥24 500, lapset ¥12 250, 5 peräkkäistä päivää'
        self.assertEqual(currency_issues('fi', source, target), [])
        self.assertTrue(currency_issues('fi', source, target.replace('¥12 250', '¥12 300')))
        self.assertTrue(currency_issues('fi', source, target.replace('¥12 250', '')))
        self.assertEqual(currency_issues('fi', '¥5 per person, 5 days',
                                         '¥5 henkilöltä, 5 peräkkäistä päivää'), [])
        self.assertTrue(currency_issues('fi', '¥5 per person, 5 days',
                                        '¥6 henkilöltä, 5 peräkkäistä päivää'))
        self.assertTrue(currency_issues('fi', '¥5', '¥6 peräkkäistä päivää'))


    def test_french_data_allowance_is_not_another_dollar_price(self):
        source = 'Traveler Premium USD 50, 100 GB, 30 days'
        target = 'Traveler Premium USD 50, 100 Go, 30 jours'
        self.assertEqual(currency_issues('fr', source, target), [])
        self.assertTrue(currency_issues('fr', source, target.replace('USD 50', 'USD 100')))
        self.assertTrue(currency_issues('fr', source, target.replace('USD', 'EUR')))


    def test_hotel_and_phase_numbers_do_not_bind_to_the_next_fare(self):
        for lang, source, target in [
                ('de', "Terminal 27's room is USD 75", 'Terminal 27 USD 75'),
                ('it', 'MVR 10 to Phase 1 and MVR 15 to Phase 2',
                 'MVR 10 fino alla Phase 1 e di MVR 15 fino alla Phase 2'),
                ('es', 'MVR 85 to Hulhumalé Phase 1, MVR 100 to Phase 2',
                 'MVR 85 a la Fase 1 de Hulhumalé, MVR 100 a la Fase 2')]:
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('75', '27')
                                               .replace('15', '16').replace('100', '101')))


    def test_child_age_before_a_price_or_in_a_shared_list(self):
        source = 'USD 216 per adult, USD 135 per child under 12 and USD 37 under 2'
        for lang, target in [
                ('de', 'USD 216 pro Erwachsenem, USD 135 pro Kind unter 12 Jahren und USD 37 unter 2 Jahren'),
                ('fr', 'USD 216 par adulte, USD 135 par enfant de moins de 12 ans et USD 37 pour les moins de 2 ans'),
                ('es', 'USD 216 por adulto, USD 135 por niño menor de 12 años y USD 37 por menor de 2'),
                ('it', 'USD 216 per adulto, USD 135 per bambino sotto i 12 anni e USD 37 sotto i 2 anni'),
                ('nl', 'USD 216 per volwassene, USD 135 per kind onder de 12 en USD 37 onder de 2')]:
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('USD 37', 'USD 38')))
                self.assertTrue(currency_issues(lang, source, target.replace('USD 37', 'EUR 37')))
                self.assertTrue(currency_issues(lang, source, target.replace('USD 37', '')))
        source = 'Adults USD 25 and children over 2 and under 10 USD 15'
        for lang, target in [
                ('es', 'Adultos USD 25 y niños mayores de 2 años y menores de 10, USD 15'),
                ('it', 'Adulti USD 25 e bambini di età superiore a 2 anni e inferiore a 10 USD 15'),
                ('nl', 'Volwassenen USD 25 en kinderen ouder dan 2 en jonger dan 10 USD 15')]:
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('USD 15', 'USD 10')))
        self.assertTrue(currency_issues('de', 'Under USD 10', 'Unter 11 USD'))


    def test_child_context_does_not_hide_an_explicit_suffix_price(self):
        source = 'Tickets for children under 10 USD'
        self.assertEqual(currency_issues('nl', source, 'Tickets voor kinderen onder 10 USD'), [])
        self.assertTrue(currency_issues('nl', source, 'Tickets voor kinderen onder 11 USD'))
        self.assertTrue(currency_issues('nl', source, 'Tickets voor kinderen onder USD'))


    def test_local_date_year_before_a_comma_is_not_a_shared_price(self):
        source = 'From 1 January 2025, USD 6 per day, USD 12 for resorts.'
        target = 'Desde el 1 de enero de 2025, USD 6 al día, USD 12 en resorts.'
        self.assertEqual(currency_issues('es', source, target), [])
        self.assertTrue(currency_issues('es', source, target.replace('USD 6', 'USD 7')))


    def test_currency_pair_rates_retain_values_and_direction(self):
        for lang, source, target in [
                ('de', 'USD 1 = MVR 15.42; GBP to USD inverse rate 1.3305',
                 'USD 1 = MVR 15,42; Kehrwert des Kurses GBP zu USD 1,3305'),
                ('fr', 'USD-to-GBP inverse rate1.3305', 'Taux inverse USD vers GBP de 1,3305'),
                ('de', 'USD-to-GBP inverse rate1.3305', 'Kehrwert des USD-zu-GBP-Kurses von 1,3305'),
                ('it', 'USD-to-GBP inverse rate1.3305', 'Tasso inverso da USD a GBP di 1,3305'),
                ('es', 'USD-to-GBP conversion rate 0.7516, inverse rate 1.3305',
                 'Tipo de conversión de USD a GBP de 0,7516, tipo inverso de 1,3305'),
                ('it', 'USD-to-GBP conversion rate 0.7516, inverse rate 1.3305',
                 'Tasso di conversione da USD a GBP 0,7516, tasso inverso 1,3305')]:
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('1,3305', '1,3306')
                                               .replace('0,7516', '0,7517')))
        self.assertTrue(currency_issues('fr', 'USD-to-GBP inverse rate1.3305',
                                       'Taux inverse GBP vers USD de 1,3305'))
        errors, _ = text_checks('it', 'USD-to-GBP conversion rate 0.7516, inverse rate 1.3305',
                                'Da USD a GBP 0,7516, tasso inverso 1,3306', strict=True)
        self.assertTrue(any('numbers missing' in error for error in errors), errors)


    def test_scandinavian_compound_exchange_rate(self):
        source = 'USD-to-GBP inverse rate1.3305'
        target = 'Omvendt USD-til-GBP-kurs 1,3305'
        for lang in ('da', 'no'):
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('1,3305', '1,3306')))
                self.assertTrue(currency_issues(lang, source, 'Omvendt GBP-til-USD-kurs 1,3305'))


    def test_finnish_data_allowance_is_not_a_price(self):
        source = 'Traveler Premium USD 50, 100 GB, 30 days'
        target = 'Traveler Premium USD 50, 100 Gt, 30 päivää'
        self.assertEqual(currency_issues('fi', source, target), [])
        self.assertTrue(currency_issues('fi', source, target.replace('USD 50', 'USD 100')))
        self.assertTrue(currency_issues('fi', source, target.replace('USD', 'EUR')))


    def test_finnish_dotted_clock_range_needs_a_clock_label(self):
        source = '08:30 to 14:00, USD 40 per person'
        target = 'Klo 08.30–14.00, USD 40 henkilöltä'
        self.assertEqual(currency_issues('fi', source, target), [])
        self.assertTrue(currency_issues('fi', source, target.replace('USD 40', 'USD 41')))
        self.assertTrue(currency_issues('fi', 'USD 17.00 to 20.00', '17,00–21,00 USD'))
        self.assertEqual(currency_issues('fi', 'USD 17.00 to 20.00', '17,00–20,00 USD'), [])


    def test_finnish_compound_rates_keep_the_destination_value(self):
        for source, target, reversed_target in [
                ('USD-to-GBP inverse rate1.3305', 'USD–GBP-kurssin käänteislukua 1,3305',
                 'GBP–USD-kurssin käänteislukua 1,3305'),
                ('GBP to USD inverse rate 1.3305', 'GBP:n USD-kurssin käänteisluku 1,3305',
                 'USD:n GBP-kurssin käänteisluku 1,3305'),
                ('USD-to-GBP conversion rate 0.7516', 'USD–GBP-muuntokurssi 0,7516',
                 'GBP–USD-muuntokurssi 0,7516')]:
            with self.subTest(source=source):
                self.assertEqual(currency_issues('fi', source, target), [])
                self.assertTrue(currency_issues('fi', source, target.replace('1,3305', '1,3306')
                                               .replace('0,7516', '0,7517')))
                self.assertTrue(currency_issues('fi', source, reversed_target))


    def test_czech_pro_preposition_is_not_a_month_abbreviation(self):
        for source, target in [
                ('USD 6,070–9,250 for two', 'USD 6 070–9 250 pro dva'),
                ('USD 15 to 30 adult', 'USD 15 až 30 pro dospělého')]:
            with self.subTest(source=source):
                self.assertEqual(currency_issues('cs', source, target), [])
                self.assertTrue(currency_issues('cs', source, target.replace('9 250', '9 251')
                                               .replace('30 pro', '31 pro')))
        self.assertEqual(currency_issues('cs', 'USD 20, 30 December 2026',
                                         'USD 20, 30 pro. 2026'), [])
        self.assertEqual(currency_issues('cs', '30 December 2026, USD 20',
                                         '30 pro. 2026, USD 20'), [])


    def test_romanian_phase_identifiers_do_not_extend_price_lists(self):
        source = 'MVR 10 to Phase 1 and MVR 15 to Phase 2'
        target = 'MVR 10 până la Faza 1 și MVR 15 până la Faza 2'
        self.assertEqual(currency_issues('ro', source, target), [])
        self.assertTrue(currency_issues('ro', source, target.replace('MVR 15', 'MVR 16')))
        self.assertTrue(currency_issues('ro', source, target.replace('MVR 15', 'USD 15')))


    def test_native_durations_guest_counts_and_ages_are_not_prices(self):
        for lang, source, target in [
                ('ro', 'USD 3, 90 minutes', 'USD 3, 90 de minute'),
                ('hu', 'USD 3, 90 minutes', 'USD 3, 90 perc'),
                ('hu', 'USD 25 and takes 35 minutes', 'USD 25, és 35 percig tart'),
                ('hu', 'USD 140 return; 48 hours ahead', 'USD 140, és 48 órával előre'),
                ('hu', 'USD 429 per night for 2 guests', 'USD 429-től 2 vendégre'),
                ('hu', 'USD 25 and children over 2 and under 10 USD 15',
                 'USD 25, 2 évnél idősebb, de 10 év alatti gyermekeknek USD 15')]:
            with self.subTest(lang=lang, target=target):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('USD 3,', 'USD 4,')
                                               .replace('USD 25', 'USD 26').replace('USD 140', 'USD 141')
                                               .replace('USD 429', 'USD 430')))
        self.assertTrue(currency_issues('hu', 'USD 25 and USD 35', 'USD 25 és USD 36'))


    def test_hungarian_compound_exchange_rates_retain_direction(self):
        for source_pair, target_pair, reversed_pair in [
                ('USD-to-GBP', 'USD–GBP', 'GBP–USD'),
                ('GBP to USD', 'GBP–USD', 'USD–GBP')]:
            with self.subTest(pair=source_pair):
                source = source_pair + ' inverse rate 1.3305'
                target = target_pair + ' fordított árfolyam 1,3305'
                self.assertEqual(currency_issues('hu', source, target), [])
                self.assertTrue(currency_issues('hu', source, target.replace('1,3305', '1,3306')))
                self.assertTrue(currency_issues('hu', source, reversed_pair + ' fordított árfolyam 1,3305'))


class DateChecks(unittest.TestCase):
    def test_spanish_alternative_days_share_month_and_optional_year(self):
        for suffix in ('', ' de 2026'):
            source = '24 or 31 December' + (' 2026' if suffix else '')
            target = 'el 24 o el 31 de diciembre' + suffix
            self.assertEqual(date_issues('es', source, target), [])
            for changed in (target.replace('24', '25'), target.replace('31', '30'),
                            target.replace('diciembre', 'noviembre'),
                            'el 31 de diciembre' + suffix):
                with self.subTest(target=changed):
                    self.assertTrue(date_issues('es', source, changed))
            self.assertTrue(date_issues('es', source + ' and 24 December' +
                                        (' 2026' if suffix else ''), target))
        self.assertTrue(date_issues('es', '24 or 31 December 2026',
                                    'el 24 o el 31 de diciembre de 2027'))

    def test_spanish_paired_ranges_keep_all_endpoints_and_year_scope(self):
        for year in (None, 2027):
            source = '13–15 and 16–18 February' + ('' if year is None else ' 2027')
            suffix = '' if year is None else ' de 2027'
            target = 'del 13 al 15 y del 16 al 18 de febrero' + suffix
            self.assertEqual(date_tokens('es', target), [(year, 2, d) for d in (13, 15, 16, 18)])
            self.assertEqual(date_issues('es', source, target), [])
            for changed in (target.replace('13', '12'), target.replace('15', '14'),
                            target.replace('16', '17'), target.replace('18', '19'),
                            target.replace('febrero', 'marzo'),
                            'del 16 al 18 de febrero' + suffix):
                with self.subTest(target=changed):
                    self.assertTrue(date_issues('es', source, changed))
            self.assertTrue(date_issues('es', source + ' and 13 February' +
                                        ('' if year is None else ' 2027'), target))
        self.assertTrue(date_issues('es', '13–15 and 16–18 February 2027',
                                    'del 13 al 15 y del 16 al 18 de febrero de 2028'))
        source = '18–22 March 2027. Then 13–15 and 16–18 February.'
        target = 'Del 18 al 22 de marzo de 2027. Luego del 13 al 15 y del 16 al 18 de febrero.'
        self.assertEqual(date_issues('es', source, target), [])
        self.assertEqual(date_tokens('es', target)[-4:], [(None, 2, d) for d in (13, 15, 16, 18)])
        self.assertTrue(date_issues('es', '13–15 and 16–18 February 2027',
                                    'Del 13 al 15 de febrero. Luego del 16 al 18 de febrero de 2027.'))

    def test_spanish_alternative_months_share_only_their_own_year(self):
        source = 'October or November 2027'
        target = 'en octubre o noviembre de 2027'
        self.assertEqual(date_tokens('es', target), [(2027, 10, None), (2027, 11, None)])
        self.assertEqual(date_issues('es', source, target), [])
        for changed in (target.replace('octubre', 'septiembre'),
                        target.replace('noviembre', 'diciembre'), target.replace('2027', '2028'),
                        'en noviembre de 2027'):
            with self.subTest(target=changed):
                self.assertTrue(date_issues('es', source, changed))
        self.assertTrue(date_issues('es', source + ' and October 2027', target))
        self.assertTrue(date_issues('es', 'October 2026. November 2027.',
                                    'En octubre. En noviembre de 2027.'))

    def test_french_alternative_days_share_month_and_optional_year(self):
        for suffix in ('', ' 2026'):
            source = '24 or 31 December' + suffix
            target = 'le 24 ou le 31 décembre' + suffix
            self.assertEqual(date_issues('fr', source, target), [])
            for changed in (target.replace('24', '25'), target.replace('31', '30'),
                            target.replace('décembre', 'novembre'),
                            'le 31 décembre' + suffix):
                with self.subTest(target=changed):
                    self.assertTrue(date_issues('fr', source, changed))
            self.assertTrue(date_issues('fr', source + ' and 24 December' + suffix, target))
        self.assertTrue(date_issues('fr', '24 or 31 December 2026',
                                    'le 24 ou le 31 décembre 2027'))

    def test_french_paired_ranges_keep_all_endpoints_and_year_scope(self):
        for year in (None, 2027):
            suffix = '' if year is None else ' 2027'
            source = '13–15 and 16–18 February' + suffix
            target = 'du 13 au 15 et du 16 au 18 février' + suffix
            self.assertEqual(date_tokens('fr', target), [(year, 2, d) for d in (13, 15, 16, 18)])
            self.assertEqual(date_issues('fr', source, target), [])
            for changed in (target.replace('13', '12'), target.replace('15', '14'),
                            target.replace('16', '17'), target.replace('18', '19'),
                            target.replace('février', 'mars'),
                            'du 16 au 18 février' + suffix):
                with self.subTest(target=changed):
                    self.assertTrue(date_issues('fr', source, changed))
            self.assertTrue(date_issues('fr', source + ' and 13 February' + suffix, target))
        self.assertTrue(date_issues('fr', '13–15 and 16–18 February 2027',
                                    'du 13 au 15 et du 16 au 18 février 2028'))
        source = '18–22 March 2027. Then 13–15 and 16–18 February.'
        target = 'Du 18 au 22 mars 2027. Puis du 13 au 15 et du 16 au 18 février.'
        self.assertEqual(date_issues('fr', source, target), [])
        self.assertEqual(date_tokens('fr', target)[-4:], [(None, 2, d) for d in (13, 15, 16, 18)])
        self.assertTrue(date_issues('fr', '13–15 and 16–18 February 2027',
                                    'Du 13 au 15 février. Puis du 16 au 18 février 2027.'))

    def test_french_alternative_months_share_only_their_own_year(self):
        source = 'October or November 2027'
        target = 'en octobre ou novembre 2027'
        self.assertEqual(date_tokens('fr', target), [(2027, 10, None), (2027, 11, None)])
        self.assertEqual(date_issues('fr', source, target), [])
        for changed in (target.replace('octobre', 'septembre'),
                        target.replace('novembre', 'décembre'), target.replace('2027', '2028'),
                        'en novembre 2027'):
            with self.subTest(target=changed):
                self.assertTrue(date_issues('fr', source, changed))
        self.assertTrue(date_issues('fr', source + ' and October 2027', target))
        self.assertTrue(date_issues('fr', 'October 2026. November 2027.',
                                    'En octobre. En novembre 2027.'))

    def test_german_paired_ranges_share_only_their_written_month_and_year(self):
        source = '13–15 and 16–18 February 2027'
        target = 'vom 13. bis 15. und vom 16. bis 18. Februar 2027'
        self.assertEqual(date_tokens('de', target),
                         [(2027, 2, 13), (2027, 2, 15), (2027, 2, 16), (2027, 2, 18)])
        self.assertEqual(date_issues('de', source, target), [])
        for changed in (target.replace('13.', '12.'), target.replace('15.', '14.'),
                        target.replace('16.', '17.'), target.replace('18.', '19.'),
                        target.replace('Februar', 'März'), target.replace('2027', '2028'),
                        'vom 16. bis 18. Februar 2027'):
            with self.subTest(target=changed):
                self.assertTrue(date_issues('de', source, changed))
        self.assertTrue(date_issues('de', source + ' and 13 February 2027', target))
        source = 'Dates for 2027 are 18–22 March. Next, 13–15 and 16–18 February.'
        target = 'Termine für 2027 sind der 18. bis 22. März. Danach vom 13. bis 15. und vom 16. bis 18. Februar.'
        self.assertEqual(date_issues('de', source, target), [])
        self.assertEqual(date_tokens('de', target)[-4:],
                         [(None, 2, 13), (None, 2, 15), (None, 2, 16), (None, 2, 18)])
    def test_year_before_native_date_and_czech_day_clause(self):
        cases = [('de', '4 July in 2027', '(2027 der 4. Juli)'),
                 ('de', '15 September in 2024', '(2024 am 15. September)'),
                 ('da', '19 October to 1 November in 2026',
                  'i 2026 fra den 19. oktober til den 1. november'),
                 ('no', '19 October to 1 November in 2026',
                  'i 2026 fra 19. oktober til 1. november'),
                 ('cs', 'Since 2020. Day 3: (19 October to 1 November in 2026)',
                  'Od roku 2020. 3. den: (v roce 2026 od 19. října do 1. listopadu)')]
        for lang, source, target in cases:
            with self.subTest(lang=lang, target=target):
                self.assertEqual(date_issues(lang, source, target), [])
                self.assertTrue(date_issues(lang, source, target.replace('2026', '2027')
                                             if '2026' in target else target.replace('2024', '2025')
                                             if '2024' in target else target.replace('2027', '2028')))
                self.assertTrue(date_issues(lang, source, target.replace('19.', '18.')
                                             if '19.' in target else target.replace('4.', '5.')
                                             if '4.' in target else target.replace('15.', '16.')))

    def test_short_cross_year_season_requires_source_months_and_consecutive_years(self):
        source = 'November–February 2024/25 Charyn rate KZT 73,100.'
        targets = [('de', 'November–Februar 2024/25 Charyn-Tarif KZT 73.100.'),
                   ('fr', 'novembre–février 2024/25 tarif KZT 73 100.'),
                   ('es', 'noviembre a febrero de 2024/25 tarifa KZT 73.100.'),
                   ('it', 'novembre–febbraio 2024/25 tariffa KZT 73.100.'),
                   ('nl', 'november tot en met februari 2024/25 tarief KZT 73.100.'),
                   ('pl', 'listopad–luty 2024/25 cena KZT 73 100.'),
                   ('pt', 'novembro–fevereiro de 2024/25 tarifa KZT 73 100.'),
                   ('sv', 'november–februari 2024/25 pris KZT 73 100.'),
                   ('da', 'november–februar 2024/25 pris KZT 73.100.'),
                   ('no', 'november til februar 2024/25 pris KZT 73 100.'),
                   ('fi', 'marras–helmikuun 2024/25 hinta KZT 73 100.'),
                   ('cs', 'listopad až únor 2024/25 cena KZT 73 100.')]
        for lang, target in targets:
            with self.subTest(lang=lang):
                self.assertEqual(text_checks(lang, source, target, strict=True)[0], [])
                for wrong in (target.replace('2024/25', '2024/26'),
                              target.replace('2024/25', '2025/26'),
                              target.replace('73 100', '73 101').replace('73.100', '73.101')):
                    self.assertTrue(text_checks(lang, source, wrong, strict=True)[0])
        for wrong in ('November–März 2024/25', 'Dezember–Februar 2024/25',
                      'November–Februar 2024/26', 'November–Februar 2025/26'):
            self.assertTrue(date_issues('de', source, wrong), wrong)
        self.assertTrue(text_checks('de', 'Code 2024/25.', 'Code 2024.', strict=True)[0])

    def test_romanian_in_retains_trailing_season_year(self):
        source = '26 June to 13 September in 2026'
        target = 'de la 26 iunie la 13 septembrie în 2026'
        self.assertEqual(date_issues('ro', source, target), [])
        for wrong in (target.replace('2026', '2027'), target.replace('26', '27', 1),
                      target.replace('13', '14'), target.replace('septembrie', 'octombrie'),
                      target.replace(' în 2026', '')):
            with self.subTest(target=wrong):
                self.assertTrue(date_issues('ro', source, wrong))

    def test_romanian_leading_year_stays_in_its_own_clause(self):
        target = 'în 2023 a deschis la 18 noiembrie, în timp ce ploaia a încheiat sezonul 2022 la 14 martie.'
        self.assertEqual(date_tokens('ro', target), [(2023, 11, 18), (None, 3, 14)])
        self.assertEqual(date_issues('ro', 'opened on 18 November in 2023', target), [])
        for wrong in (target.replace('2023', '2024'), target.replace('18', '19'),
                      target.replace('noiembrie', 'decembrie'),
                      'În 2023 s-a renovat. Deschiderea a fost la 18 noiembrie.'):
            with self.subTest(target=wrong):
                self.assertTrue(date_issues('ro', '18 November 2023', wrong))
        self.assertTrue(date_issues('ro', '14 March 2023', target))

    def test_hungarian_approximate_month_list_shares_explicit_year(self):
        source = 'Expected in early March and mid-May 2027.'
        target = '2027 márciusának elejére, illetve májusának közepére várják.'
        self.assertEqual(date_tokens('hu', target), [(2027, 3, None), (2027, 5, None)])
        self.assertEqual(date_issues('hu', source, target), [])
        for wrong in (target.replace('2027', '2028'), target.replace('májusának', 'júniusának'),
                      target.replace(', illetve májusának közepére', '')):
            with self.subTest(target=wrong):
                self.assertTrue(date_issues('hu', source, wrong))
        self.assertTrue(date_issues('hu', 'May 2027', '2027 márciusának elejére. Május közepére.'))

    def test_hungarian_year_intro_covers_repeated_season_dates(self):
        source = 'At weekends from 5 June and daily from 26 June to 13 September in 2026.'
        target = '2026-ban június 5-től hétvégente, június 26-tól szeptember 13-ig naponta.'
        self.assertEqual(date_issues('hu', source, target), [])
        for wrong in (target.replace('2026', '2027'), target.replace('26-tól', '27-től'),
                      target.replace('13-ig', '14-ig'), target.replace('szeptember', 'október')):
            with self.subTest(target=wrong):
                self.assertTrue(date_issues('hu', source, wrong))
        for wrong in ('2026-ban felújították. Június 26-tól szeptember 13-ig jár.',
                      '2026-ban június 5-től jár, míg június 26-tól szeptember 13-ig másik járat indul.'):
            self.assertTrue(date_issues('hu', '26 June to 13 September in 2026', wrong))

    def test_grammatical_month_forms(self):
        for lang, target in [('cs', 'Do 2. března 2027.'),
                             ('hu', '2027. március 2-án.'),
                             ('fi', '2. maaliskuuta 2027.')]:
            with self.subTest(lang=lang):
                self.assertEqual(date_issues(lang, 'By 2 March 2027.', target), [])

    def test_shared_month_date_ranges(self):
        for lang, target in [('cs', '2.–5. března 2027'),
                             ('hu', '2027. március 2–5.'),
                             ('fi', '2.–5. maaliskuuta 2027')]:
            with self.subTest(lang=lang):
                self.assertEqual(date_issues(lang, '2–5 March 2027', target), [])

    def test_dotted_numeric_shared_month_ranges(self):
        for lang in ('fi', 'cs', 'de', 'da', 'no', 'pl'):
            for target in ('4.–10.2.', '4.–10. 2.', '4. – 10.\u00a02.'):
                with self.subTest(lang=lang, target=target):
                    self.assertEqual(date_tokens(lang, target),
                                     [(None, 2, 4), (None, 2, 10)])
                    self.assertEqual(date_issues(lang, '4–10 February', target), [])

    def test_czech_title_preserves_numeric_date_range(self):
        source = 'Best time to visit Vietnam: regions, storms and Tet 2027 (4–10 Feb)'
        target = 'Kdy jet do Vietnamu: regiony, bouře a Tet 2027 (4.–10. 2.)'
        self.assertEqual(date_issues('cs', source, target), [])
        errors, _ = text_checks('cs', source, target, published=True, strict=True)
        self.assertEqual(errors, [])

    def test_dotted_numeric_range_rejects_changed_day_or_month(self):
        for target in ('5.–10. 2.', '4.–11. 2.', '4.–10. 3.'):
            with self.subTest(target=target):
                self.assertTrue(date_issues('cs', '4–10 February', target))
        self.assertEqual(date_tokens('cs', '30.–31. 2.'), [])

    def test_dotted_numeric_dates_do_not_turn_measurements_into_dates(self):
        for lang in ('fi', 'cs', 'de', 'da', 'no', 'pl'):
            for text in ('4–10.2 km', '4–10,2 m', 'USD 4–10.2', 'EUR 10. 2.',
                         '10:02–14:02', '4–10/2'):
                with self.subTest(lang=lang, text=text):
                    self.assertEqual(date_tokens(lang, text), [])
    def test_spanish_hasta_with_weekdays_shares_month_and_year(self):
        source = 'from Thursday 4 to Wednesday 10 February 2027'
        target = 'desde el jueves 4 hasta el miércoles 10 de febrero de 2027'
        self.assertEqual(date_tokens('es', target), [(2027, 2, 4), (2027, 2, 10)])
        self.assertEqual(date_issues('es', source, target), [])
        for wrong in (target.replace('jueves 4', 'jueves 5'),
                      target.replace('miércoles 10', 'miércoles 11'),
                      target.replace('febrero', 'marzo'),
                      target.replace('2027', '2028')):
            self.assertTrue(date_issues('es', source, wrong), wrong)

    def test_dutch_tot_en_met_with_weekdays_shares_month_and_year(self):
        source = 'from Thursday 4 to Wednesday 10 February 2027'
        target = 'van donderdag 4 tot en met woensdag 10 februari 2027'
        self.assertEqual(date_tokens('nl', target), [(2027, 2, 4), (2027, 2, 10)])
        self.assertEqual(date_issues('nl', source, target), [])
        for wrong in (target.replace('donderdag 4', 'donderdag 5'),
                      target.replace('woensdag 10', 'woensdag 11'),
                      target.replace('februari', 'maart'),
                      target.replace('2027', '2028')):
            self.assertTrue(date_issues('nl', source, wrong), wrong)

    def test_polish_inflected_weekdays_share_month_and_year(self):
        source = 'from Thursday 4 to Wednesday 10 February 2027'
        target = 'od czwartku 4 do środy 10 lutego 2027 r.'
        self.assertEqual(date_tokens('pl', target), [(2027, 2, 4), (2027, 2, 10)])
        self.assertEqual(date_issues('pl', source, target), [])
        for wrong in (target.replace('czwartku 4', 'czwartku 5'),
                      target.replace('środy 10', 'środy 11'),
                      target.replace('lutego', 'marca'),
                      target.replace('2027', '2028')):
            self.assertTrue(date_issues('pl', source, wrong), wrong)

    def test_portuguese_hyphenated_weekdays_share_month_and_year(self):
        source = 'from Thursday 4 to Wednesday 10 February 2027'
        target = 'de quinta-feira, 4, a quarta-feira, 10 de fevereiro de 2027'
        self.assertEqual(date_tokens('pt', target), [(2027, 2, 4), (2027, 2, 10)])
        self.assertEqual(date_issues('pt', source, target), [])
        for wrong in (target.replace('quinta-feira, 4', 'quinta-feira, 5'),
                      target.replace('quarta-feira, 10', 'quarta-feira, 11'),
                      target.replace('fevereiro', 'março'),
                      target.replace('2027', '2028')):
            self.assertTrue(date_issues('pt', source, wrong), wrong)

    def test_swedish_weekdays_share_month_and_year(self):
        source = 'from Thursday 4 to Wednesday 10 February 2027'
        target = 'från torsdag 4 till onsdag 10 februari 2027'
        self.assertEqual(date_tokens('sv', target), [(2027, 2, 4), (2027, 2, 10)])
        self.assertEqual(date_issues('sv', source, target), [])
        for wrong in (target.replace('torsdag 4', 'torsdag 5'),
                      target.replace('onsdag 10', 'onsdag 11'),
                      target.replace('februari', 'mars'),
                      target.replace('2027', '2028')):
            self.assertTrue(date_issues('sv', source, wrong), wrong)

    def test_danish_weekday_den_shares_month_and_year(self):
        source = 'from Thursday 4 to Wednesday 10 February 2027'
        target = 'fra torsdag den 4. til onsdag den 10. februar 2027'
        self.assertEqual(date_tokens('da', target), [(2027, 2, 4), (2027, 2, 10)])
        self.assertEqual(date_issues('da', source, target), [])
        for wrong in (target.replace('den 4.', 'den 5.'),
                      target.replace('den 10.', 'den 11.'),
                      target.replace('februar', 'marts'),
                      target.replace('2027', '2028')):
            self.assertTrue(date_issues('da', source, wrong), wrong)

    def test_month_and_day_are_attached_to_each_other(self):
        self.assertTrue(date_issues('cs', '2 March and 5 April', '5. března a 2. dubna'))
        self.assertTrue(date_issues('fi', '2 March 2027', '2. huhtikuuta 2027'))

    def test_numeric_full_date_and_wrong_year(self):
        self.assertEqual(date_issues('de', '16 October 2026', '16.10.2026'), [])
        self.assertTrue(date_issues('hu', '16 October 2026', '2027. október 16.'))

    def test_named_day_before_in_year_does_not_invent_a_second_date(self):
        source = 'Until 13 September in 2026. September offers fewer crowds.'
        self.assertEqual(date_tokens('en', source), [(2026, 9, 13)])
        self.assertEqual(date_issues('de', source, 'Bis 13. September 2026.'), [])
        self.assertTrue(date_issues('de', source, 'Bis 14. September 2026.'))
        self.assertTrue(date_issues('de', source, 'Bis 13. September 2027.'))

    def test_named_cross_year_range_is_not_an_iso_month(self):
        source = '26 December 2026-12 January 2027'
        self.assertEqual(date_tokens('en', source), [(2026, 12, 26), (2027, 1, 12)])
        self.assertEqual(date_issues('de', source, '26. Dezember 2026 bis 12. Januar 2027'), [])
        self.assertTrue(date_issues('de', source, '26. Dezember 2026 bis 13. Januar 2027'))
        self.assertTrue(date_issues('de', source, '26. Dezember 2026 bis 12. Januar 2028'))
        self.assertEqual(date_tokens('en', '2026-12'), [(2026, 12, None)])
        self.assertTrue(date_issues('de', '2026-12', 'November 2026'))

    def test_french_alternatives_and_repeated_range_articles(self):
        for source, target, corrupt in [
                ('9 or 10 March 2027', 'le 9 ou le 10 mars 2027', 'le 8 ou le 10 mars 2027'),
                ('1–4 and 6–8 May', 'du 1er au 4 et du 6 au 8 mai', 'du 1er au 3 et du 6 au 8 mai')]:
            with self.subTest(target=target):
                self.assertEqual(date_issues('fr', source, target), [])
                self.assertTrue(date_issues('fr', source, corrupt))
        self.assertTrue(date_issues('fr', '1–4 and 6–8 May', 'du 1er au 4 et du 6 au 8 juin'))
        self.assertEqual(date_issues('it', '9 or 10 March 2027', '9 o 10 marzo 2027'), [])
        self.assertTrue(date_issues('it', '9 or 10 March 2027', '8 o 10 marzo 2027'))

    def test_repeated_from_articles_preserve_all_may_endpoints(self):
        source = '1–4 and 6–8 May'
        for lang, target, month, wrong_month in [
                ('es', 'del 1 al 4 y del 6 al 8 de mayo', 'mayo', 'junio'),
                ('it', 'dal 1° al 4 e dal 6 all’8 maggio', 'maggio', 'giugno'),
                ('pl', 'od 1 do 4 i od 6 do 8 maja', 'maja', 'czerwca')]:
            with self.subTest(lang=lang):
                self.assertEqual(date_issues(lang, source, target), [])
                self.assertTrue(date_issues(lang, source, target.replace('1', '2', 1)))
                self.assertTrue(date_issues(lang, source, target.replace('4', '3', 1)))
                self.assertTrue(date_issues(lang, source, target.replace(month, wrong_month)))
                self.assertEqual(date_issues(lang, source + ' 2027', target + ' 2027'), [])
                self.assertTrue(date_issues(lang, source + ' 2027', target + ' 2028'))

    def test_italian_leading_years_stay_in_their_mentre_clause(self):
        source = 'Opened on 18 November in 2023; season ended on 14 March in 2022'
        target = 'nel 2023 ha aperto il 18 novembre, mentre nel 2022 la stagione è finita il 14 marzo'
        self.assertEqual(date_tokens('it', target), [(2023, 11, 18), (2022, 3, 14)])
        self.assertEqual(date_issues('it', source, target), [])
        self.assertTrue(date_issues('it', source, target.replace('2023', '2024')))
        swapped = target.replace('2023', 'YEAR').replace('2022', '2023').replace('YEAR', '2022')
        self.assertTrue(date_issues('it', source, swapped))

    def test_finnish_leading_years_stay_in_their_kun_taas_clause(self):
        source = 'Opened on 18 November in 2023; season ended on 14 March in 2022'
        target = 'vuonna 2023 se avasi 18. marraskuuta, kun taas vuoden 2022 kausi päättyi 14. maaliskuuta'
        self.assertEqual(date_tokens('fi', target), [(2023, 11, 18), (2022, 3, 14)])
        self.assertEqual(date_issues('fi', source, target), [])
        self.assertTrue(date_issues('fi', source, target.replace('2023', '2024')))
        self.assertTrue(date_issues('fi', source, target.replace('18.', '19.')))
        swapped = target.replace('2023', 'YEAR').replace('2022', '2023').replace('YEAR', '2022')
        self.assertTrue(date_issues('fi', source, swapped))

    def test_finnish_clipped_month_list_keeps_both_months_and_year(self):
        source = 'November and December 2026'
        for target in ('marras- ja joulukuun 2026', 'marraskuun ja joulukuun 2026'):
            with self.subTest(target=target):
                self.assertEqual(date_tokens('fi', target), [(2026, 11, None), (2026, 12, None)])
                self.assertEqual(date_issues('fi', source, target), [])
                wrong_first = target.replace('marras-', 'loka-').replace('marraskuun', 'lokakuun')
                self.assertTrue(date_issues('fi', source, wrong_first))
                self.assertTrue(date_issues('fi', source, target.replace('joulukuun', 'tammikuun')))
                self.assertTrue(date_issues('fi', source, target.replace('2026', '2027')))

    def test_finnish_genitive_midmonth_keeps_month_and_year(self):
        source = 'mid-May 2027'
        target = 'toukokuun puoliväliin 2027'
        self.assertEqual(date_tokens('fi', target), [(2027, 5, None)])
        self.assertEqual(date_issues('fi', source, target), [])
        self.assertTrue(date_issues('fi', source, target.replace('toukokuun', 'kesäkuun')))
        self.assertTrue(date_issues('fi', source, target.replace('2027', '2028')))

    def test_spanish_alternative_days_and_prose_colon(self):
        self.assertEqual(date_issues('es', '9 or 10 March 2027', '9 o 10 de marzo de 2027'), [])
        self.assertTrue(date_issues('es', '9 or 10 March 2027', '8 o 10 de marzo de 2027'))
        source = '26 June to 13 September'
        target = 'del 26 de junio al 13 de septiembre: salía por la mañana'
        self.assertEqual(date_issues('es', source, target), [])
        self.assertTrue(date_issues('es', source, target.replace('septiembre', 'octubre')))
        self.assertEqual(date_tokens('es', '13 de septiembre:00'), [])

    def test_common_native_or_connectors_retain_both_alternative_dates(self):
        source = '9 or 10 March 2027'
        # Synthetic grammar controls, not a review of unfinished target overlays.
        targets = [('de', '9. oder 10. März 2027'), ('fr', '9 ou le 10 mars 2027'),
                   ('es', '9 o 10 de marzo de 2027'), ('it', '9 o 10 marzo 2027'),
                   ('nl', '9 of 10 maart 2027'), ('pl', '9 lub 10 marca 2027'),
                   ('pt', '9 ou 10 de março de 2027'), ('sv', '9 eller 10 mars 2027'),
                   ('da', '9. eller 10. marts 2027'), ('no', '9. eller 10. mars 2027'),
                   ('fi', '9. tai 10. maaliskuuta 2027'), ('cs', '9. nebo 10. března 2027'),
                   ('hu', '2027. március 9. vagy 10.'), ('ro', '9 sau 10 martie 2027')]
        for lang, target in targets:
            with self.subTest(lang=lang):
                self.assertEqual(date_issues(lang, source, target), [])
                self.assertTrue(date_issues(lang, source, target.replace('9', '8', 1)))
                self.assertTrue(date_issues(lang, source, target.replace('10', '11', 1)))
                self.assertTrue(date_issues(lang, source, target.replace('2027', '2028')))

    def test_season_years_can_introduce_or_follow_native_date_ranges(self):
        source = '26 June to 13 September in 2026'
        for lang, target in [('de', '2026 täglich vom 26. Juni bis 13. September'),
                             ('de', 'Der Sommerzug fuhr 2026 vom 26. Juni bis 13. September täglich.'),
                             ('de', '2026 ab dem 5. Juni an Wochenenden und vom 26. Juni bis 13. September täglich'),
                             ('fr', 'du 26 juin au 13 septembre en 2026')]:
            with self.subTest(lang=lang):
                self.assertEqual(date_issues(lang, source, target), [])
                self.assertTrue(date_issues(lang, source, target.replace('2026', '2027')))
        self.assertEqual(date_issues('de', '13 September in 2026', '2026 täglich bis zum 13. September'), [])
        self.assertEqual(date_issues('de', '13 September in 2026', '2026 fuhr der Sommerzug bis 13. September'), [])
        self.assertTrue(date_issues('de', '13 September in 2026',
                                    'Für 2026 ist es geplant. September 13 ist der nächste Termin.'))
        self.assertEqual(date_tokens('de', '2023 öffnete es am 18. November, während die Saison 2022 am 14. März endete.'),
                         [(2023, 11, 18), (None, 3, 14)])

    def test_portuguese_em_retains_the_written_calendar_year(self):
        source = '26 June to 13 September in 2026'
        target = 'de 26 de junho a 13 de setembro em 2026'
        self.assertEqual(date_issues('pt', source, target), [])
        for wrong in (target.replace('2026', '2027'), target.replace('26', '27', 1),
                      target.replace('13', '14', 1), target.replace('setembro', 'outubro')):
            with self.subTest(target=wrong):
                self.assertTrue(date_issues('pt', source, wrong))

    def test_native_articles_in_day_lists(self):
        for lang, target in [('it', 'Sfilate il 17 e il 24 luglio'),
                             ('es', 'Desfiles el 17 y el 24 de julio')]:
            with self.subTest(lang=lang):
                self.assertEqual(date_issues(lang, 'Processions 17 and 24 July', target), [])

    def test_adjacent_durations_and_times_are_not_extra_dates(self):
        self.assertEqual(date_issues('de', '16 October and 3 hours, from 08:00 to 09:00',
                                    '16. Oktober und 3 Stunden, von 08:00 bis 09:00'), [])

    def test_hungarian_leading_years_stay_with_their_own_ranges(self):
        self.assertEqual(date_tokens('hu', '2026. február 17–20., 2027. február 6–8.'),
                         [(2026, 2, 17), (2026, 2, 20), (2027, 2, 6), (2027, 2, 8)])
        self.assertTrue(date_issues('hu', '17–20 February 2026 and 6–8 February 2027',
                                    '2027. február 17–20., 2026. február 6–8.'))

    def test_hungarian_visitor_count_cannot_become_a_year(self):
        self.assertEqual(date_tokens('hu', '2026 januárjától április 15-ig 2703 túrázó'),
                         [(2026, 1, None), (2026, 4, 15)])

    def test_adjacent_month_ranges_keep_their_separate_years(self):
        self.assertEqual(date_tokens('en', 'November–December 2026 and January–May 2027'),
                         [(2026, 11, None), (2026, 12, None),
                          (2027, 1, None), (2027, 5, None)])

    def test_year_fallback_stops_at_a_sentence_boundary(self):
        self.assertTrue(date_issues('de', 'The renovation is planned for 2027. Visit us on 2 March 2027.',
                                    'Die Renovierung ist für 2027 geplant. Besuchen Sie uns am 2. März.'))

    def test_finnish_abbreviated_month_ranges(self):
        self.assertEqual(date_issues('fi', '13 November to 8 December 2026',
                                    '13. marrask.–8. jouluk. 2026'), [])

    def test_finnish_reduced_compound_months_keep_both_months_and_shared_year(self):
        source = 'Fares for November and December 2026 dates.'
        target = 'Hinnat marras- ja joulukuun 2026 matkapäiville.'
        self.assertEqual(date_tokens('fi', target), [(2026, 11, None), (2026, 12, None)])
        self.assertEqual(date_issues('fi', source, target), [])
        self.assertEqual(text_checks('fi', source, target, strict=True), ([], []))
        for changed in (target.replace('marras-', 'loka-'),
                        target.replace('joulukuun', 'tammikuun'),
                        target.replace('2026', '2027'),
                        'Hinnat joulukuun 2026 matkapäiville.',
                        'Hinnat marraskuun 2026 matkapäiville.',
                        target.replace('marras-', 'marrasvaraus-')):
            with self.subTest(target=changed):
                self.assertTrue(date_issues('fi', source, changed))
        self.assertTrue(date_issues('fi', source + ' Another November 2026 quote.', target))
        self.assertTrue(date_issues('fi', source + ' Another December 2026 quote.', target))

    def test_finnish_reduced_month_year_cannot_leak_across_sentences_or_pairs(self):
        source = 'November and December 2026; January and February 2027.'
        target = 'Marras- ja joulukuun 2026 sekä tammi- ja helmikuun 2027.'
        self.assertEqual(date_tokens('fi', target),
                         [(2026, 11, None), (2026, 12, None),
                          (2027, 1, None), (2027, 2, None)])
        self.assertEqual(date_issues('fi', source, target), [])
        self.assertTrue(date_issues('fi', source, target.replace('2026', '2027')))
        self.assertTrue(date_issues('fi', source, target.replace('2027', '2026')))
        for changed in ('Marras- ja joulukuun. Vuonna 2026 matkustetaan.',
                        'Marras-. Ja joulukuun 2026 matkapäiville.',
                        'Marras- ja. Joulukuun 2026 matkapäiville.',
                        'Marras- ja joulukuun; vuonna 2026 matkustetaan.'):
            with self.subTest(target=changed):
                self.assertTrue(date_issues('fi', 'November and December 2026', changed))
        # A month/year source cannot be satisfied by borrowing an adjacent
        # full day's year or by a same-looking non-month compound.
        self.assertTrue(date_issues('fi', 'November and December 2026',
                                    'Marras- ja 1. joulukuuta 2026.'))

    def test_finnish_day_cases_and_adjacent_dates_keep_their_precision(self):
        self.assertEqual(date_tokens('fi', '13. lokakuuta 2026 tammikuun 11. päivän'),
                         [(2026, 10, 13), (None, 1, 11)])
        self.assertEqual(date_tokens('fi', 'toukokuun 15. päivästä syyskuun 20. päivään'),
                         [(None, 5, 15), (None, 9, 20)])

    def test_explicit_year_intro_still_applies_to_a_date_range(self):
        self.assertEqual(date_issues('de', '1 May to 2 June 2027',
                                    'Für 2027 sind Besuche vom 1. Mai bis 2. Juni geplant'), [])


    def test_year_first_dotted_range_retains_both_endpoints(self):
        self.assertEqual(date_tokens('en', '2026.4.15 to 11.30'),
                         [(2026, 4, 15), (2026, 11, 30)])
        self.assertEqual(date_tokens('fr', '15/04/2026 au 30/11'),
                         [(2026, 4, 15), (2026, 11, 30)])
        self.assertEqual(date_tokens('en', '2026.11.15 to 1.30'),
                         [(2026, 11, 15), (2027, 1, 30)])


    def test_modal_may_after_a_year_is_not_a_month(self):
        self.assertEqual(date_tokens('en', 'Ramadan in 2027 may start on 7 February'),
                         [(None, 2, 7)])
        self.assertEqual(date_tokens('en', 'In 2027 May starts on Saturday'), [(2027, 5, None)])
        self.assertEqual(date_tokens('en', 'may 2027'), [(2027, 5, None)])
        self.assertTrue(date_issues('de', 'May 2027', 'Februar 2027'))
        self.assertTrue(date_issues('de', 'Ramadan in 2027 may start on 7 February',
                                    'Der Ramadan 2027 beginnt möglicherweise am 8. Februar'))


    def test_year_before_a_month_allows_a_comma_or_table_colon(self):
        for lang, source, target in [
                ('fr', 'In 2026 February was busier.', 'En 2026, février a été plus fréquenté.'),
                ('es', 'In 2026 February was busier.', 'En 2026, febrero tuvo más visitantes.'),
                ('fr', '2026 January 225, February 248', '2026 : janvier 225, février 248'),
                ('es', '2026 January 225, February 248', '2026: enero 225, febrero 248')]:
            with self.subTest(lang=lang):
                self.assertEqual(date_issues(lang, source, target), [])
                self.assertTrue(date_issues(lang, source, target.replace('2026', '2025')))
        self.assertTrue(date_issues('fr', '2026 January 225', '2026 : février 225'))


    def test_dutch_year_before_a_copula_retains_its_month(self):
        source = 'In 2026 February was busier still.'
        target = 'In 2026 was februari nog drukker.'
        self.assertEqual(date_tokens('nl', target), [(2026, 2, None)])
        self.assertEqual(date_issues('nl', source, target), [])
        self.assertTrue(date_issues('nl', source, target.replace('2026', '2027')))
        self.assertTrue(date_issues('nl', source, target.replace('februari', 'maart')))


    def test_native_year_month_copulas_and_articles(self):
        source = 'In 2026 February was busier.'
        for lang, target, month in [('cs', 'V roce 2026 byl únor ještě rušnější.', 'únor'),
                                     ('hu', '2026-ban a február még forgalmasabb volt.', 'február')]:
            with self.subTest(lang=lang):
                self.assertEqual(date_tokens(lang, target), [(2026, 2, None)])
                self.assertEqual(date_issues(lang, source, target), [])
                self.assertTrue(date_issues(lang, source, target.replace('2026', '2027')))
                self.assertTrue(date_issues(lang, source, target.replace(month, 'March')))


    def test_hungarian_suffixed_date_range_shares_its_leading_year(self):
        source = '1 May to 1 December 2026'
        target = '2026. május 1-jétől december 1-jéig'
        self.assertEqual(date_tokens('hu', target), [(2026, 5, 1), (2026, 12, 1)])
        self.assertEqual(date_issues('hu', source, target), [])
        self.assertTrue(date_issues('hu', source, target.replace('2026', '2027')))
        self.assertTrue(date_issues('hu', source, target.replace('december', 'november')))
        self.assertTrue(date_issues('hu', source, target.replace('december 1', 'december 2')))


    def test_hungarian_suffixed_year_introduces_a_date_group(self):
        source = 'Expected on 14 August and 3 September 2027.'
        target = '2027-ben várhatóan augusztus 14. és szeptember 3. körül lesznek.'
        self.assertEqual(date_tokens('hu', target), [(2027, 8, 14), (2027, 9, 3)])
        self.assertEqual(date_issues('hu', source, target), [])
        self.assertTrue(date_issues('hu', source, target.replace('2027', '2028')))
        self.assertTrue(date_issues('hu', source, target.replace('szeptember 3', 'szeptember 4')))
        self.assertTrue(date_issues('hu', '3 September 2027',
                                    '2027-ben változás lesz. Szeptember 3. körül kezdődik.'))


    def test_hungarian_month_first_date_does_not_take_another_calendar_ordinal(self):
        source = "1 Rabi' al-Awwal on 3 August; 3 August 2027"
        target = 'rabí al-avval 1. augusztus 3-án; 2027. augusztus 3.'
        self.assertEqual(date_tokens('hu', target), [(None, 8, 3), (2027, 8, 3)])
        self.assertEqual(date_issues('hu', source, target), [])
        self.assertTrue(date_issues('hu', source, target.replace('augusztus 3-án', 'augusztus 4-én')))


    def test_hungarian_parenthetical_range_keeps_its_leading_year(self):
        source = '31 March (or 30 March) to 3 April 2025'
        target = '2025. március 31-től (vagy március 30-tól) április 3-ig'
        self.assertEqual(date_tokens('hu', target), [(2025, 3, 31), (2025, 3, 30), (2025, 4, 3)])
        self.assertEqual(date_issues('hu', source, target), [])
        self.assertTrue(date_issues('hu', source, target.replace('2025', '2026')))
        self.assertTrue(date_issues('hu', source, target.replace('április', 'május')))
        self.assertTrue(date_issues('hu', source, target.replace('április 3', 'április 4')))


    def test_hungarian_from_suffix_also_introduces_a_shared_month_endpoint(self):
        for source, target in [('13 to 15 August 2026', '2026-ban augusztus 13-tól 15-ig'),
                               ('4 to 11 September 2026', '2026. szeptember 4-től 11-ig')]:
            with self.subTest(target=target):
                self.assertEqual(date_issues('hu', source, target), [])
                self.assertTrue(date_issues('hu', source, target.replace('2026', '2027')))
                self.assertTrue(date_issues('hu', source, target.replace('15-ig', '14-ig')
                                           .replace('11-ig', '10-ig')))


class NegationChecks(unittest.TestCase):
    def test_native_negatives_present(self):
        for lang, target in [('de', 'Kein Visum erforderlich.'),
                             ('fr', 'Aucun visa nécessaire.'),
                             ('cs', 'Vízum není nutné.'),
                             ('hu', 'Nem kell vízum.'),
                             ('fi', 'Viisumia ei tarvita.')]:
            with self.subTest(lang=lang):
                self.assertEqual(negation_issues(lang, 'No visa is required.', target), [])

    def test_missing_negative_and_source_without_negative(self):
        self.assertTrue(negation_issues('de', 'No visa is required.', 'Ein Visum ist erforderlich.'))
        self.assertEqual(negation_issues('de', 'Visa is required.', 'Ein Visum ist erforderlich.'), [])


class SiteCopyChecks(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.site = Path(self.directory.name)
        self.write('entry-table', {
            'modifiedAt': '2026-10-31',
            'langs': {
                'en': {'heading': 'Stay 90 days', 'kindText': {'free': 'No visa for 30 days'},
                       'nested': [{'message': 'USD 20', 'url': 'https://en.test/2027'}],
                       'url': 'https://en.test/2027', 'address': '20 English Road',
                       'count': '200', 'parameter': '{countries}'},
                'no': {'heading': 'Bli i 90 dager', 'kindText': {'free': 'Ikke visum i 30 dager'},
                       'nested': [{'message': 'USD 20', 'url': 'https://no.test/2028'}],
                       'url': 'https://no.test/2028', 'address': '20 English Road',
                       'count': '999', 'parameter': '{countries}'},
            },
            'rows': [{'country': 'japan', 'guide': 'entry-japan', 'kind': 'free',
                      'visa': {'en': '90 days', 'no': '90 dager'},
                      'before': {'en': 'Pay USD 20', 'no': 'Betal USD 20'},
                      'passport': {'en': 'Valid 6 months', 'no': 'Gyldig i 6 måneder'},
                      'source': {'en': 'https://en.test/30', 'no': 'https://no.test/40'}}],
        })
        self.write('calendar', {
            'year': 2027, 'checkedOn': '2026-10-31',
            'langs': {'en': {'statusText': {'confirmed': 'Dates for 2027'}},
                      'no': {'statusText': {'confirmed': 'Datoer for 2027'}}},
            'rows': [{'id': 'festival', 'start': '2027-03-02', 'end': '2027-03-05',
                      'name': {'en': 'Festival on 2 March', 'no': 'Festival 2. mars'},
                      'source': {'url': 'https://en.test/2027',
                                 'label': {'en': 'Source 2027', 'no': 'Kilde 2028'}}}],
        })
        self.write('compare', {
            'note': 'Internal note 2027',
            'tripCosts': {'langs': {'en': {'note': 'Spend USD 20', 'nested': {'days': '{n} days'}},
                                    'no': {'note': 'Bruk USD 20', 'nested': {'days': '{n} dager'}}}},
            'itineraryFilter': {'en': {'label': 'Stay 7 days'}, 'no': {'label': 'Bli 7 dager'}},
            'rows': [{'en': 'USD 30', 'no': 'EUR 30'}],
        })

    def write(self, name, data):
        (self.site / f'{name}.json').write_text(json.dumps(data, ensure_ascii=False))

    def test_rows_nested_copy_and_shared_comparison_copy(self):
        pairs = {label: (lang, en, tr) for lang, label, en, tr in site_pairs(self.site)}
        self.assertIn('entry table no kindText.free', pairs)
        self.assertEqual(pairs['entry table no japan.visa'], ('no', '90 days', '90 dager'))
        self.assertIn('entry table no japan.before', pairs)
        self.assertIn('entry table no japan.passport', pairs)
        self.assertIn('entry table no nested[0].message', pairs)
        self.assertIn('calendar no statusText.confirmed', pairs)
        self.assertIn('calendar no festival.name', pairs)
        self.assertIn('compare tripCosts no note', pairs)
        self.assertIn('compare tripCosts no nested.days', pairs)
        self.assertIn('compare itineraryFilter no label', pairs)
        self.assertEqual(len(pairs), 11)

    def test_site_numbers_still_fail_with_actionable_location(self):
        data = json.loads((self.site / 'entry-table.json').read_text())
        data['rows'][0]['visa']['no'] = '9 dager'
        self.write('entry-table', data)
        errors, _ = site_checks(self.site)
        self.assertTrue(any('entry table no japan.visa' in error and 'numbers missing' in error
                            for error in errors), errors)

    def test_site_currency_rollout_and_strict_mode(self):
        data = json.loads((self.site / 'entry-table.json').read_text())
        data['rows'][0]['before']['no'] = 'Betal EUR 20'
        self.write('entry-table', data)
        errors, warnings = site_checks(self.site, strict=False)
        self.assertTrue(any('entry table no japan.before' in error and 'currency not found' in error for error in errors), errors)
        self.assertTrue(any('entry table no japan.before' in warning for warning in warnings), warnings)
        strict_errors, _ = site_checks(self.site, strict=True)
        self.assertTrue(any('entry table no japan.before' in error for error in strict_errors), strict_errors)


class SharedRollout(unittest.TestCase):
    def test_german_hour_adjectives_preserve_numeric_duration_occurrences(self):
        source = 'A 3-hour hike and a 3-hour tour; KGS 500.'
        target = 'Eine dreistündige Wanderung und eine dreistündige Tour; KGS 500.'
        self.assertEqual(text_checks('de', source, target, strict=True)[0], [])
        for changed in (target.replace('dreistündige Wanderung', 'vierstündige Wanderung'),
                        target.replace('und eine dreistündige Tour', ''),
                        target.replace('KGS 500', 'KGS 501'),
                        target.replace('dreistündige Wanderung', 'überdreistündige Wanderung')):
            with self.subTest(target=changed):
                errors, _ = text_checks('de', source, changed, strict=True)
                self.assertTrue(any('numbers missing' in error for error in errors), errors)
        self.assertTrue(text_checks('de', 'A 6–7 hour ride.',
                                    'Eine 6–8 Stunden lange Fahrt.', strict=True)[0])
    def test_romanian_written_hour_durations_are_counted_and_unit_bound(self):
        source = 'Bus No. 1 takes 1 hour to stop 2, then 2 hours; fare KZT 200.'
        target = 'Autobuzul nr. 1 face o oră până la stația 2, apoi două ore; tarif KZT 200.'
        self.assertEqual(text_checks('ro', source, target, strict=True)[0], [])
        changes = (
            target.replace('o oră', 'două ore'),
            target.replace('două ore', 'o oră'),
            target.replace('o oră', 'o zi'),
            target.replace('două ore', 'două zile'),
            target.replace('nr. 1', 'nr. 3'),
            target.replace('stația 2', 'stația 3'),
            target.replace('KZT 200', 'KZT 201'),
        )
        for changed in changes:
            with self.subTest(target=changed):
                self.assertTrue(text_checks('ro', source, changed, strict=True)[0])
        self.assertTrue(text_checks('ro', source + ' It takes 1 hour again.', target, strict=True)[0])
        self.assertEqual(text_checks('ro', 'The route is No. 1, fare KZT 200.',
                                     'Ruta este nr. 1, tarif KZT 200.', strict=True)[0], [])
        self.assertTrue(text_checks('ro', 'The route is No. 1, fare KZT 200.',
                                    'Ruta este fără număr, tarif KZT 200.', strict=True)[0])

    def test_norwegian_numbered_bus_routes_keep_values_and_occurrence_counts(self):
        source = 'Bus No. 92 at KZT 120.'
        target = 'Buss nr. 92 til KZT 120.'
        self.assertEqual(text_checks('no', source, target, strict=True)[0], [])
        for original, changed in [(source, target.replace('92', '93')),
                                  (source + ' Bus No. 92.', target),
                                  (source, target.replace('KZT 120', 'KZT 121'))]:
            with self.subTest(source=original, target=changed):
                errors, _ = text_checks('no', original, changed, strict=True)
                self.assertTrue(any('numbers missing' in error for error in errors), errors)

    def test_danish_numbered_bus_routes_keep_values_and_occurrence_counts(self):
        source = 'Bus No. 92 at KZT 120.'
        target = 'Bus nr. 92 til KZT 120.'
        self.assertEqual(text_checks('da', source, target, strict=True)[0], [])
        for original, changed in [(source, target.replace('92', '93')),
                                  (source + ' Bus No. 92.', target),
                                  (source, target.replace('KZT 120', 'KZT 121'))]:
            with self.subTest(source=original, target=changed):
                errors, _ = text_checks('da', original, changed, strict=True)
                self.assertTrue(any('numbers missing' in error for error in errors), errors)

    def test_date_number_noop_preserves_train_and_day_markup_boundaries(self):
        source = 'Day **3**, train 415 to Chishang.'
        for target in ('Tag 3 **415 Chishang**.', 'Tag 3 `415` nach Chishang.'):
            with self.subTest(target=target):
                errors, _ = text_checks('de', source, target, strict=True)
                self.assertEqual(errors, [])
                for changed in (target.replace('Tag 3', 'Tag 4'), target.replace('415', '416')):
                    errors, _ = text_checks('de', source, changed, strict=True)
                    self.assertTrue(any('numbers missing' in error for error in errors), errors)

    def test_iso_month_edits_preserve_other_markup_boundaries(self):
        source = 'Café: checked **2026-11-01**; day **3**, train 415; USD 20.'
        targets = ['Geprüft am 1. November 2026; Tag 3 **415 Chishang**; USD 20.',
                   'Cafe\u0301: geprüft am **01.11.2026**; Tag 3 `415` nach Chishang; USD 20.']
        for target in targets:
            with self.subTest(target=target):
                errors, _ = text_checks('de', source, target, strict=True)
                self.assertEqual(errors, [])
                for changed in (target.replace('Tag 3', 'Tag 4'), target.replace('415', '416'),
                                target.replace('USD 20', 'USD 21')):
                    errors, _ = text_checks('de', source, changed, strict=True)
                    self.assertTrue(any('numbers missing' in error for error in errors), errors)

    def test_iso_month_is_compared_as_a_calendar_fact(self):
        source = 'Re-read 2026-11-01: open for 4 days.'
        for lang, target in [('de', 'Erneut gelesen am 1. November 2026: für 4 Tage offen.'),
                             ('fr', 'Relu le 1er novembre 2026 : ouvert pendant 4 jours.')]:
            with self.subTest(lang=lang):
                errors, _ = text_checks(lang, source, target, strict=True)
                self.assertEqual(errors, [])
                for corrupt in (target.replace('2026', '2027'), target.replace('4', '5')):
                    errors, _ = text_checks(lang, source, corrupt, strict=True)
                    self.assertTrue(errors)
        for target in ('Relu le 2 novembre 2026 : ouvert pendant 4 jours.',
                       'Relu le 1er décembre 2026 : ouvert pendant 4 jours.'):
            errors, _ = text_checks('fr', source, target, strict=True)
            self.assertTrue(any('date' in error for error in errors), errors)

    def test_iso_month_normalization_keeps_unrelated_numbers_and_identifiers(self):
        for source, target in [
                ('Re-read 2026-11-01; walk 11 km', 'Gelesen 1.11.2026; 12 km'),
                ('Re-read 2026-11-01; reading 4.15', 'Gelesen 1. November 2026; Wert 4,16'),
                ('Version 2026-11-01', 'Version 1. November 2026')]:
            with self.subTest(source=source):
                errors, _ = text_checks('de', source, target, strict=True)
                self.assertTrue(any('numbers missing' in error for error in errors), errors)

    def test_published_currency_and_date_issues_are_warnings(self):
        # every currency and date part is present; only the pairing differs, which stays a warning
        errors, warnings = text_checks('de', 'USD 20 and EUR 30 from 2 March to 5 April 2027',
                                       'USD 30 und EUR 20 vom 2. April bis 5. März 2027', label='entry table de fee',
                                       published=True, strict=False)
        self.assertEqual(errors, [])
        self.assertTrue(warnings)
        self.assertTrue(all('entry table de fee' in warning for warning in warnings))

    def test_missing_currency_or_date_is_always_an_error(self):
        errors, _ = text_checks('de', 'USD 20 on 2 March 2027', 'EUR 20 am 2. April 2027', published=True, strict=False)
        self.assertTrue(any('currency not found' in error for error in errors), errors)
        self.assertTrue(any('date not found' in error for error in errors), errors)

    def test_presence_accepts_local_date_and_currency_forms(self):
        for lang, english, translated in [
                ('hu', 'Fares checked on 2026-10-16.', 'A viteldíjak 2026. 10. 16-án ellenőrizve.'),
                ('nl', 'Fares checked on 2026-10-16.', 'Tarieven gecontroleerd op 16-10-2026.'),
                ('sv', 'Operating period 2026-01-11 to 2026-12-31.', 'Driftsperiod 11/1 2026 till 31/12 2026.'),
                ('no', '**Wednesday 10 and Thursday 11 March**', '**onsdag 10. og torsdag 11. mars**'),
                ('de', 'From Tuesday 13 to Thursday 15 April 2027.', 'Von Dienstag, dem 13., bis Donnerstag, dem 15. April 2027.'),
                ('fi', 'From 8 to 25 May 2026.', '8. toukokuuta alkaen 25. toukokuuta asti 2026.'),
                ('cs', 'Found in the excavations of 1904-06.', 'Nalezená při vykopávkách v letech 1904–06.'),
                ('fr', 'Ramadan in 2027 may start on 7 February.', 'Le ramadan pourrait commencer le 7 février en 2027.'),
                ('fr', 'LKR 850, 450 and 220 rupees.', '850, 450 et 220 roupies.'),
                ('fi', 'Open 07:30–17:30. Fees effective 28 May 2025.', 'Auki klo 07:30–17:30. 28.5.2025 voimaan tulleet maksut.'),
                ('it', 'Germany up to 30 days (2013.09.01)', 'Germania fino a 30 giorni (2013.09.01)'),
                ('ro', 'valid 2026.06.15-2026.09.20.', 'valabil 2026.06.15–2026.09.20.'),
                ('hu', '16 October 2026', '2026/10/16'),
                ('hu', '16 October 2026', '16 / 10 / 2026')]:
            with self.subTest(lang=lang, english=english):
                errors, _ = text_checks(lang, english, translated, published=True, strict=False)
                self.assertEqual(errors, [])

    def test_a_changed_may_is_still_an_error(self):
        for english, translated in [('Valid until may 2027.', 'Gültig bis Juni 2027.'),
                                    ('Timetable from 2027-05.', 'Fahrplan ab 2027-06.')]:
            with self.subTest(english=english):
                errors, _ = text_checks('de', english, translated, published=True, strict=False)
                self.assertTrue(any('date not found' in error for error in errors), errors)

    def test_strict_mode_promotes_published_fact_warnings(self):
        errors, warnings = text_checks('de', 'USD 20 on 2 March 2027',
                                       'EUR 20 am 2. April 2027', published=True, strict=True)
        self.assertTrue(errors)
        self.assertEqual(warnings, [])

    def test_new_drafts_fail_fact_checks_during_rollout(self):
        errors, _ = text_checks('de', 'USD 20 on 2 March 2027',
                                'EUR 20 am 2. April 2027', published=False, strict=False)
        self.assertTrue(errors)

    def test_published_number_loss_is_still_an_error(self):
        errors, _ = text_checks('de', 'Stay 90 days', 'Bleiben Sie 9 Tage', published=True)
        self.assertTrue(any('numbers missing' in error for error in errors), errors)

    def test_shared_number_check_retains_time_and_century_allowances(self):
        for lang, english, translated in [('de', 'Meet at 5 pm', 'Treffen um 17 Uhr'),
                                          ('sv', 'The 17th century', '1600-talet')]:
            with self.subTest(english=english):
                errors, _ = text_checks(lang, english, translated, published=True, strict=False)
                self.assertEqual(errors, [])

    def test_embedded_urls_and_link_targets_are_not_prose_facts(self):
        errors, _ = text_checks('de', 'Read https://example.test/2027/03 or [guide](japan/entry).',
                                'Lesen Sie https://example.test/2028/04 oder [Ratgeber](japan/entry).',
                                published=True, strict=True)
        self.assertEqual(errors, [])


    def test_dotted_range_month_edits_preserve_other_markup_boundaries(self):
        source = 'Café: open **2026.04.15** to `11.30`; day **3**, train 415; USD 20.'
        targets = ['Offen 15. April bis 30. November 2026; Tag 3 **415 Chishang**; USD 20.',
                   'Cafe\u0301: offen **15.04.** bis **30.11.2026**; Tag 3 `415` nach Chishang; USD 20.']
        for target in targets:
            with self.subTest(target=target):
                errors, _ = text_checks('de', source, target, strict=True)
                self.assertEqual(errors, [])
                for changed in (target.replace('Tag 3', 'Tag 4'), target.replace('415', '416'),
                                target.replace('USD 20', 'USD 21')):
                    errors, _ = text_checks('de', source, changed, strict=True)
                    self.assertTrue(any('numbers missing' in error for error in errors), errors)


    def test_numeric_range_months_may_be_translated_as_names(self):
        source = 'Period of operation 2026.4.15 to 11.30; November campaign'
        for lang, target in [
                ('de', 'Betriebszeitraum 15.4. bis 30.11.2026; Novemberaktion'),
                ('fr', 'Période du 15/04/2026 au 30/11 ; campagne de novembre'),
                ('es', 'Periodo del 15/4/2026 al 30/11/2026; campaña de noviembre'),
                ('it', 'Periodo dal 15 aprile al 30 novembre 2026; campagna di novembre'),
                ('nl', 'Periode van 15 april tot en met 30 november 2026; novembercampagne')]:
            with self.subTest(lang=lang):
                errors, _ = text_checks(lang, source, target, strict=True)
                self.assertEqual(errors, [])


    def test_numeric_date_range_rejects_wrong_month_day_and_year(self):
        source = 'Period of operation 2026.4.15 to 11.30'
        for target in ['Dal 15 maggio al 30 novembre 2026', 'Dal 16 aprile al 30 novembre 2026',
                       'Dal 15 aprile al 29 novembre 2026', 'Dal 15 aprile al 30 ottobre 2026',
                       'Dal 15 aprile al 30 novembre 2027']:
            with self.subTest(target=target):
                errors, _ = text_checks('it', source, target, strict=True)
                self.assertTrue(any('dates missing or changed' in error for error in errors), errors)


    def test_date_month_allowance_does_not_remove_other_numeric_claims(self):
        errors, warnings = text_checks('it', 'Open 2026.4.15 to 11.30; reading 15.4.',
                                        'Aperto dal 15 aprile al 30 novembre 2026; lettura 15.4.', strict=True)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        errors, warnings = text_checks('de', 'Open 2026.4.15 to 11.30', 'Offen 2026.4.15 to 11.30', strict=True)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        for source, target in [
                ('Open 2026.4.15 to 11.30; walk 4 km; stay 11 nights',
                 'Aperto dal 15 aprile al 30 novembre 2026; 5 km; 12 notti'),
                ('Open 2026.4.15 to 11.30; walk 4 km; stay 11 nights',
                 'Offen 15.4. bis 30.11.2026; 5 km; 12 Nächte'),
                ('Open 2026.4.15 to 4.30; walk 4 km', 'Offen 15.–30.4.2026; 5 km'),
                ('Open 2026.4.15 to 11.30; reading 4.15; code 11.30',
                 'Aperto dal 15 aprile al 30 novembre 2026; lettura 4,16; codice 11.30'),
                ('Reading 4.15 to 11.30', 'Lettura 4,16–11,30'),
                ('Version 2026.4.15 to 11.30', 'Versione dal 15 aprile al 30 novembre 2026'),
                ('Invented in the 1960s', 'Inventato negli anni Sessanta')]:
            with self.subTest(source=source):
                errors, _ = text_checks('de' if target.startswith('Offen') else 'it', source, target, strict=True)
                self.assertTrue(any('numbers missing' in error for error in errors), errors)


if __name__ == '__main__':
    unittest.main()
