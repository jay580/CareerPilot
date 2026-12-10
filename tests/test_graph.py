import unittest

from src.graph import MAX_SEARCH_ATTEMPTS, build_graph


class JobSearchGraphTests(unittest.TestCase):
    def test_search_retries_are_bounded_and_cover_letter_is_paused(self):
        graph = build_graph()
        config = {"configurable": {"thread_id": "scaffold-test"}}
        result = graph.invoke({}, config=config)
        snapshot = graph.get_state(config)

        self.assertEqual(result["search_attempts"], MAX_SEARCH_ATTEMPTS)
        self.assertEqual(snapshot.next, ("cover_letter_agent",))
        self.assertNotIn("cover_letter", result)


if __name__ == "__main__":
    unittest.main()
