"""
run_vlm_merge must work when num_workers is small relative to the number of features.

Uses a fake model, so no API key or network access is needed.
"""

import base64
import io

import pandas as pd
import pytest
from langchain_core.messages import AIMessage
from PIL import Image

from spikeagent import run_vlm_merge

FEATURES = ["waveform_single", "waveform_multi", "crosscorrelograms",
            "spike_locations", "amplitude_plot", "pca_clustering"]


class FakeModel:
    def __init__(self, schema=None):
        self.schema = schema

    async def ainvoke(self, messages):
        if self.schema is None:
            return AIMessage(content="report")
        return self.schema(merge_type="merge", reasoning="fake")

    def with_structured_output(self, schema):
        return FakeModel(schema)


def _tiny_jpeg_b64():
    buf = io.BytesIO()
    Image.new("RGB", (8, 8), (255, 255, 255)).save(buf, format="jpeg")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


@pytest.mark.parametrize("num_workers", [1, 10, 17, 50])
def test_run_vlm_merge_small_num_workers(num_workers):
    groups = [[0, 1], [2, 3], [4, 5]]
    img = _tiny_jpeg_b64()
    img_df = pd.DataFrame([[img] * len(FEATURES)] * len(groups), columns=FEATURES)
    img_df.index.name = "group_id"

    results = run_vlm_merge(FakeModel(), groups, img_df, features=FEATURES,
                            num_workers=num_workers)

    assert len(results) == len(groups)
    assert results["merge_type"].tolist() == ["merge"] * len(groups)
