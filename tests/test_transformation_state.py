"""No source data. Check immutability beyond the outer dataclass."""
from dataclasses import FrozenInstanceError
import unittest
import numpy as np

from machine_learning.preprocessing.transformation_state import (
    Binding, BoundaryError, FittedState, Operation, freeze,
)


class StateTests(unittest.TestCase):
    def setUp(self):
        self.binding = Binding("example", (("source", "checksum"),), "policy", "split",
                               "digest", "v1", (("example", "token", (), "", False),),
                               (2, 1, 1))
        self.params = {"nested": [{"levels": ["red"]}]}
        self.state = FittedState(self.binding, "example", "1", {"options": [1]},
                                 self.params, 2)

    def test_frozen(self):
        with self.assertRaises(FrozenInstanceError):
            self.state.version = "changed"

    def test_no_alias(self):
        self.params["nested"][0]["levels"].append("new")
        self.assertEqual(self.state.parameters["nested"][0]["levels"], ("red",))

    def test_nested_mapping(self):
        with self.assertRaises(TypeError):
            self.state.parameters["nested"][0]["levels"] = ()

    def test_nested_sequence(self):
        with self.assertRaises(TypeError):
            self.state.config["options"][0] = 3

    def test_configuration_snapshot(self):
        options = {"values": [2]}
        op = Operation(self.binding, "demo", "1", options, sum, sum)
        options["values"].clear()
        self.assertEqual(op.config["values"], (2,))

    def test_reject_mutable_arrays_and_unknown_objects(self):
        for value in (np.arange(2), bytearray(1), object(), {"a"}, float("nan")):
            with self.assertRaises(BoundaryError):
                freeze({"value": [value]})

    def test_unfitted_or_inconsistent(self):
        for count, value, name in ((1, {}, "training"), (2, None, "training"),
                                   (2, {}, "validation")):
            with self.assertRaises(BoundaryError):
                FittedState(self.binding, "example", "1", {}, value, count, name)

    def test_invalid_operation(self):
        with self.assertRaises(BoundaryError):
            Operation(self.binding, "", "1", {}, sum, sum)

    def test_safe_representation(self):
        self.assertNotIn("red", repr(self.state))
