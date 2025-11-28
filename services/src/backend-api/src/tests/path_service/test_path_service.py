from datetime import datetime
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch, Mock, MagicMock

from path_service.path_service import generate_sample_image_location, store_file_to_normalized_path
from settings import SETTINGS


class TestPathService(TestCase):
    @patch('path_service.path_service.Path')
    def test_generate_sample_image_location(self, mock_path):
        expected_original_name = "test.jpg"
        mock_path.side_effect = [Path(expected_original_name), Path("test_name")]
        expected_filename = "test_filename"
        expected_sample_id = "sampleid"
        expected_custom_suffix = "test_suffix"

        test_sample = Mock()
        expected_ts = datetime.now()
        test_sample.created_at = expected_ts
        test_sample.crate_id = "test_crate_id"
        test_sample.id = expected_sample_id
        expected_new_filename = f"{expected_sample_id}_{expected_custom_suffix}{Path(expected_original_name).suffix}"

        result = generate_sample_image_location(expected_filename, test_sample, expected_custom_suffix)

        # file_location = Path(SETTINGS.FILE_STORAGE, sample.created_at.strftime("%Y-%m-%d"), sample.crate_id,
        #                      new_filename)

        assert result is not None
        assert result == Path("test_name")

        assert mock_path.call_args_list[0].args[0] == expected_filename

        actual_path_args_list = mock_path.call_args_list[1].args

        assert actual_path_args_list[0] == SETTINGS.FILE_STORAGE
        assert actual_path_args_list[1] == expected_ts.strftime("%Y-%m-%d")
        assert actual_path_args_list[2] == test_sample.crate_id
        assert actual_path_args_list[3] == expected_new_filename

    @patch('path_service.path_service.shutil')
    @patch('path_service.path_service.generate_sample_image_location')
    def test_store_file_to_normalized_path(self, mock_generate_image_loc, mock_shutil):
        test_file = Mock()
        test_file.file = "file"
        test_sample = Mock()
        test_suffix = "sfx"
        mock_path = MagicMock()
        mock_parent = Mock()
        mock_path.parent.return_value = mock_parent
        mock_shutil.copyfileobj.return_value = "test"
        mock_open_file = Mock()

        mock_generate_image_loc.return_value = mock_path
        mock_path.open.return_value.__enter__.return_value = mock_open_file

        result = store_file_to_normalized_path(test_file, test_sample, test_suffix)

        assert mock_shutil.copyfileobj.call_count == 1
        assert mock_shutil.copyfileobj.call_args_list[0].args[0] == test_file.file
        assert mock_shutil.copyfileobj.call_args_list[0].args[1] == mock_open_file
        assert result == mock_path
