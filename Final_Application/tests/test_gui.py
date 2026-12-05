"""Unit test for GUI initialization."""

import unittest
import tkinter as tk
from src.gui.app import CloudSchedulerGUI


class TestGUIInitialization(unittest.TestCase):
    def test_gui_instantiation_and_teardown(self):
        try:
            root = tk.Tk()
        except tk.TclError:
            self.skipTest("No display available for GUI test.")
            return

        app = CloudSchedulerGUI(root)
        self.assertEqual(root.title(), "Task Scheduling in Cloud Computing — FYP Simulation System")
        self.assertIsNotNone(app.tree)
        self.assertIsNotNone(app.vm_tree)
        root.destroy()

    def test_custom_dataset_upload_and_reset(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch

        try:
            root = tk.Tk()
        except tk.TclError:
            self.skipTest("No display available for GUI test.")
            return

        app = CloudSchedulerGUI(root)

        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("25000\n50000\n75000\n")
            temp_path = f.name

        try:
            with patch("tkinter.filedialog.askopenfilename", return_value=temp_path), \
                 patch("tkinter.messagebox.showinfo"):
                app._on_upload_custom_dataset()

            self.assertIsNotNone(app.custom_tasks)
            self.assertEqual(len(app.custom_tasks), 3)
            self.assertEqual(app.custom_filepath, Path(temp_path))
            self.assertIn("3 tasks", app.dataset_info_lbl.cget("text"))

            # Test reset
            app._on_reset_to_gocj()
            self.assertIsNone(app.custom_tasks)
            self.assertIsNone(app.custom_filepath)
            self.assertIn("Official GoCJ", app.dataset_info_lbl.cget("text"))
        finally:
            Path(temp_path).unlink(missing_ok=True)
            root.destroy()


if __name__ == "__main__":
    unittest.main()

