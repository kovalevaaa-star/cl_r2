import sys
from unittest.mock import MagicMock, patch
import pytest

qgis_core_mock = MagicMock()
qgis_gui_mock = MagicMock()
qgis_processing_mock = MagicMock()

sys.modules["qgis"] = MagicMock()
sys.modules["qgis.core"] = qgis_core_mock
sys.modules["qgis.gui"] = qgis_gui_mock
sys.modules["qgis.analysis"] = MagicMock()
sys.modules["processing"] = qgis_processing_mock
sys.modules["processing.core"] = MagicMock()
sys.modules["processing.core.Processing"] = MagicMock()
sys.modules["PyQt5"] = MagicMock()
sys.modules["PyQt5.QtWidgets"] = MagicMock()
sys.modules["PyQt5.QtCore"] = MagicMock()
sys.modules["PyQt5.QtGui"] = MagicMock()

@pytest.fixture
def mock_processing_run():
    with patch("processor.processing") as mock_proc:
        mock_proc.run.return_value = {"OUTPUT": "/tmp/result.shp"}
        yield mock_proc

@pytest.fixture
def mock_vector_layer(tmp_path):
    layer = MagicMock()
    layer.isValid.return_value = True
    layer.geometryType.return_value = 2
    layer.selectedFeatureCount.return_value = 1
    layer.crs.return_value.authid.return_value = "EPSG:4326"
    field_mock = MagicMock()
    field_mock.name.return_value = "ref"
    layer.fields.return_value = [field_mock]
    return layer
