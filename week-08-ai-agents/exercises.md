# Practice: tool-calling agents

1. Start the app, select Demo, and run the manual verification requests in the README. Inspect the tool traces and check each returned amount against the dashboard.
2. Select My expenses. Ask the agent to set a budget for this month, then report two expense amounts in a single message. Verify that both are saved, that the budget reflects spending, and that the Demo records are unaffected.
3. Restart the application and check the same month. Confirm that the expenses and budgets survive the restart. Clear only the conversation and verify that the records remain available.
4. Ask a read-only question about an expenses category without a configured budget. The agent should distinguish an unset budget from zero remaining money.
5. Try an invalid date or negative expense. The backend should refuse invalid data. Inspect the tool result and check that the transaction count has not changed.
6. Extend the agent with a read-only tool that identifies the largest expense in a month. Add a strict schema, dispatch the function, and test it.
