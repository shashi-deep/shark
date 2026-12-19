import numpy as np
import pytest
from sharks import DataFrame, read_csv


def test_values_keep_feature_order():
    frame = DataFrame({"b": np.array([3, 4]), "a": np.array([1, 2])})
    assert frame.values.tolist() == [[3, 1], [4, 2]]


def test_empty_frame_dimensions():
    frame = DataFrame({})
    assert frame.shape == frame.values.shape == (0, 0)

