import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import rutas


class RouteBulletinTests(unittest.TestCase):
    def test_route_number_normalizes_prefix_and_zeroes(self):
        self.assertEqual(rutas.route_number("P007"), "7")
        self.assertEqual(rutas.route_number("RP 08"), "8")
        self.assertEqual(rutas.route_number("sin ruta"), "")

    def test_parse_routes_keeps_relevant_provincial_corridors(self):
        html = """
        <table>
          <tr><th>Ruta</th><th>Tramo</th><th>Estado</th><th>Tipo</th><th>Km</th><th>Observaciones</th></tr>
          <tr><td>P007</td><td>Centenario - Añelo</td><td>Habilitada</td><td>Pavimentada</td><td>45</td><td>Tránsito intenso</td></tr>
          <tr><td>P008</td><td>Emp RP 51 - Emp RP 7</td><td>Transitable con precaución</td><td>Pavimentada</td><td>8</td><td>Obras</td></tr>
          <tr><td>P040</td><td>Otra localidad</td><td>Habilitada</td><td>Pavimentada</td><td>12</td><td></td></tr>
        </table>
        """
        rows = rutas.parse_routes(html)
        self.assertEqual([row["route_number"] for row in rows], ["7", "8"])
        self.assertEqual(rows[0]["segment"], "Centenario - Añelo")
        self.assertEqual(rows[1]["official_status"], "Transitable con precaución")

    def test_extract_part_date_preserves_neuquen_local_offset(self):
        value = rutas.extract_part_date("Última Actualización: 26/12/2026 - 09:15 hs")
        self.assertEqual(value, "2026-12-26T09:15-03:00")


if __name__ == "__main__":
    unittest.main()
