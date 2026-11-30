import asyncio
import unittest

from night_porter.agent import NightPorter, RunStopped


class StopTests(unittest.IsolatedAsyncioTestCase):
    async def test_stop_blocks_next_tool_action(self):
        agent = NightPorter(run_id="np-stoptest00")
        await agent.request_stop()
        with self.assertRaises(RunStopped):
            agent.check("next_browser_action")

    async def test_cancellation_during_pending_step_reaches_terminal_state(self):
        events = []
        agent = NightPorter(run_id="np-cancel0000", on_event=events.append, demo_delay_seconds=10)
        task = asyncio.create_task(agent.run())
        for _ in range(50):
            if any(item["event"] == "cancellable_delay_started" for item in events):
                break
            await asyncio.sleep(.002)
        await agent.request_stop()
        task.cancel()
        result = await task
        self.assertEqual(result["status"], "stopped")
        names = [item["event"] for item in events]
        self.assertIn("kill_switch", names)
        self.assertNotIn("cancellable_delay_finished", names)
        self.assertNotIn("navigate_event", names)

