import importlib.util
from pathlib import Path


def load_trial_ui_server():
    server_path = Path(__file__).resolve().parents[1] / "trial_ui_server.py"
    spec = importlib.util.spec_from_file_location("trial_ui_server", server_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_s_large_size_preset():
    module = load_trial_ui_server()

    assert module.SIZE_PRESETS["S Large"] == {
        "maskWidth": 250,
        "maskHeight": 180,
        "visualRadiusX": 85,
        "visualRadiusY": 62.5,
        "footprintRadiusX": 55,
        "footprintRadiusY": 40,
    }


def test_size_presets_keep_mask_larger_than_visual():
    module = load_trial_ui_server()

    for preset in module.SIZE_PRESETS.values():
        assert preset["maskWidth"] / 2 >= preset["visualRadiusX"]
        assert preset["maskHeight"] / 2 >= preset["visualRadiusY"]
