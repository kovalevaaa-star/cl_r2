from clip_reproject.processor import Processor

class TestValidateEpsg:
    def test_valid_epsg(self):
        assert Processor.validate_epsg("10200") == (True, "")

    def test_non_integer(self):
        ok, msg = Processor.validate_epsg("abc")
        assert not ok
        assert "целым числом" in msg

    def test_empty(self):
        ok, msg = Processor.validate_epsg("")
        assert not ok
