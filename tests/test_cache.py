from saar.cache import ModelCacheIndex

def test_lru_index_is_bounded(tmp_path):
    cache = ModelCacheIndex(tmp_path/"cache.db", max_entries=2)
    cache.touch("alpha")
    cache.touch("beta")
    evicted = cache.touch("gamma")
    assert evicted == ["alpha"]
    assert [x["model"] for x in cache.stats()] == ["gamma", "beta"]
