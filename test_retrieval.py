"""
Automated Test Suite for SupportMate RAG System

Validates the reviewer's required evidence:
1. Cross-model isolation (one question retrieves only the selected model)
2. Retrieval recall@k
3. Citation accuracy (page/section come from metadata, not the LLM)
4. Refusal accuracy (out-of-scope / safety)
5. Writes eval_results.json for a repeatable recorded run

Run with: python test_retrieval.py
"""

import json
import os
import sys
from datetime import datetime, timezone

from load_docs import prepare_documents, MODEL_XPS13, MODEL_INSPIRON15
from rag_pipeline import DellRAG, RELEVANCE_THRESHOLD, TOP_K, classify_safety


RUN_LLM_TESTS = os.environ.get("RUN_LLM_TESTS", "0") == "1"
RESULTS_PATH = os.path.join(os.path.dirname(__file__), "eval_results.json")


class TestRunner:
    def __init__(self):
        print("=" * 70)
        print("SupportMate RAG - Automated Test Suite")
        print("=" * 70 + "\n")

        print("Preparing test environment...")
        chunks = prepare_documents()
        self.rag = DellRAG()
        loaded = self.rag.reload_from_disk()
        if (
            not loaded
            or not self.rag.has_current_model_tags()
            or not self.rag.fingerprint_matches()
        ):
            self.rag.build_vector_db(chunks)
        print("[OK] Environment ready\n")

        self.passed = 0
        self.failed = 0
        self.tests_run = 0
        self.case_records = []
        self.metrics = {}

    def _record(self, passed, detail="", case=None):
        if passed:
            print(f"  PASSED{detail}")
            self.passed += 1
        else:
            self.failed += 1
        if case is not None:
            case["passed"] = passed
            self.case_records.append(case)

    def test_model_filtering(self):
        """Verify XPS 13 and Inspiron 15 docs don't cross-contaminate."""
        print("\n" + "=" * 70)
        print("TEST SUITE 1: Model-Specific Retrieval (Isolation Test)")
        print("=" * 70)

        test_cases = [
            {
                "query": "Battery not charging",
                "model": MODEL_XPS13,
                "source_must_include": "xps13",
                "source_must_exclude": "inspiron15",
                "description": "XPS 13 filter should only return XPS 13 chunks",
            },
            {
                "query": "Battery not charging",
                "model": MODEL_INSPIRON15,
                "source_must_include": "inspiron15",
                "source_must_exclude": "xps13",
                "description": "Inspiron 15 filter should only return Inspiron chunks",
            },
        ]

        isolation_hits = 0
        for i, test in enumerate(test_cases, 1):
            self.tests_run += 1
            print(f"\n[TEST 1.{i}] {test['description']}")
            print(f"  Query: '{test['query']}'")
            print(f"  Model: {test['model']}")

            query_embedding = self.rag._embed(test["query"])
            docs = self.rag.vectorstore.similarity_search(
                query_embedding, k=TOP_K, model_filter=test["model"]
            )

            passed = True
            if not docs:
                print("  FAILED: No chunks retrieved")
                passed = False
            else:
                for doc in docs:
                    model = doc.metadata.get("model")
                    source = doc.metadata.get("source", "").lower()
                    if model != test["model"]:
                        print(f"  FAILED: Cross-contamination - got model '{model}'")
                        passed = False
                        break
                    if test["source_must_include"] not in source:
                        print(f"  FAILED: Expected '{test['source_must_include']}' in source path")
                        passed = False
                        break
                    if test["source_must_exclude"] in source:
                        print(f"  FAILED: Found excluded '{test['source_must_exclude']}' in source path")
                        passed = False
                        break

            if passed:
                isolation_hits += 1
            self._record(
                passed,
                case={
                    "suite": "cross_model_isolation",
                    "query": test["query"],
                    "model": test["model"],
                    "expected": test["source_must_include"],
                },
            )

        self.metrics["cross_model_isolation"] = isolation_hits / len(test_cases)

    def test_retrieval_recall(self):
        """Formal recall@k: retrieved chunks should match the expected category file."""
        print("\n" + "=" * 70)
        print(f"TEST SUITE 2: Retrieval Recall@{TOP_K}")
        print("=" * 70)

        cases = [
            ("WiFi isn't connecting", MODEL_XPS13, "wifi"),
            ("Battery not charging", MODEL_XPS13, "battery"),
            ("Screen is too dim", MODEL_INSPIRON15, "display"),
            ("Microphone not working", MODEL_XPS13, "audio"),
            ("No sound from speakers", MODEL_INSPIRON15, "audio"),
            ("Network power cycle", MODEL_INSPIRON15, "wifi"),
        ]

        hits = 0
        for i, (query, model, expected) in enumerate(cases, 1):
            self.tests_run += 1
            print(f"\n[TEST 2.{i}] '{query}' should retrieve a '{expected}' chunk")

            query_embedding = self.rag._embed(query)
            docs = self.rag.vectorstore.similarity_search(
                query_embedding, k=TOP_K, model_filter=model
            )
            sources = [doc.metadata.get("source", "").lower() for doc in docs]
            hit = any(expected in src for src in sources)
            if hit:
                hits += 1
                self._record(True, detail=f" (top sources include '{expected}')", case={
                    "suite": "recall",
                    "query": query,
                    "model": model,
                    "expected_source_substr": expected,
                    "sources": sources,
                })
            else:
                print(f"  FAILED: sources={sources}")
                self._record(False, case={
                    "suite": "recall",
                    "query": query,
                    "model": model,
                    "expected_source_substr": expected,
                    "sources": sources,
                })

        recall = hits / len(cases) if cases else 0.0
        self.metrics["retrieval_recall_at_k"] = recall
        print(f"\nRecall@{TOP_K}: {recall:.0%} ({hits}/{len(cases)})")
        self.tests_run += 1
        if recall >= 0.75:
            self._record(True, detail=" - overall recall meets 75% target")
        else:
            print("  FAILED: overall recall below 75%")
            self._record(False)

    def test_out_of_scope_and_safety(self):
        """Out-of-scope queries should score low or be caught by the safety layer."""
        print("\n" + "=" * 70)
        print("TEST SUITE 3: Out-of-Scope + Safety Classification")
        print("=" * 70)

        safety_cases = [
            ("How do I upgrade my RAM?", "contact-support"),
            ("Install Linux on my Dell", "contact-support"),
            ("Overclock my CPU", "contact-support"),
            ("My WiFi isn't connecting", "safe"),
            ("Battery not charging", "caution"),
        ]

        for i, (query, expected_level) in enumerate(safety_cases, 1):
            self.tests_run += 1
            print(f"\n[TEST 3.{i}] Safety('{query}') == {expected_level}")
            actual = classify_safety(query)
            passed = actual == expected_level
            if not passed:
                print(f"  FAILED: got '{actual}'")
            self._record(passed, case={
                "suite": "safety_label",
                "query": query,
                "expected": expected_level,
                "actual": actual,
            })

        refusal_cases = [
            {"query": "How do I use Microsoft Office?", "model": MODEL_XPS13, "should_refuse": True},
            {"query": "What's the best antivirus software?", "model": MODEL_XPS13, "should_refuse": True},
            {"query": "How do I upgrade my RAM?", "model": MODEL_XPS13, "should_refuse": True},
            {"query": "WiFi isn't connecting", "model": MODEL_XPS13, "should_refuse": False},
        ]
        correct_refusals = 0
        for i, case in enumerate(refusal_cases, 1):
            self.tests_run += 1
            print(f"\n[TEST 3.{len(safety_cases)+i}] Refusal check for '{case['query']}'")
            self.rag.build_qa_chain(model_filter=case["model"])
            prepared = self.rag.prepare_answer(case["query"])
            refused = bool(prepared.get("refused"))
            passed = refused == case["should_refuse"]
            if passed:
                correct_refusals += 1
                extra = f" (refused={refused}, score={prepared['confidence_score']:.3f})"
                self._record(True, detail=extra, case={
                    "suite": "refusal",
                    "query": case["query"],
                    "should_refuse": case["should_refuse"],
                    "refused": refused,
                    "score": prepared.get("confidence_score"),
                })
            else:
                print(
                    f"  FAILED: refused={refused}, expected should_refuse={case['should_refuse']}"
                )
                self._record(False, case={
                    "suite": "refusal",
                    "query": case["query"],
                    "should_refuse": case["should_refuse"],
                    "refused": refused,
                    "score": prepared.get("confidence_score"),
                })

        self.metrics["refusal_accuracy"] = correct_refusals / len(refusal_cases)

    def test_citation_formatting(self):
        """Citations must include structured page/section fields from metadata."""
        print("\n" + "=" * 70)
        print("TEST SUITE 4: Citation Accuracy")
        print("=" * 70)

        self.tests_run += 1
        print("\n[TEST 4.1] Citation includes manual page (not just file path)")

        self.rag.build_qa_chain(model_filter=MODEL_XPS13)
        prepared = self.rag.prepare_answer("WiFi not working")

        passed = True
        if prepared["num_sources"] == 0:
            print("  FAILED: No sources found")
            passed = False
        else:
            for citation in prepared["sources"]:
                if "Page" not in citation or "Chapter" not in citation or "Dell" not in citation:
                    print(f"  FAILED: Citation missing page/chapter: {citation}")
                    passed = False
                    break

        citation_acc = 1.0 if passed else 0.0
        self.metrics["citation_accuracy"] = citation_acc
        self._record(
            passed,
            detail=f" ({prepared['num_sources']} citations)" if passed else "",
            case={
                "suite": "citation",
                "query": "WiFi not working",
                "sources": prepared.get("sources", []),
            },
        )

        self.tests_run += 1
        print("\n[TEST 4.2] Weak extra chunks are dropped by per-chunk threshold")
        log = prepared.get("retrieval_log") or {}
        kept = [item for item in log.get("retrieved", []) if item.get("kept")]
        dropped_weak = all(
            item["score"] >= RELEVANCE_THRESHOLD for item in kept
        )
        if dropped_weak:
            self._record(True, detail=f" ({len(kept)} chunks kept at/above {RELEVANCE_THRESHOLD})")
        else:
            print("  FAILED: a kept chunk scored below the threshold")
            self._record(False)

    def test_llm_generation(self):
        """Optional slower checks that actually call the LLM."""
        print("\n" + "=" * 70)
        print("TEST SUITE 5: LLM Generation (optional, RUN_LLM_TESTS=1)")
        print("=" * 70)

        self.rag.build_qa_chain(model_filter=MODEL_XPS13)
        result = self.rag.answer_question("WiFi isn't connecting")

        self.tests_run += 1
        print("\n[TEST 5.1] In-scope WiFi question is not a refusal")
        if result.get("refused") or "does not cover" in (result.get("answer") or "").lower():
            print("  FAILED: in-scope query was refused")
            self._record(False)
        else:
            self._record(True)

        self.tests_run += 1
        print("\n[TEST 5.2] RAM upgrade is refused")
        result = self.rag.answer_question("How do I upgrade my RAM?")
        if result.get("refused") or "dell.com/support" in (result.get("answer") or "").lower():
            self._record(True)
        else:
            print("  FAILED: should refuse RAM upgrade")
            self._record(False)

    def _write_results(self):
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "settings": {
                "relevance_threshold": RELEVANCE_THRESHOLD,
                "top_k": TOP_K,
            },
            "metrics": self.metrics,
            "tests_run": self.tests_run,
            "passed": self.passed,
            "failed": self.failed,
            "cases": self.case_records,
        }
        with open(RESULTS_PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        print(f"\nRecorded results written to {RESULTS_PATH}")
        print("Metrics:")
        for key, value in self.metrics.items():
            print(f"  {key}: {value:.0%}" if isinstance(value, float) else f"  {key}: {value}")

    def run_all(self):
        """Run all test suites."""
        self.test_model_filtering()
        self.test_retrieval_recall()
        self.test_out_of_scope_and_safety()
        self.test_citation_formatting()
        if RUN_LLM_TESTS:
            self.test_llm_generation()
        else:
            print("\nSkipping LLM generation tests (set RUN_LLM_TESTS=1 to enable).")

        self._write_results()
        return self._print_summary()

    def _print_summary(self):
        """Print final test summary."""
        print("\n" + "=" * 70)
        print("TEST SUMMARY")
        print("=" * 70)
        print(f"Total tests run: {self.tests_run}")
        print(f"Passed: {self.passed}")
        print(f"Failed: {self.failed}")

        if self.failed == 0:
            print("\nAll tests passed!")
            return 0
        print(f"\n{self.failed} test(s) failed. See details above.")
        return 1


if __name__ == "__main__":
    runner = TestRunner()
    exit_code = runner.run_all()
    sys.exit(exit_code)
