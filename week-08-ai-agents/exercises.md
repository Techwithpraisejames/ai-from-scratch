# Practice: tool-calling agents

1. Select Demo and try the conversational questions in the README. Inspect the tool calls and verify the figures in Overview and Transactions.
2. Select My finances. Say "My food budget this month is $300" and then "I spent $25 on groceries and $8 on coffee today." Then say "I received $3,000 in salary today." Ask how much of your income you spent this month. Check that all new records appear and that Demo is unchanged.
3. Restart the application. Verify that your income, expenses and budgets remain saved, then clear only the chat and check the transaction history again.
4. Ask about a category with no configured budget. The agent should distinguish an unset budget from a zero balance.
5. Ask to record an invalid amount, such as a negative expense. Verify that the database count is unchanged.
6. Optionally configure VoxNexus, speak a mix of income and expenses into the microphone, correct any transcript errors, send it and inspect the same agent tool trace.
7. Extend the agent with a read-only tool for the largest expense in a month. Add its schema, implement the function and test it.
