"""A handover must not silently ship evidence that no longer matches its sources."""
import json
from pathlib import Path
import shutil
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from assessment_evidence import INPUTS, PDF, RECEIPT, saved_review


def copied_evidence(tmp_path):
    for name in (*INPUTS, PDF, RECEIPT):
        target = tmp_path/name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/name,target)
    return tmp_path


@pytest.mark.parametrize('changed', ['data/processed/final_model_metrics.csv', PDF])
def test_changed_source_or_pdf_is_rejected(tmp_path, changed):
    root=copied_evidence(tmp_path)
    assert saved_review(root)['pages']==8
    with (root/changed).open('ab') as stream:stream.write(b'\nchanged')
    with pytest.raises(ValueError,match='changed'):
        saved_review(root)


def test_receipt_cannot_omit_an_illustrated_source(tmp_path):
    root=copied_evidence(tmp_path)
    path=root/RECEIPT
    receipt=json.loads(path.read_text())
    receipt['source_sha256'].pop('data/processed/final_model_metrics.csv')
    path.write_text(json.dumps(receipt))
    with pytest.raises(ValueError,match='inventory'):
        saved_review(root)
