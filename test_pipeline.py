from src import generate_sample_data, pipeline


def test_pipeline_end_to_end(tmp_path):
    raw = tmp_path / "raw.csv"
    generate_sample_data.generate(200).to_csv(raw, index=False)
    out = tmp_path / "clean.csv"
    df = pipeline.run(raw, out, tmp_path / "report.json")
    assert out.exists()
    assert not df.duplicated().any()
    assert "name" not in df.columns
    assert df["gender"].isin(["Male", "Female", "Other", "Unknown"]).all()
