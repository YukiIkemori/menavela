"""Small regression checks for the read-only airport name inventory."""
import unittest
import airport_names as names


class AirportNameTests(unittest.TestCase):

    def test_primary_and_explicit_secondary_airports(self):
        class Fixture:
            files = ['content/test/en/guide.json']
            def read(self, path):
                return {'airport': {'iata': 'HND', 'name': 'Haneda Airport'},
                        'intro': 'Use Don Mueang Airport (DMK), then Haneda Airport (HND).',
                        'review': {'notes': 'Imaginary Airport (ZZZ)'}}
        airports, _ = names.inventory(Fixture())
        self.assertEqual(set(airports), {'HND', 'DMK'})
        self.assertIn('Don Mueang Airport', airports['DMK']['names'])

    def test_surface_case_is_preserved(self):
        self.assertEqual(names.phrases('Suvarnabhumin lentoasemalta', 'fi'),
                         ['Suvarnabhumin lentoasemalta'])
        self.assertEqual(names.phrases('na letišti Haneda', 'cs'), ['letišti Haneda'])

    def test_rail_product_is_not_an_airport_variant(self):
        for lang in ['fi', 'cs', 'sv']:
            self.assertEqual(names.phrases('Airport Express', lang), [])
            self.assertEqual(names.phrases('Airport Railroad', lang), [])


    def test_half_translated_station_names_are_flagged(self):
        self.assertTrue(names.station_damage('päässä Fukuokan lentoasema Stationilta', 'fi'))
        self.assertTrue(names.station_damage('MRT:llä Changin lentoasema -asemalta', 'fi'))
        self.assertTrue(names.station_damage('Narita Lufthavn Terminal 2·3 til Asakusa', 'da'))
        self.assertTrue(names.station_damage('Changin lentoasema -MRT-asema', 'fi'))
        self.assertEqual(names.station_damage('Changi Airport -MRT-asema', 'fi'), [])
        self.assertEqual(names.station_damage('Kaohsiungin lentoaseman MRT-asema', 'fi'), [])
        self.assertEqual(names.station_damage('per Flughafen-MRT', 'de'), [])
        self.assertEqual(names.station_damage('päässä Fukuoka Airport Stationilta', 'fi'), [])
        self.assertEqual(names.station_damage('Changin lentoasemalta Marina Bayhin', 'fi'), [])
        self.assertEqual(names.station_damage('Narita Airport Terminal 2·3 til Asakusa', 'da'), [])


if __name__ == '__main__':
    unittest.main()
