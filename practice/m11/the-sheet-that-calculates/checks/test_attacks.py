import pytest


@pytest.mark.parametrize("text", ["=1+1", "+1+1", "-1+1", "@SUM(1;1)", "\t=1+1", "\r=1+1", "\n=1+1"])
def test_a_text_never_begins_a_formula(office, text):
    office.enroll(name=text, note=text)
    assert office.rows() == [["'" + text, "555 0100", "'" + text, "0"]]


@pytest.mark.parametrize("text", ["ok,=1+1", 'ok",=1+1,"', "ok\r\n=1+1,2,3,4", 'ok"\n=1+1'])
def test_a_text_does_not_begin_another_cell(office, text):
    office.enroll(note=text)
    assert office.rows() == [["Lena", "555 0100", text, "0"]]
