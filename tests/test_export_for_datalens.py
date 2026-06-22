import pandas as pd

from scripts.export_for_datalens import assign_score_deciles, find_first_column


def test_assign_score_deciles_handles_small_sample() -> None:
    scores = pd.Series([0.2, 0.9, 0.1, 0.5, 0.7])

    deciles = assign_score_deciles(scores)

    assert deciles.loc[1] == 10
    assert deciles.loc[2] == 1
    assert set(deciles).issubset(set(range(1, 11)))


def test_assign_score_deciles_handles_one_row() -> None:
    deciles = assign_score_deciles(pd.Series([0.42]))

    assert deciles.iloc[0] == 10


def test_find_first_column_uses_candidate_order() -> None:
    data = pd.DataFrame(
        {
            "prediction_score": [0.1],
            "purchase_probability": [0.2],
        }
    )

    assert (
        find_first_column(data, ["score", "prediction_score", "purchase_probability"])
        == "prediction_score"
    )
