import pytest
from unittest.mock import MagicMock, patch
from clip_reproject.processor import Processor

class TestProcessorLoadLayer:
    def test_valid_layer_returned(self, mock_vector_layer):
        with patch("clip_reproject.processor.QgsVectorLayer", return_value=mock_vector_layer):
            layer = Processor.load_admin_layer("/fake/adm.shp")
            assert layer is not None

    def test_invalid_layer_raises(self):
        bad_layer = MagicMock()
        bad_layer.isValid.return_value = False
        with patch("clip_reproject.processor.QgsVectorLayer", return_value=bad_layer):
            with pytest.raises(ValueError, match="Не удалось открыть слой"):
                Processor.load_admin_layer("/fake/bad.shp")

class TestProcessorSelectFeature:
    def test_exactly_one_selected(self, mock_vector_layer):
        Processor.select_feature(mock_vector_layer, "ref", "RU-NVS")
        mock_vector_layer.selectByExpression.assert_called_once()

    def test_zero_selected_raises(self, mock_vector_layer):
        mock_vector_layer.selectedFeatureCount.return_value = 0
        with pytest.raises(ValueError):
            Processor.select_feature(mock_vector_layer, "ref", "XX-000")

    def test_multiple_selected_raises(self, mock_vector_layer):
        mock_vector_layer.selectedFeatureCount.return_value = 3
        with pytest.raises(ValueError):
            Processor.select_feature(mock_vector_layer, "ref", "RU")

class TestProcessorClipAndReproject:
    def test_calls_clip_then_reproject_for_each_file(self, mock_processing_run, tmp_path):
        (tmp_path / "roads.shp").touch()
        (tmp_path / "buildings.shp").touch()
        result_dir = tmp_path / "out"
        result_dir.mkdir()
        shp_files = sorted(str(p) for p in tmp_path.glob("*shp"))
        feedback = MagicMock()
        Processor.clip_and_reproject(
            shp_files=shp_files,
            overlay_layer=MagicMock(),
            result_dir=str(result_dir),
            target_crs=MagicMock(),
            feedback=feedback,
        )
        assert mock_processing_run.run.call_count == 4

    def test_feedback_progress_reaches_100(self, mock_processing_run, tmp_path):
        (tmp_path / "single.shp").touch()
        result_dir = tmp_path / "out"
        result_dir.mkdir()
        feedback = MagicMock()
        Processor.clip_and_reproject(
            shp_files=[str(tmp_path / "single.shp")],
            overlay_layer=MagicMock(),
            result_dir=str(result_dir),
            target_crs=MagicMock(),
            feedback=feedback,
        )
        progress_calls = [c[0][0] for c in feedback.setProgress.call_args_list]
        assert progress_calls[-1] == 100
