import collections
import tempfile
import unittest
import uuid
from pathlib import Path

from mytk import *

try:
    import pandas  # noqa: F401
    _has_pandas = True
except ImportError:
    _has_pandas = False


class TestTabularDataSource(unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.delegate_function_called = False

    def source_data_changed(self, records):
        self.delegate_function_called = True

    def test_init(self):
        t = TabularData(delegate=self)
        self.assertIsNotNone(t)

    def test_empty(self):
        t = TabularData(delegate=self)
        self.assertEqual(t.record_count, 0)
        self.assertFalse(self.delegate_function_called)

    def test_add_records(self):
        t = TabularData(delegate=self)
        t.append_record({"a": 1})
        self.assertEqual(t.record_count, 1)
        self.assertTrue(self.delegate_function_called)

    def test_insert_record(self):
        t = TabularData(delegate=self)
        record = t.insert_record(0, {"a": 1})
        self.assertEqual(t.record_count, 1)
        self.assertTrue(self.delegate_function_called)

    def test_insert_records(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1})
        t.insert_record(1, {"a": 2})
        self.assertEqual(t.record_count, 2)
        self.assertEqual(t.records[0]["a"], 1)
        self.assertEqual(t.records[1]["a"], 2)
        self.assertTrue(self.delegate_function_called)

    def test_get_records(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1})
        t.insert_record(1, {"a": 2})
        self.assertEqual(t.element(1, "a"), 2)

    def test_get_records_with_index(self):
        t = TabularData(delegate=self)
        values0 = t.insert_record(0, {"a": 1})
        values1 = t.insert_record(1, {"a": 2})
        values2 = t.record(0)
        self.assertEqual(values0, values2)
        values2 = t.record(1)
        self.assertEqual(values1, values2)

    def test_get_records_with_uuid(self):
        t = TabularData(delegate=self)
        values1 = t.insert_record(0, {"a": 1})
        values1 = t.insert_record(1, {"a": 2})
        uuid = values1.get("__uuid")
        self.assertIsNotNone(uuid)
        values2 = t.record(uuid)
        self.assertEqual(values1, values2)

    def test_remove_field(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1, "b": 2})
        t.remove_field("a")
        self.assertFalse("a" in t.record_fields())

    def test_remove_field_exception(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1, "b": 2})
        with self.assertRaises(Exception):
            t.remove_field("c")

    def test_delete_record(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1})
        t.insert_record(1, {"a": 2})
        t.remove_record(0)
        self.assertEqual(t.element(0, "a"), 2)
        self.assertTrue(self.delegate_function_called)

    def test_update_record(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1})
        t.insert_record(1, {"a": 2})
        t.update_record(0, {"a": 3})
        self.assertEqual(t.element(0, "a"), 3)
        self.assertTrue(self.delegate_function_called)

    def test_update_field(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1})
        t.insert_record(1, {"a": 2})
        t.update_field("a", [3, 4])
        self.assertEqual(t.element(0, "a"), 3)
        self.assertEqual(t.element(1, "a"), 4)
        self.assertTrue(self.delegate_function_called)

    def test_fields(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1, "b": 2})
        t.insert_record(1, {"a": 2, "b": 4})
        fields = t.record_fields()
        self.assertEqual(fields, ["a", "b"])
        self.assertTrue(self.delegate_function_called)

    def test_uuid(self):
        t = TabularData(delegate=self)
        record = t.insert_record(0, {"a": 1, "b": 2})
        t.insert_record(1, {"a": 2, "b": 4})
        self.assertIsNotNone(record.get("__uuid"))
        self.assertTrue(isinstance(record["__uuid"], str))

        self.assertTrue(self.delegate_function_called)

    def test_delete_record_by_uuid(self):
        t = TabularData(delegate=self)
        _ = t.insert_record(0, {"a": 1})
        record = t.insert_record(1, {"a": 2})
        t.remove_record(record["__uuid"])
        self.assertEqual(t.record_count, 1)
        self.assertTrue(self.delegate_function_called)

    def test_update_record_by_uuid(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1})
        record = t.insert_record(1, {"a": 2})
        uuid = record["__uuid"]
        t.update_record(uuid, {"a": 3})
        self.assertEqual(t.element(uuid, "a"), 3)
        self.assertTrue(self.delegate_function_called)

    def test_save_and_load_json(self):
        filepath = Path(tempfile.gettempdir()) / "test_tabulardata_save_load.json"
        t = TabularData(delegate=self)
        _ = t.insert_record(0, {"a": 1})
        _ = t.insert_record(1, {"a": 2})
        t.save(filepath)
        self.assertTrue(Path(filepath).exists())
        self.assertTrue(self.delegate_function_called)

        t2 = TabularData(delegate=self)
        t2.load(filepath)
        self.assertEqual(t2.element(0, "a"), 1)
        self.assertEqual(t2.element(1, "a"), 2)

        Path(filepath).unlink()

    def test_rename_field(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1})
        t.insert_record(1, {"a": 2})
        t.rename_field("a", "b")
        self.assertEqual(t.records[0]["b"], 1)
        self.assertEqual(t.records[1]["b"], 2)
        self.assertTrue(self.delegate_function_called)

    def test_rename_field_error(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1, "b": 1})
        with self.assertRaises(RuntimeError):
            t.rename_field("a", "b")

    def test_insert_with_disabled_source_data_changed(self):
        t = TabularData(delegate=self)
        t.disable_change_calls()
        record = t.insert_record(1, {"a": 2})
        self.assertFalse(self.delegate_function_called)
        t.enable_change_calls()
        self.assertTrue(self.delegate_function_called)

    def test_array_as_parameter_error(self):
        t = TabularData(delegate=self)
        with self.assertRaises(RuntimeError):
            t.insert_record(0, [1])
        with self.assertRaises(RuntimeError):
            t.append_record([1])
        with self.assertRaises(RuntimeError):
            t.update_record(0, [1])

    def test_delegate_does_not_implement_source_data_changed(self):
        class Dummy:
            pass

        t = TabularData(delegate=Dummy())
        record = t.insert_record(1, {"a": 2})

    def test_save_data_exists_json(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1, "b": 2})
        t.insert_record(1, {"a": 2, "c": 3})

        temp_filepath = Path(tempfile.gettempdir()) / "test_tabulardata_exists.json"
        t.save(temp_filepath)
        self.assertTrue(temp_filepath.exists())

        # Verify records are intact after save (no __uuid destruction)
        self.assertEqual(t.record_count, 2)
        self.assertIn("__uuid", t.records[0])
        self.assertEqual(t.element(0, "a"), 1)

        temp_filepath.unlink()
        self.assertFalse(temp_filepath.exists())

    def test_load_saved_data_json(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1, "b": 2})
        t.insert_record(1, {"a": 2, "b": 3})

        pre_records = t.records

        temp_filepath = Path(tempfile.gettempdir()) / "test_tabulardata_load.json"
        t.save(temp_filepath)

        t2 = TabularData(delegate=self)
        t2.load(temp_filepath)
        post_records = t2.records

        for field_name in ["a", "b"]:
            for i in range(len(t.records)):
                self.assertEqual(
                    pre_records[i][field_name], post_records[i][field_name]
                )

        temp_filepath.unlink()
        self.assertFalse(temp_filepath.exists())

    @unittest.skipUnless(_has_pandas, "pandas not available")
    def test_load_saved_data_xlsx(self):
        t = TabularData(delegate=self)
        fixture = Path(__file__).parent / "example.xlsx"
        df = t.load_dataframe_from_tabular_data(fixture, header_row=0)
        # a b c
        # 1 2 3
        # 4 5 6
        t.set_records_from_dataframe(df)

    @unittest.skipUnless(_has_pandas, "pandas not available")
    def test_load_saved_data_csv(self):
        t = TabularData(delegate=self)
        expected_records = [{"a": 1, "b": 2, "c": 3}, {"a": 4, "b": 5, "c": 6}]
        fixture = Path(__file__).parent / "example.csv"
        df = t.load_dataframe_from_tabular_data(fixture, header_row=0)

        t.set_records_from_dataframe(df)

        fields = t.record_fields(internal=False)
        records = [{key: record[key] for key in fields} for record in t.records]
        self.assertEqual(records, expected_records)

    def test_required_fields_ok(self):
        t = TabularData(required_fields=["a", "b"])
        record = t.append_record({"a": 1, "b": 2})

    def test_required_fields_do_not_grow_on_repeated_appends(self):
        t = TabularData(required_fields=["a", "b"])
        original_length = len(t.required_fields)
        for _ in range(5):
            t.append_record({"a": 1, "b": 2})
        self.assertEqual(len(t.required_fields), original_length)

    def test_missing_fields(self):
        t = TabularData(required_fields=["a", "b"])
        t.error_on_missing_field = True
        with self.assertRaises(TabularData.MissingFieldError):
            record = t.append_record({"a": 1})

    def test_too_many_fields(self):
        t = TabularData(required_fields=["a", "b"])
        t.error_on_extra_field = True
        with self.assertRaises(TabularData.ExtraFieldError):
            record = t.append_record({"a": 1, "b": 1, "c": 1})

    def test_include_uuid_field(self):
        t = TabularData(required_fields=["a", "b"])
        record = t.append_record({"__uuid": uuid.uuid4(), "a": 1, "b": 1})

    def test_uuid_field_proper_type(self):
        t = TabularData(required_fields=["a", "b"])
        record = t.append_record({"__uuid": uuid.uuid4(), "a": 1, "b": 1})
        self.assertIsInstance(record["__uuid"], str)

    def test_insert_record_as_child(self):
        t = TabularData(delegate=self)
        record = t.insert_record(pid=None, index=0, values={"a": 1})
        record = t.insert_record(pid=record["__uuid"], index=0, values={"b": 1})
        self.assertEqual(t.record_count, 2)
        self.assertTrue(self.delegate_function_called)

    def test_get_children(self):
        t = TabularData(delegate=self)
        parent = t.insert_record(pid=None, index=0, values={"a": 1})
        child1 = t.insert_record(pid=parent["__uuid"], index=0, values={"b": 1})
        child2 = t.insert_record(pid=parent["__uuid"], index=0, values={"c": 1})
        child3 = t.insert_record(pid=parent["__uuid"], index=0, values={"d": 1})
        self.assertTrue(child1 in t.record_childs(parent["__uuid"]))
        self.assertTrue(child2 in t.record_childs(parent["__uuid"]))
        self.assertTrue(child3 in t.record_childs(parent["__uuid"]))

    def test_normalize_record(self):
        t = TabularData(required_fields=["a", "b"])
        record = t._normalize_record({})
        self.assertIn("a", record)
        self.assertIn("b", record)
        self.assertIn("__uuid", record)
        self.assertIn("__puuid", record)

    def test_sort_records(self):
        t = TabularData(delegate=self)
        t.insert_record(0, {"a": 1, "b": 2})
        t.insert_record(1, {"a": 2, "b": 4})
        t.insert_record(1, {"a": 3, "b": 3})
        t.insert_record(1, {"a": 4, "b": 1})
        t.insert_record(1, {"a": 5, "b": 5})

        uuids = t.sorted_records_uuids("b")
        b_values = [t.record(uid)["b"] for uid in uuids]
        self.assertEqual(b_values, sorted(b_values))

    def test_namedtuple_Record(self):
        t = TabularData(delegate=self, required_fields=['name','size'])
        t.insert_record(0, {"name": 1, "size": 2})
        Record = t.default_namedtuple_type()
        self.assertIn("name", Record._fields)
        self.assertIn("size", Record._fields)
        tuples = t.records_as_namedtuples()
        self.assertEqual(len(tuples), 1)
        self.assertEqual(tuples[0].name, 1)
        self.assertEqual(tuples[0].size, 2)


class TestTabularDataFieldProperties(unittest.TestCase):
    def test_get_field_property(self):
        t = TabularData()
        t.update_field_properties("score", {"type": float, "format_string": "{0:.2f}"})
        self.assertEqual(t.get_field_property("score", "type"), float)
        self.assertEqual(t.get_field_property("score", "format_string"), "{0:.2f}")

    def test_update_field_properties_merges(self):
        t = TabularData()
        t.update_field_properties("score", {"type": float})
        t.update_field_properties("score", {"format_string": "{0:.2f}"})
        self.assertEqual(t.get_field_property("score", "type"), float)
        self.assertEqual(t.get_field_property("score", "format_string"), "{0:.2f}")

    def test_field_type_conversion_on_insert(self):
        # Type conversion in _normalize_record uses record_fields() which
        # iterates existing records — so a seed record is needed first.
        t = TabularData(required_fields=["score"])
        t.update_field_properties("score", {"type": float})
        t.append_record({"score": 0.0})  # seed so record_fields() is non-empty
        record = t.append_record({"score": "3.14"})
        self.assertAlmostEqual(record["score"], 3.14)

    def test_field_type_conversion_error_sets_none(self):
        t = TabularData(required_fields=["score"])
        t.update_field_properties("score", {"type": float})
        t.append_record({"score": 1.0})  # seed a record so record_fields() is non-empty
        record = t.append_record({"score": "notanumber"})
        self.assertIsNone(record["score"])


class TestTabularDataRecordOps(unittest.TestCase):
    def test_remove_all_records(self):
        t = TabularData()
        t.append_record({"a": 1})
        t.append_record({"a": 2})
        t.append_record({"a": 3})
        self.assertEqual(t.record_count, 3)
        t.remove_all_records()
        self.assertEqual(t.record_count, 0)

    def test_empty_record_has_uuid_and_puuid(self):
        t = TabularData()
        r = t.empty_record()
        self.assertIn("__uuid", r)
        self.assertIn("__puuid", r)

    def test_empty_record_fills_required_fields(self):
        t = TabularData(required_fields=["a", "b"])
        r = t.empty_record()
        self.assertIn("a", r)
        self.assertIn("b", r)
        self.assertEqual(r["a"], "")
        self.assertEqual(r["b"], "")

    def test_new_record_with_parent(self):
        t = TabularData()
        parent = t.append_record({"x": 1})
        child = t.new_record({"x": 2}, pid=parent["__uuid"])
        self.assertEqual(child["__puuid"], parent["__uuid"])

    def test_new_record_without_parent(self):
        t = TabularData()
        record = t.new_record({"x": 1})
        self.assertIsNone(record["__puuid"])

    def test_records_as_namedtuples_default_type(self):
        t = TabularData(required_fields=["name", "size"])
        t.append_record({"name": "Alice", "size": 42})
        tuples = t.records_as_namedtuples()
        self.assertEqual(len(tuples), 1)
        self.assertEqual(tuples[0].name, "Alice")
        self.assertEqual(tuples[0].size, 42)

    def test_records_as_namedtuples_custom_type(self):
        t = TabularData(required_fields=["name", "size"])
        t.append_record({"name": "Bob", "size": 10})
        MyRecord = collections.namedtuple("MyRecord", ["name", "size", "uuid", "puuid"])
        tuples = t.records_as_namedtuples(namedtuple_type=MyRecord)
        self.assertEqual(tuples[0].name, "Bob")

    def test_record_access_by_uuid_string(self):
        t = TabularData()
        inserted = t.append_record({"a": 99})
        fetched = t.record(inserted["__uuid"])
        self.assertEqual(fetched["a"], 99)

    def test_update_record_by_uuid_string(self):
        t = TabularData()
        inserted = t.append_record({"a": 1})
        uid = inserted["__uuid"]
        t.update_record(uid, {**inserted, "a": 99})
        self.assertEqual(t.record(uid)["a"], 99)

    def test_record_depth_level_root(self):
        t = TabularData()
        parent = t.append_record({"x": 1})
        self.assertEqual(t.record_depth_level(parent["__uuid"]), 1)

    def test_record_depth_level_child(self):
        t = TabularData()
        parent = t.append_record({"x": 1})
        child = t.insert_record(None, {"x": 2}, pid=parent["__uuid"])
        self.assertEqual(t.record_depth_level(child["__uuid"]), 2)

    def test_record_depth_level_grandchild(self):
        t = TabularData()
        parent = t.append_record({"x": 1})
        child = t.insert_record(None, {"x": 2}, pid=parent["__uuid"])
        grandchild = t.insert_record(None, {"x": 3}, pid=child["__uuid"])
        self.assertEqual(t.record_depth_level(grandchild["__uuid"]), 3)

    def test_new_record_raises_on_non_dict(self):
        t = TabularData()
        with self.assertRaises(RuntimeError):
            t.new_record([1, 2, 3])

    def test_insert_child_records(self):
        t = TabularData()
        parent = t.append_record({"x": 1})
        t.insert_child_records(None, [{"x": 2}, {"x": 3}], pid=parent["__uuid"])
        self.assertEqual(t.record_count, 3)
        children = t.record_childs(parent["__uuid"])
        self.assertEqual(len(children), 2)

    def test_record_access_by_uuid_object(self):
        t = TabularData()
        inserted = t.append_record({"a": 42})
        uid_obj = uuid.UUID(inserted["__uuid"])
        fetched = t.record(uid_obj)
        self.assertEqual(fetched["a"], 42)

    def test_update_record_by_uuid_object(self):
        t = TabularData()
        inserted = t.append_record({"a": 1})
        uid_obj = uuid.UUID(inserted["__uuid"])
        t.update_record(uid_obj, {**inserted, "a": 99})
        self.assertEqual(t.record(uid_obj)["a"], 99)

    def test_sorted_records_uuids_with_filter(self):
        t = TabularData()
        r1 = t.append_record({"a": 3})
        r2 = t.append_record({"a": 1})
        r3 = t.append_record({"a": 2})
        subset = [r1["__uuid"], r3["__uuid"]]
        sorted_uuids = t.sorted_records_uuids("a", only_uuids=subset)
        self.assertEqual(len(sorted_uuids), 2)

    def test_load_tabular_data_wrapper(self):
        with self.assertRaises(TabularData.UnrecognizedFileFormatError):
            t = TabularData()
            t.load_tabular_data("/tmp/test.unknownformat")

    def test_load_unrecognized_format_raises(self):
        with self.assertRaises(TabularData.UnrecognizedFileFormatError):
            t = TabularData()
            t.load_dataframe_from_tabular_data("/tmp/test.unknownformat")


    def test_resolve_index_with_invalid_type(self):
        t = TabularData()
        t.append_record({"a": 1})
        with self.assertRaises(TypeError):
            t.record(3.14)

    def test_ordered_records_with_orphan(self):
        t = TabularData()
        t.append_record({"a": 1})
        # Manually insert an orphan record with a non-existent parent
        t.records.append({"__uuid": "orphan-uuid", "__puuid": "nonexistent-parent", "a": 2})
        ordered = t.ordered_records()
        self.assertEqual(len(ordered), 2)

    def test_init_with_tableview(self):
        class FakeTableView:
            pass
        tv = FakeTableView()
        t = TabularData(tableview=tv)
        self.assertIsNotNone(t.delegate)

    def test_remove_record_by_uuid_object(self):
        t = TabularData()
        r1 = t.append_record({"a": 1})
        r2 = t.append_record({"a": 2})
        uid_obj = uuid.UUID(r1["__uuid"])
        t.remove_record(uid_obj)
        self.assertEqual(t.record_count, 1)
        self.assertEqual(t.records[0]["a"], 2)

    def test_rename_field_old_name_missing(self):
        t = TabularData()
        t.append_record({"a": 1})
        with self.assertRaises(RuntimeError):
            t.rename_field("nonexistent", "b")

    def test_normalize_record_skips_missing_typed_field(self):
        t = TabularData()
        t.update_field_properties("score", {"type": float})
        t.append_record({"score": 1.0})  # seed so record_fields() includes "score"
        # Insert a record without "score" — should not raise KeyError
        record = t.append_record({"name": "Alice"})
        self.assertNotIn("score", record)

    def test_delegate_attribute_error_propagates(self):
        class BuggyDelegate:
            def source_data_changed(self, records):
                raise AttributeError("bug inside delegate")

        delegate = BuggyDelegate()  # prevent garbage collection
        t = TabularData(delegate=delegate)
        with self.assertRaises(AttributeError):
            t.append_record({"a": 1})

    def test_update_record_no_change_skips_notification(self):
        call_count = 0

        class CountingDelegate:
            def source_data_changed(self, records):
                nonlocal call_count
                call_count += 1

        t = TabularData(delegate=CountingDelegate())
        t.append_record({"a": 1})
        count_after_insert = call_count
        # Update with same value — should not fire notification
        t.update_record(0, {"a": 1})
        self.assertEqual(call_count, count_after_insert)

    def test_update_field_length_mismatch(self):
        t = TabularData()
        t.append_record({"a": 1})
        t.append_record({"a": 2})
        with self.assertRaises(ValueError):
            t.update_field("a", [10])  # too short
        with self.assertRaises(ValueError):
            t.update_field("a", [10, 20, 30])  # too long

    def test_update_record_partial_no_change(self):
        t = TabularData()
        t.append_record({"a": 1, "b": 2})
        # Partial update with same value for "a"
        call_count = 0
        class CountingDelegate:
            def source_data_changed(self, records):
                nonlocal call_count
                call_count += 1
        t.delegate = __import__("weakref").ref(CountingDelegate())
        # Need to keep delegate alive
        delegate = CountingDelegate()
        t.delegate = __import__("weakref").ref(delegate)
        t.update_record(0, {"a": 1})
        self.assertEqual(call_count, 0)



class TestTabularDataFromFiles(unittest.TestCase):
    def load(self, text, **kwargs):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.csv"
            path.write_text(text)
            data = TabularData()
            frame = data.load_tabular_data(path, **kwargs)
            data.set_records_from_dataframe(frame)
            return frame, data

    @unittest.skipUnless(_has_pandas, "pandas not available")
    def test_first_row_is_the_header_by_default(self):
        frame, data = self.load("name,power\nL1,2\nL2,4\n")
        self.assertEqual(list(frame.columns), ["name", "power"])
        self.assertEqual(data.record_count, 2)
        self.assertEqual(data.record(0)["name"], "L1")
        self.assertEqual(data.record(1)["power"], 4)

    @unittest.skipUnless(_has_pandas, "pandas not available")
    def test_comma_separated_values_may_contain_spaces(self):
        frame, data = self.load("name, power\nLaser 1, 2\nLaser 2, 4\n")
        self.assertEqual(list(frame.columns), ["name", "power"])
        self.assertEqual(data.record(0)["name"], "Laser 1")
        self.assertEqual(data.record(1)["power"], 4)

    @unittest.skipUnless(_has_pandas, "pandas not available")
    def test_whitespace_separated_numbers_without_header(self):
        frame, data = self.load("1.5e+03  2\n3\t4\n", header_row=None)
        self.assertEqual(frame.shape, (2, 2))
        self.assertEqual(data.record(0)["0"], 1500.0)
        self.assertEqual(data.record(1)["1"], 4)


if __name__ == "__main__":
    unittest.main()
