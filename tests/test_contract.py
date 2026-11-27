from core import config, contract, pipeline
from core.contract import Query, Result
from core.mock import run


def test_mock_returns_result():
    result = run(Query(text="hello"))
    assert isinstance(result, Result)
    assert result.answer
    assert not result.error


def test_get_runner_respects_use_mock(monkeypatch):
    monkeypatch.setattr(config, "USE_MOCK", True)
    assert contract.get_runner().__module__ == "core.mock"
    monkeypatch.setattr(config, "USE_MOCK", False)
    assert contract.get_runner().__module__ == "core.pipeline"
    assert contract.get_runner(mock=True).__module__ == "core.mock"


def test_pipeline_passes_model_and_prompts(monkeypatch):
    seen = {}

    def fake_ask(prompt, system, model):
        seen.update(prompt=prompt, system=system, model=model)
        return "answer"

    monkeypatch.setattr(pipeline.llm, "ask", fake_ask)
    result = pipeline.run(Query(text="hi", options={"model": "x/y"}))
    assert result.answer == "answer" and not result.error
    assert "hi" in seen["prompt"] and seen["system"] and seen["model"] == "x/y"


def test_pipeline_returns_error_instead_of_raising(monkeypatch):
    def boom(**_):
        raise RuntimeError("no key")

    monkeypatch.setattr(pipeline.llm, "ask", boom)
    result = pipeline.run(Query(text="hi"))
    assert "no key" in result.error
