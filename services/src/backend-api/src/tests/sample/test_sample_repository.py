from unittest import TestCase
from unittest.mock import patch, Mock

from sqlalchemy.exc import SQLAlchemyError

from sample.models import Sample
from sample.repository import update_image_with_generated_values, update_average_larvae_for_sample, \
    generate_sample_images, generate_mqtt_image_payloads


class TestSampleRepository(TestCase):

    @patch('sample.repository.DB_SESSION')
    def test_update_image_with_generated_values_adds_image_to_db(self, mock_session):
        expected_larvae_count = 25
        expected_locations = [123, 345]
        crate_weight = 10
        image_weight = 10
        values = {"larvae_count": expected_larvae_count, "larvae_locations": expected_locations}
        test_image = Mock()
        test_image.weight = image_weight

        update_image_with_generated_values(mock_session, test_image, values, crate_weight)

        assert mock_session.add.call_count == 1
        assert mock_session.commit.call_count == 1

        actual_image = mock_session.add.call_args[0][0]

        assert actual_image.larvae_locations == expected_locations
        assert actual_image.ai_larvae_locations == expected_locations

        # Asserting this since the value is less than 0.000001
        assert actual_image.weight == image_weight
        assert actual_image.inferred_crate_count == round(crate_weight * expected_larvae_count / image_weight)

    @patch('sample.repository.DB_SESSION')
    def test_update_image_with_generated_values_rollbacks_if_error(self, mock_session):
        expected_larvae_count = 25
        expected_locations = [123, 345]
        crate_weight = 10
        image_weight = 10
        values = {"larvae_count": expected_larvae_count, "larvae_locations": expected_locations}
        test_image = Mock()
        test_image.weight = image_weight
        mock_session.commit.side_effect = [SQLAlchemyError]

        update_image_with_generated_values(mock_session, test_image, values, crate_weight)

        assert mock_session.add.call_count == 1
        assert mock_session.commit.call_count == 1
        assert mock_session.rollback.call_count == 1

    @patch('sample.repository.DB_SESSION')
    def test_update_average_larvae_for_sample_with_average_sets_rounded(self, mock_session):
        test_sample = Sample()
        mock_query_result = Mock()
        mock_session.exec.return_value = mock_query_result
        expected_avg_larvae = 31.2

        mock_query_result.first.return_value = expected_avg_larvae

        update_average_larvae_for_sample(mock_session, test_sample)

        assert mock_session.add.call_count == 1
        assert mock_session.commit.call_count == 1
        actual_sample = mock_session.add.call_args[0][0]

        assert actual_sample.avg_ai_larvae_count == round(expected_avg_larvae)

    @patch('sample.repository.DB_SESSION')
    def test_update_average_larvae_for_sample_sets_none_if_missing(self, mock_session):
        test_sample = Sample()
        mock_query_result = Mock()
        mock_session.exec.return_value = mock_query_result
        expected_avg_larvae = None

        mock_query_result.first.return_value = expected_avg_larvae

        update_average_larvae_for_sample(mock_session, test_sample)

        assert mock_session.add.call_count == 1
        assert mock_session.commit.call_count == 1
        actual_sample = mock_session.add.call_args[0][0]

        assert actual_sample.avg_ai_larvae_count is None

    @patch('sample.repository.DB_SESSION')
    def test_update_average_larvae_for_sample_rollback_if_add_fails(self, mock_session):
        test_sample = Sample()
        mock_query_result = Mock()
        mock_session.exec.return_value = mock_query_result
        mock_session.commit.side_effect = [SQLAlchemyError]
        expected_avg_larvae = 31.5

        mock_query_result.first.return_value = expected_avg_larvae

        update_average_larvae_for_sample(mock_session, test_sample)

        assert mock_session.add.call_count == 1
        assert mock_session.commit.call_count == 1
        assert mock_session.rollback.call_count == 1
        actual_sample = mock_session.add.call_args[0][0]

        assert actual_sample == test_sample

    @patch('sample.repository.store_file_to_normalized_path')
    def test_generate_sample_images_adds_appropriate_values(self, mock_store_file_to_normalized_path):
        mock_first_file = Mock()
        mock_second_file = Mock()
        mock_first_file.filename = "first_file_original_name"
        mock_second_file.filename = "second_file_original_name"

        first_file_data = {"weight": 1, "name": "first_file_original_name"}
        second_file_data = {"weight": 2, "name": "second_file_original_name"}
        test_sample = Mock()
        body = {"images": [first_file_data, second_file_data]}

        first_filepath_returned = Mock()
        first_filepath_returned.stem.return_value = "first_file_filepath"
        second_filepath_returned = Mock()
        second_filepath_returned.stem.return_value = "second_file_filepath"

        expected_file_paths_returned = [first_filepath_returned, second_filepath_returned]
        mock_store_file_to_normalized_path.side_effect = expected_file_paths_returned
        expected_files = [mock_first_file, mock_second_file]

        result = generate_sample_images(expected_files, body, test_sample)

        assert mock_store_file_to_normalized_path.call_count == 2

        for idx in range(len(result)):
            actual_image = result[idx]
            expected_file_data = body["images"][idx]
            expected_file_path = expected_file_paths_returned[idx]
            expected_file = expected_files[idx]

            assert actual_image.location == str(expected_file_path)
            assert actual_image.id is not None
            assert actual_image.url == f"/{actual_image.id}"
            assert actual_image.original_name == expected_file.filename
            assert actual_image.weight == expected_file_data["weight"]
            assert actual_image.valid is True

    def test_generate_sample_images_with_unexpected_type_returns_empty_list(self):
        mock_first_file = Mock()
        mock_second_file = Mock()
        mock_first_file.filename = "first_file_original_name"
        mock_second_file.filename = "second_file_original_name"

        first_file_data = {"weight": 1, "name": "first_file_original_name"}
        test_sample = Mock()
        body = {"images": first_file_data}

        result = generate_sample_images([mock_first_file, mock_second_file], body, test_sample)

        assert len(result) == 0

    def test_generate_sample_images_with_none_files_returns_empty_list(self):
        test_sample = Mock()
        body = {"images": {}}

        result = generate_sample_images(None, body, test_sample)

        assert len(result) == 0

    def test_generate_sample_images_with_no_files_returns_empty_list(self):
        test_sample = Mock()
        body = {"images": {}}

        result = generate_sample_images([], body, test_sample)

        assert len(result) == 0

    def test_generate_mqtt_image_payloads(self):
        test_image_one = Mock()
        test_image_one.location = "imageonepath"
        test_image_one.id = "imageoneid"
        test_image_two = Mock()
        test_image_two.location = "imagetwopath"
        test_image_two.id = "imagetwoid"
        test_sample_id = "test"
        test_images = [test_image_one, test_image_two]

        result = generate_mqtt_image_payloads(test_images, test_sample_id)

        for idx in range(len(result)):
            result_mqtt_payload = result[idx]
            expected_image_in_payload = test_images[idx]

            expected_mqtt_payload = {
                "location": str(expected_image_in_payload.location),
                "sample_id": str(test_sample_id),
                "image_id": str(expected_image_in_payload.id),
                "last_image": bool(idx == len(result) - 1),
            }

            assert result_mqtt_payload == expected_mqtt_payload
