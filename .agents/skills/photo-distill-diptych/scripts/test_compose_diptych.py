import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw


SCRIPT = Path(__file__).with_name("compose_diptych.py")


class ComposeDiptychTests(unittest.TestCase):
    def run_script(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_creates_exact_vertical_three_by_four_with_correct_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = root / "original.png"
            processed = root / "processed.png"
            output = root / "result.png"
            Image.new("RGB", (900, 600), "#c62828").save(original)
            Image.new("RGB", (600, 900), "#244e95").save(processed)

            result = self.run_script(str(original), str(processed), str(output))

            self.assertEqual(result.returncode, 0, result.stderr)
            image = Image.open(output).convert("RGB")
            self.assertEqual(image.size, (1242, 1656))
            self.assertEqual(image.getpixel((621, 300)), (198, 40, 40))
            self.assertEqual(image.getpixel((621, 1200)), (36, 78, 149))

    def test_original_photo_is_scaled_proportionally(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = root / "original.png"
            processed = root / "processed.png"
            output = root / "result.png"
            source = Image.new("RGB", (900, 600), "#222222")
            ImageDraw.Draw(source).rectangle((400, 250, 499, 349), fill="#00ff00")
            source.save(original)
            Image.new("RGB", (600, 900), "#e9e3d5").save(processed)

            result = self.run_script(str(original), str(processed), str(output))

            self.assertEqual(result.returncode, 0, result.stderr)
            image = Image.open(output).convert("RGB")
            green = []
            for y in range(0, 828):
                for x in range(0, 1242):
                    r, g, b = image.getpixel((x, y))
                    if g > 220 and r < 30 and b < 30:
                        green.append((x, y))
            self.assertTrue(green)
            xs = [p[0] for p in green]
            ys = [p[1] for p in green]
            width = max(xs) - min(xs) + 1
            height = max(ys) - min(ys) + 1
            self.assertLessEqual(abs(width - height), 2)

    def test_reflows_two_processed_bands_into_lower_panel(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = root / "original.png"
            processed = root / "processed.png"
            output = root / "result.png"
            Image.new("RGB", (900, 600), "#111111").save(original)
            panel = Image.new("RGB", (600, 900), "#e9e3d5")
            draw = ImageDraw.Draw(panel)
            draw.rectangle((0, 100, 599, 299), fill="#244e95")
            draw.rectangle((0, 600, 599, 799), fill="#37342f")
            panel.save(processed)

            result = self.run_script(
                str(original),
                str(processed),
                str(output),
                "--processed-bands",
                "100:300,600:800",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            image = Image.open(output).convert("RGB")
            self.assertEqual(image.getpixel((621, 900)), (36, 78, 149))
            self.assertEqual(image.getpixel((621, 1500)), (55, 52, 47))

    def test_rejects_out_of_bounds_processed_band(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = root / "original.png"
            processed = root / "processed.png"
            output = root / "result.png"
            Image.new("RGB", (900, 600), "white").save(original)
            Image.new("RGB", (600, 900), "white").save(processed)

            result = self.run_script(
                str(original),
                str(processed),
                str(output),
                "--processed-bands",
                "100:950",
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
