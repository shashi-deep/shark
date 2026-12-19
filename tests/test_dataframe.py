import numpy as np
import pytest
from sharks import DataFrame, read_csv


def test_values_keep_feature_order():
    frame = DataFrame({"b": np.array([3, 4]), "a": np.array([1, 2])})
    assert frame.values.tolist() == [[3, 1], [4, 2]]


def test_empty_frame_dimensions():
    frame = DataFrame({})
    assert frame.shape == frame.values.shape == (0, 0)


def test_tail_zero():
    frame = DataFrame({"a": np.arange(3)})
    assert frame.tail(0).shape == (0, 1)
    assert frame.tail(2).values.tolist() == [[1], [2]]


def test_copy_isolates_string_columns():
    frame = DataFrame({"label": np.array(["a", "b"])})
    clone = frame.copy()
    frame._data["label"][0] = "updated"
    assert clone.values[0, 0] == "a"


def test_sample_size():
    frame = DataFrame({"x": np.arange(5)})
    assert frame.sample().shape == (1, 1)
    with pytest.raises(ValueError):
        frame.sample(n=2, frac=.2)


def test_zero_seed_is_repeatable():
    frame = DataFrame({"x": np.arange(25)})
    assert frame.sample(8, seed=0).values.tolist() == frame.sample(8, seed=0).values.tolist()


def test_csv(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text('label,x\n"a,b",2\n', encoding="utf-8-sig")
    assert read_csv(path).values.tolist() == [["a,b", 2]]
    path.write_text("x,y\n1\n")
    with pytest.raises(ValueError, match="line 2"):
        read_csv(path)


def test_unsigned_dtype():
    frame = DataFrame({"id": np.array([1], dtype="uint32")})
    assert frame.dtypes.values.tolist() == [["id", "uint32"]]


def test_feature_matrix():
    frame = DataFrame({"a": np.arange(3), "b": np.arange(3, 6), "tag": np.array(list("abc"))})
    assert frame.to_features(["b", "a"]).tolist() == [[3, 0], [4, 1], [5, 2]]
    with pytest.raises(TypeError, match="tag"):
        frame.to_features(["tag"])



def test_notebook_display_escapes_labels_and_data():
    frame = DataFrame({"A&B": np.array(["x < y"] * 21)})
    html = frame._repr_html_()
    assert "A&amp;B" in html
    assert html.count("x &lt; y") == 20
    assert "<td>...</td>" in html


def test_rename_preserves_columns_on_collision():
    frame = DataFrame({"x": np.arange(2), "y": np.arange(2)})
    with pytest.raises(ValueError, match="unique"):
        frame.rename({"x": "y"})
    assert frame.columns == ["x", "y"]


def test_lagged_changes():
    frame = DataFrame({"v": np.array([2, 4, 8])})
    np.testing.assert_allclose(frame.diff().values[:, 0], [np.nan, 2, 4])
    np.testing.assert_allclose(frame.pct_change().values[:, 0], [np.nan, 1, 1])


def test_strip_whitespace():
    frame = DataFrame({"label": np.array(["  A  "])})
    assert frame.str.strip("label").values.item() == "A"


def test_encoded_strings_can_be_counted():
    frame = DataFrame({"x": np.array(["abc"])})
    assert frame.str.encode("x").count().values.item() == 1


def test_object_missing_values():
    frame = DataFrame({"x": np.array(["ok", np.nan, None], dtype=object)})
    assert frame.isna().values[:, 0].tolist() == [False, True, True]


def test_frequency_name_collision():
    frame = DataFrame({"count": np.array([7, 7, 1])})
    result = frame.value_counts()
    assert result.columns == ["count", "frequency"]
    assert result.values.tolist() == [[7, 2], [1, 1]]


def test_numpy_scalar_positions():
    frame = DataFrame({"x": np.arange(2)})
    assert frame[np.int64(1), np.int32(0)].values.item() == 1


def test_reverse_named_slice():
    frame = DataFrame({name: np.arange(2) for name in "abc"})
    assert frame[:, "c":"a":-1].columns == ["c", "b", "a"]


def test_csv_text_stream_stays_open():
    from io import StringIO
    source = StringIO("x,y\n1,3\n")
    assert read_csv(source).values.tolist() == [[1, 3]]
    assert not source.closed


def test_finite_feature_validation():
    frame = DataFrame({"x": np.array([np.inf])})
    with pytest.raises(ValueError, match="Feature 'x'"):
        frame.to_features(["x"], require_finite=True)
    assert np.isinf(frame.to_features(["x"])).all()
