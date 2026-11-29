from saar.runtime import SAARRuntime
from saar.router import ModelRouter
from saar.types import ResourceSnapshot

class FakeOllama:
    def list_models(self):
        return {"text:small"}
    def generate(self, model, prompt):
        return "Python_OOP_Study_Notes"

def test_runtime_returns_proposal_without_renaming(tmp_path):
    source = tmp_path/"notes.txt"
    source.write_text("Python classes and inheritance notes.")
    runtime = SAARRuntime(
        ModelRouter({"text":"text:small"}),
        ollama=FakeOllama(),
        store=__import__("saar.store", fromlist=["RuntimeStore"]).RuntimeStore(tmp_path/"runtime.db"),
    )
    result = runtime.propose(source, "Python classes and inheritance notes.",
                             ResourceSnapshot(ram_available_mb=8000))
    assert result["proposed_name"] == "Python_OOP_Study_Notes.txt"
    assert result["requires_user_approval"] is True
    assert source.exists()
    assert not (tmp_path/"Python_OOP_Study_Notes.txt").exists()
