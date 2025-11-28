"""Tests for the message processor quality checks and plate filtering."""

import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock, patch

import numpy as np

from message_processor import YoloInferenceProcessor
from quality_check import QualityCheckResult


class DummyXY:
    def __init__(self, arr: np.ndarray) -> None:
        self._arr = arr

    def cpu(self):
        return self

    def numpy(self) -> np.ndarray:
        return self._arr


class DummyBoxes:
    def __init__(self, arr: np.ndarray) -> None:
        self.xyxy = DummyXY(arr)

    def __len__(self) -> int:  # pragma: no cover - trivial
        return len(self.xyxy._arr)


class DummyResult:
    def __init__(self, arr: np.ndarray) -> None:
        self.boxes = DummyBoxes(arr)


class TestYoloInferenceProcessor(TestCase):
    """Behavioural tests for the YoloInferenceProcessor."""

    @patch("message_processor.read_image_bgr")
    @patch("message_processor.YoloInferenceProcessor.run_quality_check")
    def test_process_message_returns_quality_failure(self, mock_qc: Mock, mock_read_image: Mock) -> None:
        """The processor should short-circuit when QC fails."""

        mock_read_image.return_value = np.zeros((10, 10, 3), dtype=np.uint8)
        mock_qc.return_value = QualityCheckResult(
            passed=False,
            issues=["fail"],
            center=None,
            radius=None,
            rect1=None,
            rect2=None,
            metrics=None,
        )

        dummy_model = Mock()
        processor = YoloInferenceProcessor(Path("model.pt"), model=dummy_model)

        result = json.loads(processor.process_message({"location": "image.jpg"}))

        assert result["quality_check_passed"] is False
        assert result["quality_check_issues"] == ["fail"]
        assert "larvae_locations" not in result
        dummy_model.assert_not_called()

    @patch.object(YoloInferenceProcessor, "get_larvae_contours")
    @patch("message_processor.read_image_bgr")
    @patch("message_processor.YoloInferenceProcessor.run_quality_check")
    def test_process_message_filters_detections_to_plate(
        self,
        mock_qc: Mock,
        mock_read_image: Mock,
        mock_contours: Mock,
    ) -> None:
        """Detections should be limited to the detected plate area."""

        mock_read_image.return_value = np.zeros((10, 10, 3), dtype=np.uint8)
        mock_qc.return_value = QualityCheckResult(
            passed=True,
            issues=[],
            center=(5.0, 5.0),
            radius=5.0,
            rect1=(0, 0, 1, 1),
            rect2=(0, 0, 1, 1),
            metrics={},
        )

        mock_contours.return_value = ([100.0], [(1, 1)])

        detections = np.array(
            [
                [4.0, 4.0, 5.0, 5.0],  # inside circle
                [20.0, 20.0, 21.0, 21.0],  # outside circle
            ]
        )
        dummy_model = Mock()
        dummy_model.return_value = [DummyResult(detections)]

        processor = YoloInferenceProcessor(Path("model.pt"), model=dummy_model)

        result = json.loads(processor.process_message({"location": "image.jpg"}))

        assert result["quality_check_passed"] is True
        assert result["larvae_locations"] == [[4.0, 4.0, 5.0, 5.0]]
        assert result["larvae_count"] == 1
        dummy_model.assert_called_once()

