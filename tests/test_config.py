import pytest
from saar.config import RuntimeConfig

def test_default_config_loads():
    cfg = RuntimeConfig.load("config/default.toml")
    assert cfg.profile.value == "BALANCED"
    assert cfg.models["general"] == "qwen2.5vl:3b"

def test_offline_mode_rejects_remote_endpoint(tmp_path):
    path = tmp_path/"config.toml"
    path.write_text('[runtime]\noffline_only = true\n[models]\nollama_url = "https://example.com"\n')
    cfg = RuntimeConfig.load(path)
    with pytest.raises(ValueError):
        _ = cfg.ollama_url
