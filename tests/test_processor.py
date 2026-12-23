from unittest.mock import MagicMock, patch

import pytest

from clip_reproject.processor import Processor

def make_layer(valid=True, fields=("ref",), selected_count=1):
    layer = MagicMock()
    layer.isValid.return_value = valid
    field_mocks = []
    for name in fields:
        fm = MagicMock()
        fm.name.return_value = name
        field_mocks.append(fm)
    layer.fields.return_value = field_mocks
    layer.selectedFeatureCount.return_value = selected_count
    layer.crs.return_value = MagicMock()
    return layer

class TestProcessorInit:
    def test_params_stored(self):
        params = {"osm_folder": "/x"}
        assert Processor(params).params == params

class TestGetSelectedBoundary:
    def test_select_by_attribute_success(self):
        layer = make_layer(selected_count=1, fields=("ref",))
        p = Processor({})
        with patch("clip_reproject.processor.processing") as mock_proc:
            mock_proc.run.return_value = {"OUTPUT": "selected_layer"}
            result = p._get_selected_boundary(layer, "ref", "RU-NVS")
        layer.selectByExpression.assert_called_once()
        expr = layer.selectByExpression.call_args[0][0]
        assert "RU-NVS" in expr
        assert result == "selected_layer"

    def test_missing_field_raises(self):
        layer = make_layer(fields=("other",))
        p = Processor({})
        with pytest.raises(Exception, match="нет поля"):
            p._get_selected_boundary(layer, "ref", "RU-NVS")

    def test_zero_selected_raises(self):
        layer = make_layer(selected_count=0)
        p = Processor({})
        with pytest.raises(Exception, match="не найдена"):
            p._get_selected_boundary(layer, "ref", "XX-000")

    def test_no_filter_selects_all(self):
        layer = make_layer()
        p = Processor({})
        with patch("clip_reproject.processor.processing") as mock_proc:
            mock_proc.run.return_value = {"OUTPUT": "all_selected"}
            result = p._get_selected_boundary(layer, "", "")
        layer.selectAll.assert_called_once()
        assert result == "all_selected"

class TestProcessShpFiles:
    def test_clip_and_reproject_per_file(self, tmp_path):
        (tmp_path / "roads.shp").touch()
        (tmp_path / "buildings.shp").touch()
        out = tmp_path / "out"
        out.mkdir()
        p = Processor({})
        valid_layer = MagicMock()
        valid_layer.isValid.return_value = True

        with patch("clip_reproject.processor.QgsVectorLayer", return_value=valid_layer), \
             patch("clip_reproject.processor.QgsProject"), \
             patch("clip_reproject.processor.processing") as mock_proc:
            mock_proc.run.return_value = {}
            count = p._process_shp_files(str(tmp_path), MagicMock(), MagicMock(), str(out))

        assert mock_proc.run.call_count == 4
        assert count == 2

    def test_invalid_layer_skipped(self, tmp_path):
        (tmp_path / "bad.shp").touch()
        out = tmp_path / "out"
        out.mkdir()
        p = Processor({})
        invalid = MagicMock()
        invalid.isValid.return_value = False

        with patch("clip_reproject.processor.QgsVectorLayer", return_value=invalid), \
             patch("clip_reproject.processor.QgsProject"), \
             patch("clip_reproject.processor.processing") as mock_proc:
            count = p._process_shp_files(str(tmp_path), MagicMock(), MagicMock(), str(out))

        assert mock_proc.run.call_count == 0
        assert count == 0

class TestProcessMain:
    def test_invalid_adm_layer_raises(self, tmp_path):
        params = {
            "osm_folder": str(tmp_path),
            "adm_file": "/fake/adm.shp",
            "field_name": "",
            "field_value": "",
            "output_folder": str(tmp_path / "out"),
        }
        p = Processor(params)
        bad = MagicMock()
        bad.isValid.return_value = False
        with patch("clip_reproject.processor.QgsVectorLayer", return_value=bad):
            with pytest.raises(Exception, match="Не удалось открыть"):
                p.process()
