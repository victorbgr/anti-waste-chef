from streamlit.testing.v1 import AppTest
from chef.config import ROOT

def test_interface_initial_render():
    app=AppTest.from_file(str(ROOT/'app.py')).run(timeout=20)
    assert not app.exception
    assert any('Less waste' in x.value for x in app.title)
    assert app.selectbox[0].value==0
    assert len(app.tabs)==4
