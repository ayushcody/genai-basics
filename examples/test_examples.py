"""Offline tests for the examples: all logic except the live API call.

Uses mocked API responses, so no key, no network, no cost:

    python test_examples.py
"""

import os
import runpy
import sys
from unittest.mock import MagicMock, patch

os.environ.setdefault("OPENAI_API_KEY", "test-dummy-key")
os.environ.setdefault("OPENAI_MODEL", "test-model")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np


def fake_embedding(text):
    """Deterministic stand-in embedding: one axis per topic."""
    if "library is open" in text or "weekends" in text:
        return [1.0, 0.0, 0.0]
    if "borrow up to 5" in text:
        return [0.0, 1.0, 0.0]
    return [0.0, 0.0, 1.0]


def fake_embed_create(model, input):
    resp = MagicMock()
    resp.data = [MagicMock(embedding=fake_embedding(t)) for t in input]
    return resp


fake_client = MagicMock()
fake_client.embeddings.create.side_effect = fake_embed_create

with patch("openai.OpenAI", return_value=fake_client):
    import simple_rag
    import structured_output
    import tool_agent


def test_chunking():
    long_text = "\n\n".join(["a" * 100] * 4)
    parts = simple_rag.chunk(long_text, max_chars=150)
    assert len(parts) == 4, parts
    assert all(len(p) <= 150 for p in parts), parts
    joined = "\n\n".join(parts)
    assert joined == long_text  # nothing lost or reordered
    assert simple_rag.chunk("b" * 300, max_chars=150) == ["b" * 300]
    assert simple_rag.chunk("") == []


def test_cosine_similarity():
    a = np.array([[1.0, 0.0]])
    b = np.array([[1.0, 0.0], [0.0, 1.0]])
    sims = simple_rag.cosine_similarity(a, b)[0]
    assert abs(sims[0] - 1.0) < 1e-6 and abs(sims[1]) < 1e-6, sims


def test_retrieve_orders_by_relevance():
    chunks = simple_rag.retrieve("When is the library open on weekends?")
    assert chunks[0].startswith("The library is open"), chunks


def test_answer_builds_grounded_prompt():
    fake_resp = MagicMock()
    fake_resp.choices = [MagicMock(message=MagicMock(content="fake answer"))]
    fake_client.chat.completions.create.return_value = fake_resp

    out = simple_rag.answer("When is the library open on weekends?")
    call = fake_client.chat.completions.create.call_args
    messages = call.kwargs["messages"]
    assert "temperature" not in call.kwargs
    assert "<chunk>" in messages[0]["content"]
    assert "The library is open" in messages[0]["content"]
    assert messages[1]["content"] == "When is the library open on weekends?"
    assert out == "fake answer"


def test_basic_chat_runs_without_temperature():
    with patch("openai.OpenAI", return_value=fake_client):
        runpy.run_path(os.path.join(os.path.dirname(__file__), "basic_chat.py"))
    assert "temperature" not in fake_client.chat.completions.create.call_args.kwargs


def test_calculate_accepts_arithmetic():
    assert tool_agent.calculate("(12 * 8) + 5") == "101"
    assert tool_agent.calculate("10 / 4") == "2.5"


def test_calculate_rejects_non_math():
    for bad in ["__import__('os').system('id')", "open('x')", "a + 1"]:
        try:
            tool_agent.calculate(bad)
        except (ValueError, SyntaxError):
            pass
        else:
            raise AssertionError(f"accepted {bad!r}")


def test_run_tool_unknown_and_error():
    assert "unknown tool" in tool_agent.run_tool("nope", {})
    assert tool_agent.run_tool("calculate", {"expression": "1+"}).startswith("error:")


def test_agent_loop_runs_tool_then_answers():
    tool_call = MagicMock()
    tool_call.id = "call_1"
    tool_call.function.name = "calculate"
    tool_call.function.arguments = '{"expression": "2+2"}'
    first = MagicMock(tool_calls=[tool_call], content=None)
    second = MagicMock(tool_calls=None, content="The answer is 4.")
    fake_client.chat.completions.create.side_effect = [
        MagicMock(choices=[MagicMock(message=first)]),
        MagicMock(choices=[MagicMock(message=second)]),
    ]
    out = tool_agent.agent_loop("what is 2+2?")
    assert out == "The answer is 4."
    sent = fake_client.chat.completions.create.call_args.kwargs["messages"]
    tool_msgs = [m for m in sent if isinstance(m, dict) and m.get("role") == "tool"]
    assert tool_msgs and tool_msgs[0]["content"] == "4"
    assert fake_client.chat.completions.create.call_args.kwargs["tools"] is tool_agent.TOOLS
    fake_client.chat.completions.create.side_effect = None


def test_structured_output_parses_schema_reply():
    fake_resp = MagicMock()
    fake_resp.choices = [MagicMock(message=MagicMock(
        content='{"name": "Priya Nair", "email": null, "phone": null, "company": null}'))]
    fake_client.chat.completions.create.return_value = fake_resp
    contact = structured_output.extract_contact("Priya Nair")
    assert contact == {"name": "Priya Nair", "email": None, "phone": None, "company": None}
    call = fake_client.chat.completions.create.call_args
    assert call.kwargs["response_format"] is structured_output.CONTACT_SCHEMA


def test_embedding_search_finds_relevant_doc():
    import embedding_search
    hits = embedding_search.search("when is the library open", top_k=1)
    assert hits == ["The library is open from 9 am to 6 pm on weekdays."]
    hits = embedding_search.search("how many books can I borrow", top_k=1)
    assert hits == ["Students can borrow up to 5 books for two weeks."]
    assert embedding_search.cosine([1, 0], [1, 0]) == 1.0
    assert embedding_search.cosine([1, 0], [0, 1]) == 0.0
    assert embedding_search.cosine([0, 0], [1, 1]) == 0.0


def test_reciprocal_rank_fusion_merges_lists():
    import embedding_search
    merged = embedding_search.reciprocal_rank_fusion([[2, 0, 1], [0, 2]])
    assert merged[:2] == [0, 2] or merged[:2] == [2, 0]
    assert set(merged) == {0, 1, 2}
    assert merged[-1] == 1


def test_retry_recovers_and_gives_up():
    import retry_with_backoff as rb
    waits = []
    state = {"n": 0}

    def flaky():
        state["n"] += 1
        if state["n"] < 3:
            raise rb.TransientError("busy")
        return "ok"

    assert rb.retry(flaky, attempts=4, sleep=waits.append) == "ok"
    assert state["n"] == 3 and len(waits) == 2 and waits[1] > waits[0]

    def always_fails():
        raise rb.TransientError("down")

    try:
        rb.retry(always_fails, attempts=2, sleep=lambda s: None)
        assert False, "should have raised"
    except rb.TransientError:
        pass

    def bad_request():
        state["n"] += 1
        raise ValueError("invalid")

    state["n"] = 0
    try:
        rb.retry(bad_request, attempts=4, sleep=lambda s: None)
        assert False, "should have raised"
    except ValueError:
        assert state["n"] == 1


def test_voice_latency_budget_and_end_of_turn():
    import voice_latency as vl
    total, slowest = vl.latency_budget({"a": 100, "b": 300, "c": 50})
    assert total == 450 and slowest == "b"
    frames = [0.5] * 10 + [0.02] * 40
    assert vl.end_of_turn(frames, silence_ms=200) == 19
    assert vl.end_of_turn(frames, silence_ms=600) == 39
    assert vl.end_of_turn(frames, silence_ms=2000) is None
    assert vl.end_of_turn([0.02] * 30) is None
    try:
        vl.latency_budget({})
        assert False, "should have raised"
    except ValueError:
        pass


def test_tool_policy_decisions():
    import tool_policy as tp
    log = []
    assert tp.check("read_note", {"name": "todo"}, log=log)[0] == "allow"
    assert tp.check("read_note", {"name": "../x"}, log=log)[0] == "deny"
    assert tp.check("send_email", {"to": "a@b.c"}, log=log)[0] == "needs_approval"
    assert tp.check("send_email", {"to": "a@b.c"}, approved=True, log=log)[0] == "allow"
    assert tp.check("transfer", {"amount": 5000}, approved=True, log=log)[0] == "deny"
    assert tp.check("nope", {}, log=log)[0] == "deny"
    assert len(log) == 6 and log[-1]["reason"] == "unknown tool"


def test_prompt_spec_builds_flags_and_varies():
    import prompt_spec
    spec = {
        "subject": "a small warehouse robot scanning shelves",
        "setting": "clean white background",
        "style": "flat vector illustration",
        "lighting": "soft even light",
        "camera": "side view",
        "negative": ["text", "watermark"],
    }
    p = prompt_spec.build_prompt(spec)
    assert "warehouse robot" in p and "side view" in p and "no text" in p
    assert p.index("side view") < p.index("no text")
    assert prompt_spec.specificity(p) == []
    problems = prompt_spec.specificity("a nice picture of a robot")
    assert any("vague" in x for x in problems)
    assert any("style" in x for x in problems)
    assert prompt_spec.specificity("")[0] == "empty prompt"
    vs = list(prompt_spec.variants(spec, {"lighting": ["dramatic rim light"]}))
    assert vs[0] == ("base", p)
    assert vs[1][0] == "lighting=dramatic rim light"
    assert "dramatic rim light" in vs[1][1] and "soft even light" not in vs[1][1]
    try:
        list(prompt_spec.variants(spec, {"mood": ["gloomy"]}))
        assert False, "should have raised"
    except ValueError:
        pass


def test_diff_review_flags_risks():
    import diff_review
    bad = (
        "+++ b/app/auth.py\n@@\n"
        '+api_key = "sk-1234567890abcdef1234"\n'
        '+print("debugging", user)\n'
        "+++ b/tests/test_auth.py\n@@\n"
        "-def test_expired_token():\n"
        "-    assert False\n"
    )
    findings = diff_review.review(bad)
    msgs = [f["message"] for f in findings]
    assert any("secret" in m for m in msgs), msgs
    assert any("debug" in m for m in msgs), msgs
    assert any("deleted test" in m for m in msgs), msgs
    clean = (
        "+++ b/app/util.py\n@@\n"
        "+def clamp(x, lo, hi):\n"
        "+    return max(lo, min(hi, x))\n"
        "+++ b/tests/test_util.py\n@@\n"
        "+def test_clamp():\n"
        "+    assert clamp(5, 0, 3) == 3\n"
    )
    clean_findings = diff_review.review(clean)
    assert "high" not in {f["severity"] for f in clean_findings}, clean_findings
    big = "+++ b/app/big.py\n@@\n" + "+x = 1\n" * 500
    assert any("too big" in f["message"] for f in diff_review.review(big))
    dep = "+++ b/requirements.txt\n@@\n+left-pad==1.0\n"
    assert any("dependency" in f["message"] for f in diff_review.review(dep))
    assert diff_review.review("nothing here")[0]["severity"] == "high"


def test_mcp_server_tool_flow():
    import mcp_server as ms
    meta = {"io.modelcontextprotocol/protocolVersion": ms.PROTOCOL_VERSION}

    def call(method, params):
        return ms.handle({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})

    discover = call("server/discover", {"_meta": meta})
    assert discover["result"]["supportedVersions"] == [ms.PROTOCOL_VERSION]
    assert "tools" in discover["result"]["capabilities"]

    listing = call("tools/list", {"_meta": meta})
    assert [t["name"] for t in listing["result"]["tools"]] == ["word_count", "now_utc"]
    assert all("inputSchema" in t for t in listing["result"]["tools"])

    ok = call("tools/call", {"_meta": meta, "name": "word_count", "arguments": {"text": "two words"}})
    assert ok["result"]["content"][0]["text"].startswith("2 words")
    assert ok["result"]["isError"] is False

    # A bad argument is a tool execution error: a normal result the model can act on.
    bad = call("tools/call", {"_meta": meta, "name": "word_count", "arguments": {"txt": "x"}})
    assert "error" not in bad and bad["result"]["isError"] is True

    # An unknown tool and a missing protocol version are protocol errors.
    assert call("tools/call", {"_meta": meta, "name": "nope", "arguments": {}})["error"]["code"] == -32602
    assert call("tools/list", {})["error"]["code"] == -32600
    assert call("no/such/method", {"_meta": meta})["error"]["code"] == -32601

    # A notification carries no id and gets no reply.
    assert ms.handle({"jsonrpc": "2.0", "method": "notifications/tools/list_changed", "params": {}}) is None


def test_local_model_fit_matches_hand_calculation():
    import local_model_fit as fit
    p = fit.plan(weight_gib=4.68, layers=36, kv_heads=8, head_dim=128, context=40960)
    assert abs(p["kv_gib"] - 5.62) < 0.01, p  # 2*36*8*128*40960*2 bytes
    assert abs(p["total_gib"] - (4.68 + 5.62 + fit.OVERHEAD_GIB)) < 0.02, p
    # Four users at 16 bits need four times the cache; an 8-bit cache halves it.
    one_user = fit.kv_cache_gib(36, 8, 128, 40960)
    four_users = fit.kv_cache_gib(36, 8, 128, 40960, slots=4)
    assert abs(four_users - 4 * one_user) < 1e-9, (one_user, four_users)
    assert abs(fit.kv_cache_gib(36, 8, 128, 40960, slots=4, bytes_per_element=1) - four_users / 2) < 1e-9
    assert fit.smallest_card_that_fits(10.8) == "12 GB"
    assert fit.smallest_card_that_fits(11) == "12 GB"
    assert fit.smallest_card_that_fits(60).startswith("none")


def test_context_budget_clears_and_compacts():
    import context_budget as cb
    messages = cb.sample_transcript()
    before = cb.budget_report(messages)
    assert before["over"] is False and before["used"] > 3000, before

    cleared = cb.clear_tool_results(messages, keep_last=1)
    after = cb.budget_report(cleared)
    assert after["used"] < before["used"]
    assert cleared[3]["content"].startswith("[cleared")  # old payload dropped
    assert cleared[-2]["content"].startswith("result 5")  # newest result kept
    assert cleared[-2]["name"] == "search"  # the record of the call survives

    compacted = cb.compact(cleared, keep_recent=4)
    assert compacted[0]["compacted"] is True
    assert "CONSTRAINT: never invent a citation." in compacted[0]["content"]
    assert cb.budget_report(compacted)["used"] <= after["used"]
    assert cb.estimate_tokens("abcd") == 1

    memory = cb.Memory()
    memory.add("decision", "cite both documents")
    memory.add("open", "whether policy B covers add-ons")
    assert memory.render(kinds=["decision"]) == "- (decision) cite both documents"


def test_agentic_rag_answers_and_checks_citations():
    import agentic_rag as ar
    question = ("I bought the annual plan in March. Can I still get a refund after 40 days, "
                "and does it cover the add-on course?")
    assert len(ar.decompose(question)) == 2

    result = ar.answer(question)
    assert result["status"] == "ok", result
    assert {c["source"] for c in result["claims"]} == {"refunds", "addons"}
    assert any("45 days" in c["claim"] for c in result["claims"]), result["claims"]
    assert result["problems"] == []

    fabricated = ar.verify_citations([{"claim": "Annual plans can be refunded within 60 days.",
                                       "source": "refunds"}])
    assert fabricated and "does not appear" in fabricated[0]["why"]

    nothing = ar.answer("Do you sell gift cards in bulk?")
    assert nothing["status"] == "partial" and nothing["missing"]
    assert len(nothing["trace"]) <= 2  # one pass per round, no runaway loop


def test_browser_agent_guards_and_verifies():
    import browser_agent as ba
    catalog = ba.Shop().observe()
    policy = ba.Policy()
    assert policy.check({"action": "click", "ref": "n6"}, catalog)[0] == "deny"  # stale ref
    assert policy.check({"action": "click", "ref": "n3"}, catalog)[0] == "allow"
    cart = {"version": 2, "page": "cart",
            "nodes": [{"ref": "n6", "role": "button", "name": "Place order"}]}
    assert policy.check({"action": "click", "ref": "n6"}, cart)[0] == "ask"
    assert ba.Policy(approved={"Place order"}).check({"action": "click", "ref": "n6"}, cart)[0] == "allow"

    order = [{"action": "type", "ref": "n2", "text": "2"}, {"action": "click", "ref": "n3"},
             {"action": "click", "ref": "n4"}, {"action": "click", "ref": "n6"}]
    goal = {"cart": 2, "ordered": True}
    assert ba.run(goal, ba.Shop(), ba.scripted(order), ba.Policy())["status"] == "needs_approval"
    done = ba.run(goal, ba.Shop(), ba.scripted(order), ba.Policy(approved={"Place order"}))
    assert done["status"] == "done"
    recovered = ba.run(goal, ba.Shop(), ba.scripted([{"action": "finish"}] + order),
                       ba.Policy(approved={"Place order"}))
    assert recovered["status"] == "done"
    assert "claim rejected" in recovered["history"][0]["error"]
    limited = ba.run({"cart": 5, "ordered": True}, ba.Shop(), ba.scripted(order),
                     ba.Policy(approved={"Place order"}), max_steps=4)
    assert limited["status"] == "step_limit"


if __name__ == "__main__":
    test_basic_chat_runs_without_temperature()
    test_calculate_accepts_arithmetic()
    test_calculate_rejects_non_math()
    test_run_tool_unknown_and_error()
    test_agent_loop_runs_tool_then_answers()
    test_structured_output_parses_schema_reply()
    test_chunking()
    test_cosine_similarity()
    test_retrieve_orders_by_relevance()
    test_answer_builds_grounded_prompt()
    test_embedding_search_finds_relevant_doc()
    test_reciprocal_rank_fusion_merges_lists()
    test_retry_recovers_and_gives_up()
    test_voice_latency_budget_and_end_of_turn()
    test_tool_policy_decisions()
    test_prompt_spec_builds_flags_and_varies()
    test_diff_review_flags_risks()
    test_mcp_server_tool_flow()
    test_local_model_fit_matches_hand_calculation()
    test_context_budget_clears_and_compacts()
    test_agentic_rag_answers_and_checks_citations()
    test_browser_agent_guards_and_verifies()
    print("ALL TESTS PASSED")
