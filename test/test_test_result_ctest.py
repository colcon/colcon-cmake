# Copyright 2026 body-cmd
# Licensed under the Apache License, Version 2.0

from unittest.mock import patch

from colcon_cmake.test_result.ctest import CtestTestResult


def _write_valid_ctest_result(basepath, pkg_name):
    xml_dir = basepath / pkg_name / 'Testing' / '20260101-0000'
    xml_dir.mkdir(parents=True)
    tag_file = basepath / pkg_name / 'Testing' / 'TAG'
    tag_file.write_text('20260101-0000\n')
    xml_path = xml_dir / 'Test.xml'
    xml_path.write_text(
        '<Site>'
        '<Testing>'
        '<Test Status="passed"><Name>ok_test</Name></Test>'
        '</Testing>'
        '</Site>'
    )
    return tag_file, xml_path


def test_empty_tag_file_is_skipped(tmp_path):
    empty_testing = tmp_path / 'empty_pkg' / 'Testing'
    empty_testing.mkdir(parents=True)
    empty_tag = empty_testing / 'TAG'
    empty_tag.write_text('')

    valid_tag, valid_xml = _write_valid_ctest_result(tmp_path, 'valid_pkg')

    files = set()
    ext = CtestTestResult()
    with patch('colcon_cmake.test_result.ctest.logger.warning') as warning:
        results = ext.get_test_results(
            tmp_path, collect_details=False, files=files)

    assert len(results) == 1
    result = next(iter(results))
    assert result.path == str(valid_xml)
    assert result.test_count == 1
    assert result.failure_count == 0
    assert result.error_count == 0
    assert result.skipped_count == 0
    assert files == {str(empty_tag), str(valid_tag), str(valid_xml)}
    warning.assert_called_once()
    assert 'TAG file is empty' in warning.call_args[0][0]


def test_whitespace_only_tag_file_is_skipped(tmp_path):
    empty_testing = tmp_path / 'blank_pkg' / 'Testing'
    empty_testing.mkdir(parents=True)
    blank_tag = empty_testing / 'TAG'
    blank_tag.write_text('   \n')

    ext = CtestTestResult()
    with patch('colcon_cmake.test_result.ctest.logger.warning') as warning:
        results = ext.get_test_results(tmp_path, collect_details=False)

    assert len(results) == 0
    warning.assert_called_once()
    assert 'TAG file is empty' in warning.call_args[0][0]


def test_malformed_xml_file_is_skipped(tmp_path):
    bad_xml_dir = tmp_path / 'bad_pkg' / 'Testing' / '20260101-0000'
    bad_xml_dir.mkdir(parents=True)
    bad_tag = tmp_path / 'bad_pkg' / 'Testing' / 'TAG'
    bad_tag.write_text('20260101-0000\n')
    bad_xml = bad_xml_dir / 'Test.xml'
    bad_xml.write_text('<Site><Testing><Test Status="passed"')

    valid_tag, valid_xml = _write_valid_ctest_result(tmp_path, 'valid_pkg')

    files = set()
    ext = CtestTestResult()
    with patch('colcon_cmake.test_result.ctest.logger.warning') as warning:
        results = ext.get_test_results(
            tmp_path, collect_details=False, files=files)

    assert len(results) == 1
    result = next(iter(results))
    assert result.path == str(valid_xml)
    assert result.test_count == 1
    assert files == {str(bad_tag), str(valid_tag), str(valid_xml)}
    assert str(bad_xml) not in files
    warning.assert_called_once()
    assert 'failed to parse XML file' in warning.call_args[0][0]


def test_empty_xml_file_is_skipped(tmp_path):
    empty_xml_dir = tmp_path / 'empty_xml_pkg' / 'Testing' / '20260101-0000'
    empty_xml_dir.mkdir(parents=True)
    (tmp_path / 'empty_xml_pkg' / 'Testing' / 'TAG').write_text(
        '20260101-0000\n')
    (empty_xml_dir / 'Test.xml').write_text('')

    ext = CtestTestResult()
    with patch('colcon_cmake.test_result.ctest.logger.warning') as warning:
        results = ext.get_test_results(tmp_path, collect_details=False)

    assert len(results) == 0
    warning.assert_called_once()
    assert 'failed to parse XML file' in warning.call_args[0][0]
