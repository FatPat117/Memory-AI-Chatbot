import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from agent import loop
from agent.executor import execute_action


class AgentTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.tools = [SimpleNamespace(name="roll_dice")]
        self.action = {"tool": "roll_dice", "arguments": {"count": 3, "sides": 20}}
        self.action["task_id"] = 0
        self.enterContext(patch.object(loop, "decompose_task", return_value=["Roll dice"]))
        self.enterContext(patch.object(loop, "search_semantic_memories", return_value=[]))
        self.enterContext(patch.object(loop, "save_memory"))
        self.enterContext(patch.object(loop, "extract_memory", return_value="NONE"))

    async def test_arguments_and_finish(self):
        client = AsyncMock()
        client.call_tool.return_value = "rolled"
        planner = Mock(side_effect=[self.action, {"tool": "FINISH"}])
        state = await loop.run_agent_loop(
            "roll 3d20", planner, execute_action, lambda s: "done", self.tools, client
        )
        client.call_tool.assert_awaited_once_with("roll_dice", {"count": 3, "sides": 20})
        self.assertEqual(state["observations"][0]["observation"], "rolled")
        self.assertEqual(state["tasks"][0]["status"], "completed")

    async def test_invalid_actions_exhaust_budget_with_answer(self):
        execute = AsyncMock()
        state = await loop.run_agent_loop(
            "roll", lambda *_: {}, execute, lambda s: "incomplete", self.tools, None
        )
        execute.assert_not_awaited()
        self.assertEqual(state["current_step"], state["max_steps"])
        self.assertTrue(state["isFinished"])
        self.assertEqual(state["final_answer"], "incomplete")
