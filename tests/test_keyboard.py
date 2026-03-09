import importlib.util
import os
import sys
import types
import ctypes


def load_keyboard(monkeypatch):
    # provide stub gym module
    gym_stub = types.ModuleType('gym')
    gym_stub.spaces = types.SimpleNamespace(MultiBinary=lambda n: n)
    monkeypatch.setitem(sys.modules, 'gym', gym_stub)

    # stub ctypes.windll
    class DummyUser32:
        def SendInput(self, *args, **kwargs):
            pass

    monkeypatch.setattr(ctypes, 'windll', types.SimpleNamespace(user32=DummyUser32()))

    module_path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), '..', 'gym-melee', 'gym_melee', 'envs', 'Controllers', 'KeyBoard.py')
    )
    spec = importlib.util.spec_from_file_location('keyboard', module_path)
    keyboard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(keyboard)

    # avoid real key presses
    monkeypatch.setattr(keyboard, 'press_key', lambda key: None)
    monkeypatch.setattr(keyboard, 'release_key', lambda key: None)

    return keyboard


def test_process_action(monkeypatch):
    keyboard_mod = load_keyboard(monkeypatch)
    kb = keyboard_mod.KeyBoard()
    idx = 0

    assert kb.state[idx] is False

    changed = kb.process_action(idx, True)
    assert changed is True
    assert kb.state[idx] is True

    changed = kb.process_action(idx, True)
    assert changed is False
    assert kb.state[idx] is True

    changed = kb.process_action(idx, False)
    assert changed is True
    assert kb.state[idx] is False

    changed = kb.process_action(idx, False)
    assert changed is False
    assert kb.state[idx] is False

