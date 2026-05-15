import unittest
from actions.lcd_display import LCDDisplay


class TestMockLCD(unittest.TestCase):
    def test_initialize_and_show(self):
        lcd = LCDDisplay()
        lcd.initialize()
        lcd.show_face("happy", tracking_locked=True)
        lcd.show_text("Hello")

        self.assertTrue(lcd.initialized)
        self.assertEqual(lcd.current_face, "happy")
        self.assertEqual(lcd.current_text, "Hello")
        self.assertGreaterEqual(len(lcd.history), 3)

    def test_clear(self):
        lcd = LCDDisplay()
        lcd.initialize()
        lcd.show_text("Testing")
        lcd.clear()
        self.assertEqual(lcd.current_text, "")


if __name__ == "__main__":
    unittest.main()