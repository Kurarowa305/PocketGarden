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
        "maskWidth": 375,
        "maskHeight": 270,
        "visualRadiusX": 191.25,
        "visualRadiusY": 140.625,
        "footprintRadiusX": 82.5,
        "footprintRadiusY": 60,
    }


def test_size_presets_match_expected_values():
    module = load_trial_ui_server()

    expected_presets = {
        "S Large": {
            "maskWidth": 375,
            "maskHeight": 270,
            "visualRadiusX": 191.25,
            "visualRadiusY": 140.625,
            "footprintRadiusX": 82.5,
            "footprintRadiusY": 60,
        },
        "S Medium": {
            "maskWidth": 315,
            "maskHeight": 225,
            "visualRadiusX": 180,
            "visualRadiusY": 123.75,
            "footprintRadiusX": 54,
            "footprintRadiusY": 36,
        },
        "S Small": {
            "maskWidth": 225,
            "maskHeight": 157.5,
            "visualRadiusX": 130.5,
            "visualRadiusY": 90,
            "footprintRadiusX": 39,
            "footprintRadiusY": 27,
        },
        "AA/A": {
            "maskWidth": 240,
            "maskHeight": 172.5,
            "visualRadiusX": 97.5,
            "visualRadiusY": 67.5,
            "footprintRadiusX": 42,
            "footprintRadiusY": 28.5,
        },
        "B": {
            "maskWidth": 157.5,
            "maskHeight": 108,
            "visualRadiusX": 63,
            "visualRadiusY": 42,
            "footprintRadiusX": 27,
            "footprintRadiusY": 18,
        },
        "C": {
            "maskWidth": 90,
            "maskHeight": 60,
            "visualRadiusX": 36,
            "visualRadiusY": 24,
            "footprintRadiusX": 18,
            "footprintRadiusY": 12,
        },
    }

    assert module.SIZE_PRESETS == expected_presets


def test_non_s_size_presets_keep_base_mask_larger_than_visual():
    module = load_trial_ui_server()

    for size_name, preset in module.SIZE_PRESETS.items():
        if size_name.startswith("S "):
            continue
        assert preset["maskWidth"] / 2 >= preset["visualRadiusX"]
        assert preset["maskHeight"] / 2 >= preset["visualRadiusY"]
