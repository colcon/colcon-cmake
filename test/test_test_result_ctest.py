# Copyright 2026 body-cmd
# Licensed under the Apache License, Version 2.0

from unittest.mock import patch

from colcon_cmake.test_result.ctest import CtestTestResult


def _write_test_xml(basepath, xml_content, run_name='20260101-0000'):
    testing_dir = basepath / 'Testing'
    run_dir = testing_dir / run_name
    run_dir.mkdir(parents=True)
    tag_file = testing_dir / 'TAG'
    tag_file.write_text(f'{run_name}\n')
    xml_path = run_dir / 'Test.xml'
    xml_path.write_text(xml_content)
    return tag_file, xml_path


def test_ctest_missing_status_skips_only_malformed_entry(tmp_path):
    xml_content = """\
<?xml version="1.0"?>
<Site>
  <Testing>
    <Test Status="passed"><Name>test_one</Name></Test>
    <Test><Name>test_missing_status</Name></Test>
    <Test Status="failed">
      <Name>test_three</Name>
      <Results>
        <Measurement>
          <Value>assertion failed</Value>
        </Measurement>
      </Results>
    </Test>
  </Testing>
</Site>
"""
    tag_file, xml_path = _write_test_xml(tmp_path, xml_content)
    extension = CtestTestResult()
    files = set()

    with patch('colcon_cmake.test_result.ctest.logger.warning') as warning:
        results = extension.get_test_results(
            tmp_path, collect_details=True, files=files)

    warning.assert_called_once()
    assert str(xml_path) in warning.call_args[0][0]
    assert files == {str(tag_file), str(xml_path)}
    assert len(results) == 1
    result = next(iter(results))
    assert result.path == str(xml_path)
    assert result.test_count == 2
    assert result.error_count == 0
    assert result.failure_count == 1
    assert result.skipped_count == 0
    assert result.details == [
        'test_three\n<<< failure message\n  assertion failed\n>>>'
    ]


def test_ctest_missing_status_without_details(tmp_path):
    xml_content = """\
<?xml version="1.0"?>
<Site>
  <Testing>
    <Test><Name>test_missing_status</Name></Test>
    <Test Status="passed"><Name>test_pass</Name></Test>
    <Test Status="notrun"><Name>test_skip</Name></Test>
    <Test Status="timeout"><Name>test_error</Name></Test>
    <Test Status="failed"><Name>test_fail</Name></Test>
    <ElapsedMinutes>0.1</ElapsedMinutes>
  </Testing>
</Site>
"""
    _write_test_xml(tmp_path, xml_content)
    extension = CtestTestResult()

    with patch('colcon_cmake.test_result.ctest.logger.warning') as warning:
        results = extension.get_test_results(
            tmp_path, collect_details=False)

    warning.assert_called_once()
    assert len(results) == 1
    result = next(iter(results))
    assert result.test_count == 4
    assert result.error_count == 1
    assert result.failure_count == 1
    assert result.skipped_count == 1
    assert result.details == []


def test_ctest_all_entries_missing_status(tmp_path):
    xml_content = """\
<?xml version="1.0"?>
<Site>
  <Testing>
    <Test><Name>test_missing_one</Name></Test>
    <Test><Name>test_missing_two</Name></Test>
  </Testing>
</Site>
"""
    _write_test_xml(tmp_path, xml_content)
    extension = CtestTestResult()

    with patch('colcon_cmake.test_result.ctest.logger.warning') as warning:
        results = extension.get_test_results(
            tmp_path, collect_details=False)

    assert warning.call_count == 2
    assert len(results) == 1
    result = next(iter(results))
    assert result.test_count == 0
    assert result.error_count == 0
    assert result.failure_count == 0
    assert result.skipped_count == 0
