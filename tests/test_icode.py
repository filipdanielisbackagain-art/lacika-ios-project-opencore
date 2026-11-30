import importlib.util
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "cli" / "lacika.py"
SPEC = importlib.util.spec_from_file_location("lacika_cli", MODULE)
lacika = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(lacika)


def test_icode_is_nine_digits_one_through_nine(capsys):
    assert lacika.icode_generate() == 0
    output = capsys.readouterr().out
    code = output.splitlines()[0].split(": ", 1)[1]
    assert len(code) == 9
    assert code.isdigit()
    assert "0" not in code
